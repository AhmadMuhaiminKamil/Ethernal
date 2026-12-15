from pathlib import Path

from ethernal_engine.imports import imports_of, plan_imports
from ethernal_engine.solidity import ProjectIndex
from ethernal_engine.verification import related_files
from ethernal_engine.workspace import Workspace, write_foundry_config


def write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


# Tata letak seperti Web3Bugs proyek 31: dua subproyek Brownie, salah satunya tidak lengkap.
BROWNIE_PROJECT = {
    "veCVX/contracts/Strategy.sol": (
        'import "interfaces/IVault.sol";\n'
        'import "deps/@openzeppelin/contracts/token/IERC20.sol";\n'
        'import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";\n'
        "contract Strategy { function run() external {} }\n"
    ),
    "veCVX/interfaces/IVault.sol": "interface IVault {}\n",
    "veCVX/deps/@openzeppelin/contracts/token/IERC20.sol": "interface IERC20 {}\n",
    "veCVX/deps/@openzeppelin/contracts/access/Ownable.sol": "contract Ownable {}\n",
    "bCVX/Helper.sol": 'import "interfaces/curve/ICurve.sol";\ncontract Helper {}\n',
    "bCVX/UsesHelper.sol": 'import "./Helper.sol";\ncontract UsesHelper {}\n',
    "bCVX/Fine.sol": 'import "interfaces/IVault.sol";\ncontract Fine {}\n',
}


def test_imports_of_ignores_comments_and_reads_all_forms() -> None:
    source = (
        '// import "commented/Out.sol";\n'
        'import "a/A.sol";\n'
        "import {B} from './B.sol';\n"
        'import * as C from "@scope/pkg/C.sol";\n'
    )
    assert imports_of(source) == ["a/A.sol", "./B.sol", "@scope/pkg/C.sol"]


def test_plan_remaps_root_relative_and_vendored_imports(tmp_path: Path) -> None:
    write(tmp_path, BROWNIE_PROJECT)
    plan = plan_imports(tmp_path)
    assert plan.remappings == [
        "@openzeppelin/contracts/=veCVX/deps/@openzeppelin/contracts/",
        "deps/=veCVX/deps/",
        "interfaces/=veCVX/interfaces/",
    ]
    # Helper.sol kehilangan sumber import, UsesHelper.sol bergantung padanya.
    assert plan.skipped == ["bCVX/Helper.sol", "bCVX/UsesHelper.sol"]
    assert plan.unresolved == {"bCVX/Helper.sol": ["interfaces/curve/ICurve.sol"]}
    assert plan.graph["veCVX/contracts/Strategy.sol"] == [
        "veCVX/interfaces/IVault.sol",
        "veCVX/deps/@openzeppelin/contracts/token/IERC20.sol",
        "veCVX/deps/@openzeppelin/contracts/access/Ownable.sol",
    ]


def test_conflicting_targets_get_context_remapping(tmp_path: Path) -> None:
    write(
        tmp_path,
        {
            "a/x/One.sol": 'import "shared/S.sol";\ncontract One {}\n',
            "a/x/Two.sol": 'import "shared/S.sol";\ncontract Two {}\n',
            "a/shared/S.sol": "contract S {}\n",
            "b/y/Three.sol": 'import "shared/S.sol";\ncontract Three {}\n',
            "b/shared/S.sol": "contract S {}\n",
        },
    )
    assert plan_imports(tmp_path).remappings == ["shared/=a/shared/", "b/:shared/=b/shared/"]


def test_foundry_config_and_index_follow_plan(tmp_path: Path) -> None:
    write(tmp_path, BROWNIE_PROJECT)
    ws = Workspace(original=tmp_path, root=tmp_path)
    write_foundry_config(ws)
    config = (tmp_path / "foundry.toml").read_text(encoding="utf-8")
    assert 'remappings = ["@openzeppelin/contracts/=veCVX/deps/@openzeppelin/contracts/"' in config
    assert 'skip = ["bCVX/Helper.sol", "bCVX/UsesHelper.sol"]' in config

    index = ProjectIndex.build(tmp_path, ws.skipped)
    # Berkas yang dilewati dan salinan pustaka ber-awalan @ tidak diperiksa agen.
    assert sorted(index.sources) == [
        "bCVX/Fine.sol",
        "veCVX/contracts/Strategy.sol",
        "veCVX/interfaces/IVault.sol",
    ]
    # Konteks PoC ikut import yang tidak relatif.
    assert related_files(index, "veCVX/contracts/Strategy.sol", ws.imports.graph) == [
        "veCVX/contracts/Strategy.sol",
        "veCVX/interfaces/IVault.sol",
    ]


def test_existing_foundry_project_keeps_its_config(tmp_path: Path) -> None:
    write(tmp_path, {"foundry.toml": "[profile.default]\n", "src/A.sol": "contract A {}\n"})
    ws = Workspace(original=tmp_path, root=tmp_path)
    write_foundry_config(ws)
    assert (tmp_path / "foundry.toml").read_text(encoding="utf-8") == "[profile.default]\n"
    assert "foundry.toml" not in ws.generated


def test_foundry_project_skip_list_is_respected(tmp_path) -> None:
    from ethernal_engine.workspace import foundry_skipped

    (tmp_path / "foundry.toml").write_text(
        '[profile.default]\nskip = ["node_modules/**", "in_scope/Broken.sol", "old/**"]\n',
        encoding="utf-8",
    )
    for rel in ("src/A.sol", "in_scope/Broken.sol", "old/x/B.sol", "node_modules/p/C.sol"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("contract X {}\n", encoding="utf-8")

    assert foundry_skipped(tmp_path) == ["in_scope/Broken.sol", "old/x/B.sol"]


def test_pinned_solc_is_read_from_project_config(tmp_path) -> None:
    from ethernal_engine.workspace import pinned_solc

    assert pinned_solc(tmp_path) is None
    (tmp_path / "foundry.toml").write_text(
        '[profile.default]\nsolc_version = "0.7.1"\n', encoding="utf-8"
    )
    assert pinned_solc(tmp_path) == "0.7.1"


def test_forge_std_remapping_added_when_libs_skip_lib(tmp_path) -> None:
    from ethernal_engine.workspace import Workspace, ensure_forge_std_remapping, pinned_solc

    (tmp_path / "foundry.toml").write_text(
        "[default]\nsrc = 'contracts'\nlibs = ['node_modules']\nsolc = '0.8.12'\n",
        encoding="utf-8",
    )
    ws = Workspace(original=tmp_path, root=tmp_path)
    ensure_forge_std_remapping(ws)
    assert (tmp_path / "remappings.txt").read_text() == "forge-std/=lib/forge-std/src/\n"
    assert "remappings.txt" in ws.generated
    assert pinned_solc(tmp_path) == "0.8.12"


def test_forge_std_remapping_untouched_for_default_libs(tmp_path) -> None:
    from ethernal_engine.workspace import Workspace, ensure_forge_std_remapping

    (tmp_path / "foundry.toml").write_text("[profile.default]\nsrc = 'src'\n", encoding="utf-8")
    ensure_forge_std_remapping(Workspace(original=tmp_path, root=tmp_path))
    assert not (tmp_path / "remappings.txt").exists()
