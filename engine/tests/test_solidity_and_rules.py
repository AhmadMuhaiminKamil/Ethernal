from ethernal_engine.categories import CATEGORIES, candidates
from ethernal_engine.solidity import extract_functions, mask_comments

SOURCE = """pragma solidity ^0.8.0;
interface IRouter { function swapExactTokensForTokens(uint a) external; }
contract Vault {
    // function fake() public { transfer(); }
    /* multi
       line */
    function deposit(uint256 amount) external {
        uint256 total = totalSupply;
        if (totalSupply == 0) { shares = amount; }
        _mint(msg.sender, shares);
    }
    function mintFor(address to, uint256 a) public { _mint(to, a); }
    function burnFrom(address from, uint256 a) public onlyOwner { _transfer(from, address(0), a); }
    function buyToken() external { router.swapExactETHForTokens(0, path, address(this), 1); }
    function castVote(uint id) external { votes[id] += voteWeight(msg.sender); }
    function accrue() internal { rate = interestRate * 2; }
    function claim() external { _checkpoint(msg.sender); }
    function zap() external { pool.addLiquidity(a, b); }
    function approveAndPull(address s) external { require(approved[s]); token.transfer(s, 1); }
    function price() external view returns (uint) { return pair.getReserves(); }
}
"""


def by_name(category_number: int) -> set[str]:
    functions = extract_functions(SOURCE, "src/Vault.sol")
    category = CATEGORIES[category_number - 1]
    return {fn.name for fn in candidates(category, functions)}


def test_mask_comments_keeps_lines() -> None:
    masked = mask_comments(SOURCE)
    assert masked.count("\n") == SOURCE.count("\n")
    assert "fake()" not in masked


def test_extract_functions_locations_and_attributes() -> None:
    functions = {fn.name: fn for fn in extract_functions(SOURCE, "src/Vault.sol")}
    assert "swapExactTokensForTokens" not in functions  # deklarasi interface tanpa isi
    assert "fake" not in functions  # di dalam komentar
    deposit = functions["deposit"]
    assert (deposit.line, deposit.contract, deposit.visibility) == (7, "Vault", "external")
    assert functions["burnFrom"].modifiers == ("onlyOwner",)
    assert functions["accrue"].visibility == "internal"


def test_scenario_filters_follow_table_3_2() -> None:
    assert "approveAndPull" in by_name(1)
    assert "deposit" in by_name(2)
    assert "price" in by_name(3)
    assert by_name(4) == {"buyToken"}
    assert by_name(5) == {"castVote"}
    assert by_name(6) == {"mintFor"}
    assert "accrue" in by_name(7)
    assert by_name(8) == {"claim"}
    assert by_name(9) == {"zap"}
    assert by_name(10) == {"burnFrom"}


def test_ten_categories_have_conditions_and_goal() -> None:
    assert len(CATEGORIES) == 10
    assert [c.number for c in CATEGORIES] == list(range(1, 11))
    assert all(c.conditions and c.poc_goal for c in CATEGORIES)
