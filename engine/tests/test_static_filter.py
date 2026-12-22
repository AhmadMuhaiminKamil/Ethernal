from pathlib import Path

import pytest

from ethernal_engine.solidity import ProjectIndex, extract_functions
from ethernal_engine.static_filter import StaticFilter, poc_uses_project

CASES = [
    (
        1,
        True,
        "function transferFrom(address a,address b,uint id) public { require(approved[id]==msg.sender); _transfer(a,b,id); }",
    ),
    (
        1,
        False,
        "function transferFrom(address a,address b,uint id) public { require(approved[id]==msg.sender); _transfer(a,b,id); delete approved[id]; }",
    ),
    (
        1,
        False,
        "function transferFrom(address a,address b,uint n) public { require(allowance[a][b] >= n, 'not approved'); _transfer(a,b,n); }",
    ),
    (
        2,
        True,
        "function deposit(uint amount) public { uint s; if (totalSupply == 0) { s = amount; } else { s = amount * totalSupply / pool; } _mint(msg.sender, s); }",
    ),
    (
        2,
        False,
        "function deposit(uint amount) public { uint s = amount * totalSupply / pool; _mint(msg.sender, s); }",
    ),
    (
        3,
        True,
        "function price() public view returns (uint) { (uint a, uint b,) = pair.getReserves(); return a * 1e18 / b; }",
    ),
    (
        3,
        False,
        "function total() public view returns (uint) { return token.balanceOf(address(this)); }",
    ),
    (
        5,
        True,
        "function castVote(uint id) public { uint w = vault.weight(msg.sender); votes[id] += w; }",
    ),
    (5, False, "function setVoter(address a) public { weight[a] = 1; emit Vote(a); }"),
    (
        6,
        True,
        "function mint(address to) external { uint n = token.balanceOf(address(this)) - reserve; _mint(to, n); }",
    ),
    (6, False, "function mint(address to) external onlyMinter { _mint(to, 1); }"),
    (
        6,
        False,
        "function mint(address to) external { require(msg.sender == minter); _mint(to, 1); }",
    ),
    (6, False, "function mint(address to) external auth { _mint(to, 1); }"),
    (
        6,
        True,
        "function mint(address to) external { require(block.timestamp > start); _mint(to, 1); }",
    ),
    (
        7,
        True,
        "function borrow(uint n) public { uint shares = n * 1e18 / exchangeRate; debt[msg.sender] += shares; accrueInterest(); }",
    ),
    (
        7,
        False,
        "function borrow(uint n) public { accrueInterest(); uint shares = n * 1e18 / exchangeRate; debt[msg.sender] += shares; }",
    ),
    (
        7,
        False,
        "function borrow(uint n) public fresh { uint shares = n * 1e18 / exchangeRate; debt[msg.sender] += shares; }",
    ),
    (
        7,
        False,
        "function view1(uint n) public { uint shares = n * 1e18 / exchangeRate; debt[msg.sender] += shares; }",
    ),
    (8, True, "function move(address a, uint n) public { balances[a] += n; _checkpoint(a); }"),
    (8, False, "function move(address a, uint n) public { _checkpoint(a); balances[a] += n; }"),
    (9, True, "function add(uint n) public { pool.x(n); market.addLiquidity(n); }"),
    (
        9,
        False,
        "function add(uint n, uint minOut) public { uint got = market.addLiquidity(n); require(got >= minOut); }",
    ),
    (10, True, "function transferTo(address to, uint n) public { _transfer(tx.origin, to, n); }"),
    (
        10,
        False,
        "function transferIt(address from, address to, uint n) public { require(from == msg.sender); _transfer(from, to, n); }",
    ),
]


@pytest.mark.parametrize(("category", "expected", "code"), CASES)
def test_conditions(category, expected, code):
    source = (
        "contract T {\n modifier auth() { require(msg.sender == owner); _; }\n"
        " modifier fresh() { accrueInterest(); _; }\n" + code + "\n}"
    )
    functions = extract_functions(source, "T.sol")
    index = ProjectIndex(Path("."), {"T.sol": source}, functions)
    assert StaticFilter(index).confirms(category, "T.sol", functions[0].line) is expected


def test_poc_must_use_project_code():
    std = 'import {Test} from "forge-std/Test.sol";\nimport "@openzeppelin/contracts/token/ERC20/ERC20.sol";\n'
    assert not poc_uses_project(std + "contract VulnerablePool {}")
    assert poc_uses_project(std + 'import {Pool} from "../../src/Pool.sol";')
    assert poc_uses_project(
        std + 'contract P { function f() public { vm.deployCode("src/Pool.sol:Pool"); } }'
    )


def test_conditions_read_the_called_functions(tmp_path: Path) -> None:
    (tmp_path / "T.sol").write_text(
        "contract T {\n"
        "function getPrice() public view returns (uint) { uint s = totalSupply(); return _quote(s); }\n"
        "function _quote(uint s) internal view returns (uint) { (uint a, uint b,) = pair.getReserves(); return a * 1e18 / b; }\n"
        "function ping() public { pong(); }\nfunction pong() public { ping(); }\n}",
        encoding="utf-8",
    )
    static = StaticFilter(ProjectIndex.build(tmp_path))
    assert static.confirms(3, "T.sol", 2)
    static.confirms(3, "T.sol", 4)  # pemanggilan melingkar tidak membuat pemeriksaan macet
