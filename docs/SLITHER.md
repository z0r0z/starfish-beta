# Slither triage

Slither 0.11.6, Foundry 1.5.1, solc 0.8.39, on `contracts/starfish/src/` (identical at source commit `bef6a2274`).

Excluded: `lib/` (solady, forge-std), `sp1-praxis/Groth16Verifier.sol` (generated), tests, scripts, `fv/`. Low, informational and optimization detectors off. The generated Ziren entry and kernels have no Solidity source here and are not covered.

18 results: 2 High, 16 Medium, each triaged below as a false positive. No contract source was changed. This is our triage; please disagree.

| # | Finding | file:line (in contracts/starfish/) | Verdict |
|---|---|---|---|
| 1 | High incorrect-return | `src/TacitV2Hasher.sol:420` (called from fallback, :47) | False positive: the contract is a fallback-only dispatcher; `ret(w)` halting with 32 bytes is the intended end of every function. |
| 2 | High reentrancy-balance | `src/TacitSeatsV2.sol:141-143` (`join`) | False positive: a re-entering `join` would add a second SEAT inside the outer delta, so the outer `delta != SEAT` check reverts; the token is TAC or the switched TAC. |
| 3 | Medium divide-before-multiply | `src/TacitBlocksV2.sol:995` (`forceFeeNow`) | False positive: `(x + UNIT - 1) / UNIT * UNIT` is a deliberate round-up to a whole value unit. |
| 4 | Medium divide-before-multiply | `src/TacitBlocksV2.sol:1484,1489` (`_exit`) | False positive: both floors round against the exiting note and in the chain's favour; units are a separately counted quantity (`exodusTaken`), so the first floor is intended. |
| 5 | Medium divide-before-multiply | `src/TacitBlocksV2.sol:1501-1502` (`_checkOutputs`) | False positive: `leaves.length % 32 != 0` reverts on the line before, so `n` is exact. |
| 6 | Medium divide-before-multiply | `src/TacitBlocksV2.sol:1501,1515` (`_checkOutputs`) | False positive: same exact `n`. |
| 7 | Medium divide-before-multiply | `src/TacitBlocksV2.sol:1501,1524` (`_checkOutputs`) | False positive: same exact `n`. |
| 8 | Medium incorrect-equality | `src/TacitV2Calls.sol:193` (`refund`) | False positive: `amount == 0` only refuses an empty refund; dust sent in makes it non-zero and is refunded. |
| 9 | Medium incorrect-equality | `src/TacitSeatsV2.sol:185` (`claim`) | False positive: compares the caller's own stored records, not a balance. |
| 10 | Medium incorrect-equality | `src/TacitSeatsV2.sol:253` (`turn`) | False positive: zero is the "no seed kept yet" sentinel, and a computed zero seed is mapped to 1. |
| 11 | Medium incorrect-equality | `src/TacitV2Boxes.sol:234` (`reclaim`) | False positive: `amount == 0` only refuses an empty reclaim. |
| 12 | Medium incorrect-equality | `src/TacitV2Calls.sol:326` (`_send`) | False positive: skips a zero-value transfer. |
| 13 | Medium incorrect-equality | `src/TacitBlocksV2.sol:1417` (`commit`) | False positive: zero is the unset sentinel; `block.timestamp` is never zero. |
| 14 | Medium reentrancy-no-eth | `src/TacitBlocksV2.sol:1064` then `:1174` (`land`) | False positive: `land` is `nonReentrant` and `TURNS` is an immutable set at deploy to TacitSeatsV2, whose `turn()` makes no call to untrusted code. |
| 15 | Medium uninitialized-local | `src/TacitBlocksV2.sol:1460` (`paid`) | False positive: a counter that is meant to start at 0. |
| 16 | Medium uninitialized-local | `src/TacitSeatsV2.sol:160` (`moved`) | False positive: stays `address(0)` when the last seat itself is left; used only in the event then. |
| 17 | Medium unused-return | `src/TacitV2Calls.sol:164` (`execute`) | False positive: the clone address is the deterministic `box` already computed from the same salt. |
| 18 | Medium unused-return | `src/TacitV2Calls.sol:194` (`refund`) | False positive: same. |
