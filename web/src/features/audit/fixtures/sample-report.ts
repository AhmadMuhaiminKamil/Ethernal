import type { AuditReport } from '../types'

const PRICE_MANIPULATION_POC = `// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import {Vault} from "../src/Vault.sol";

contract PriceManipulationTest is Test {
    Vault vault;
    address attacker = makeAddr("attacker");

    function setUp() public {
        vault = new Vault();
        deal(address(vault.asset()), attacker, 1_000_000e18);
    }

    function test_priceMovesInOneTransaction() public {
        uint256 priceBefore = vault.assetPrice();
        vm.prank(attacker);
        vault.swapExactIn(500_000e18);
        assertGt(vault.assetPrice(), priceBefore * 2);
    }
}`

const PRICE_MANIPULATION_PATCH = `--- a/src/Vault.sol
+++ b/src/Vault.sol
@@ -125,7 +125,8 @@ contract Vault {
     function assetPrice() public view returns (uint256) {
-        return reserveA * 1e18 / reserveB;
+        // Harga rata-rata berbobot waktu agar tidak bisa digeser dalam satu transaksi.
+        return oracle.consultTwap(address(asset), TWAP_WINDOW);
     }`

const UNAUTHORIZED_TRANSFER_POC = `// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import {Token} from "../src/Token.sol";

contract UnauthorizedTransferTest is Test {
    Token token;
    address victim = makeAddr("victim");
    address attacker = makeAddr("attacker");

    function setUp() public {
        token = new Token();
        deal(address(token), victim, 1_000e18);
    }

    function test_transferFromWithoutAllowance() public {
        vm.prank(attacker);
        token.transferFrom(victim, attacker, 1_000e18);
        assertEq(token.balanceOf(attacker), 1_000e18);
    }
}`

const UNAUTHORIZED_TRANSFER_PATCH = `--- a/src/Token.sol
+++ b/src/Token.sol
@@ -74,6 +74,9 @@ contract Token {
     function transferFrom(address from, address to, uint256 amount) public returns (bool) {
+        uint256 allowed = allowance[from][msg.sender];
+        require(allowed >= amount, "Token: allowance terlalu kecil");
+        allowance[from][msg.sender] = allowed - amount;
         balanceOf[from] -= amount;
         balanceOf[to] += amount;
         return true;`

const SLIPPAGE_POC = `// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import {Router} from "../src/Router.sol";

contract SlippageTest is Test {
    Router router;
    address user = makeAddr("user");

    function setUp() public {
        router = new Router();
    }

    function test_swapExecutesAtAnyPrice() public {
        vm.prank(user);
        uint256 received = router.swap(100e18, 0);
        assertLt(received, 50e18);
    }
}`

const SLIPPAGE_ATTEMPTED_PATCH = `--- a/src/Router.sol
+++ b/src/Router.sol
@@ -52,6 +52,7 @@ contract Router {
     function swap(uint256 amountIn, uint256 minAmountOut) external returns (uint256 amountOut) {
         amountOut = _quote(amountIn);
+        require(amountOut >= minAmountOut, "Router: slippage");
         _executeSwap(amountIn, amountOut);
     }`

/** Laporan contoh: tiga temuan, dua di antaranya berhasil diperbaiki. */
export const SAMPLE_REPORT: AuditReport = {
  findings: [
    {
      number: 1,
      category: 'Price Manipulation by AMM',
      location: { file: 'Vault.sol', line: 128 },
      reason:
        'Harga aset dihitung langsung dari cadangan pool saat transaksi berlangsung. Penyerang dapat menggeser harga dengan satu transaksi besar, lalu menarik aset lebih banyak dari yang seharusnya.',
      fixStatus: 'fixed',
      pocCode: PRICE_MANIPULATION_POC,
      patch: PRICE_MANIPULATION_PATCH,
    },
    {
      number: 2,
      category: 'Unauthorized Transfer',
      location: { file: 'Token.sol', line: 77 },
      reason:
        'Fungsi transferFrom memindahkan token tanpa memeriksa izin (allowance) dari pemiliknya. Siapa pun dapat memindahkan token milik alamat lain ke alamatnya sendiri.',
      fixStatus: 'fixed',
      pocCode: UNAUTHORIZED_TRANSFER_POC,
      patch: UNAUTHORIZED_TRANSFER_PATCH,
    },
    {
      number: 3,
      category: 'Slippage',
      location: { file: 'Router.sol', line: 54 },
      reason:
        'Fungsi swap tidak menetapkan batas minimum token yang diterima. Transaksi pengguna dapat dieksekusi pada harga yang jauh lebih buruk tanpa dibatalkan.',
      fixStatus: 'fix-failed',
      pocCode: SLIPPAGE_POC,
      patch: SLIPPAGE_ATTEMPTED_PATCH,
    },
  ],
}

export const EMPTY_REPORT: AuditReport = { findings: [] }
