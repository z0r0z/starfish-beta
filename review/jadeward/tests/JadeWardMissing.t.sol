// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {TacitBlocksV2} from "../src/TacitBlocksV2.sol";
import {TacitBlocksV2Test} from "./TacitBlocksV2.t.sol";

/// Six checks of `land` that no test of the suite holds: with any one of them removed from src/TacitBlocksV2.sol, `forge test`
/// fails only on the code pins and the pinned size. Each test below passes on the source and fails on its mutant.
contract JW_MissingTests is TacitBlocksV2Test {
    /// `:1081`. The nullifiers a block publishes are the ones its words commit to.
    function test_JW_aNullifierListThatIsNotTheWordsIsRefused() public {
        Blk memory b = _still();
        bytes memory words = _words(b);
        TacitBlocksV2.Lists memory l = _lists(b);
        l.nullifiers = new bytes32[](1);
        l.nullifiers[0] = bytes32(uint256(1));
        vm.expectRevert(abi.encodeWithSelector(TacitBlocksV2.BadList.selector, uint8(2)));
        chain.land(words, _proofs(), l);
    }

    /// `:1084`. An anchor the words commit to must be a root some block left.
    function test_JW_anAnchorThatIsNoKnownRootIsRefused() public {
        Blk memory b = _still();
        bytes32[18] memory w = abi.decode(_words(b), (bytes32[18]));
        bytes32 root = bytes32(uint256(0xbad));
        TacitBlocksV2.Lists memory l = _lists(b);
        l.anchors = new bytes32[](1);
        l.anchors[0] = root;
        w[6] = _lh(3, 1, abi.encodePacked(root));
        vm.expectRevert(abi.encodeWithSelector(TacitBlocksV2.UnknownAnchor.selector, root));
        chain.land(abi.encode(w), _proofs(), l);
    }

    /// `:1098`. The deposits a block takes in are the ones its words commit to, not another pending one of the same size.
    function test_JW_aDepositListThatIsNotTheWordsIsRefused() public {
        _deposit(DAI, 1e8, 1e8, bytes32(uint256(7)));
        _deposit(DAI, 1e8, 1e8, bytes32(uint256(8)));
        Blk memory b = _still();
        b.deposits = _dep(DAI, 1e8, 1e8, bytes32(uint256(7)));
        b.pool[2] += 1e8;
        b.shares[2] += 1e8;
        bytes memory words = _words(b);
        TacitBlocksV2.Lists memory l = _lists(b);
        l.deposits = _dep(DAI, 1e8, 1e8, bytes32(uint256(8)));
        vm.expectRevert(abi.encodeWithSelector(TacitBlocksV2.BadList.selector, uint8(4)));
        chain.land(words, _proofs(), l);
    }

    /// `:1130`. The exits a block pays are the ones its words commit to, not the same amount to another address.
    function test_JW_anExitListThatIsNotTheWordsIsRefused() public {
        _seed();
        Blk memory b = _still();
        b.exits = _exit(DAI, 5e5, bob);
        b.pool[2] -= 5e5;
        b.shares[2] -= 5e5;
        bytes memory words = _words(b);
        TacitBlocksV2.Lists memory l = _lists(b);
        l.exits = _exit(DAI, 5e5, carol);
        vm.expectRevert(abi.encodeWithSelector(TacitBlocksV2.BadList.selector, uint8(5)));
        chain.land(words, _proofs(), l);
    }

    /// `:1118`. A deposit whose shares cost more than it paid, at the pool the chain holds, is not taken in.
    function test_JW_aDepositThatNoLongerCoversItsSharesIsRefused() public {
        _seed();
        _deposit(DAI, 1e8, 1e8, bytes32(uint256(9)));
        // a block that halves DAI's shares: the rate doubles
        Blk memory up = _still();
        up.shares[2] = up.shares[2] / 2;
        _land(up);
        Blk memory b = _still();
        b.deposits = _dep(DAI, 1e8, 1e8, bytes32(uint256(9)));
        // the words state the pool the contract itself would count, so only the cost test can refuse the block
        uint256 v = 1e8;
        uint256 cost = (1e8 * (b.pool[2] + v) + b.shares[2] + v - 1) / (b.shares[2] + v);
        assertGt(cost, 1e8, "the shares now cost more than the deposit paid");
        b.pool[2] += cost;
        b.shares[2] += 1e8;
        bytes memory words = _words(b);
        TacitBlocksV2.Lists memory l = _lists(b);
        vm.expectRevert(TacitBlocksV2.Insolvent.selector);
        chain.land(words, _proofs(), l);
    }

    /// `:1136`. An exit the words commit to must name an address: not zero, and nothing above 160 bits.
    function test_JW_anExitToNoAddressIsRefused() public {
        _seed();
        for (uint256 k; k < 2; ++k) {
            Blk memory b = _still();
            uint256 to = k == 0 ? 0 : (uint256(1) << 160) | uint256(uint160(bob));
            b.exits = abi.encode(DAI, uint256(5e5), to);
            b.pool[2] -= 5e5;
            b.shares[2] -= 5e5;
            bytes memory words = _words(b);
            TacitBlocksV2.Lists memory l = _lists(b);
            vm.expectRevert(abi.encodeWithSelector(TacitBlocksV2.BadAddress.selector, 0));
            chain.land(words, _proofs(), l);
        }
    }
}
