# Mainnet-fork runs

## Deploy simulation

The deploy script on a fork of mainnet block 26643409: 50 transactions, 155,967,430 gas. The script's `check()` and `checkCreation` pass on the result.

## Rehearsal

Fork of mainnet block 26643782 (anvil), contracts at `aa8b49cd5` with the final addresses and pins (`src/` is identical at `023bcac8c`), code-pin checks on, impersonated deployer. Both verifier legs checked real proofs.

| Step | Result | Gas |
|---|---|---|
| Deposit 0.001 ETH | accepted | 86,314 |
| Block 1 before its Ziren settlement; block 1 with one SP1 proof byte changed | both refused | |
| Block 1: Ziren settlement, two transactions | settled | 12,795,667 + 5,141,450 |
| Block 1: `land` (SP1 Groth16 on the Praxis key) | landed, state matches | 421,841 |
| Block 2 (spend + exit): same two refusals, then settlement | settled | 12,800,143 + 5,140,141 |
| Block 2: `land` | landed, state matches, exit receiver paid exactly 0.0000999 ETH | 466,503 |
| Force a 64 KiB entry that nobody serves; the same without escrow | accepted; refused | 923,491 |
| Freeze with nothing queued, a day early, or with wrong state bytes | refused | |
| Freeze after 30 days overdue; then a second freeze, a force, a deposit | accepted; all refused | 205,904 |
| Commit, bind; bind before the freeze; exit before the binding settles | accepted; both refused | 46,971 / 178,554 |
| Emergency exit with wrong value, position or asset | refused | |
| Emergency exit of block 2's change note; second exit of it | credited 0.00089415 ETH; refused | 2,907,961 |
| `withdraw`; second `withdraw` | paid exactly the credit; paid nothing | 62,210 |
| `refundForced` + `withdraw`; second `refundForced` | escrow paid back to the poster; refused | 83,397 + 35,285 |

## Not exercised

- A forced spend that a block takes and pays. Only the unserved-entry path ran.
- TAC, DAI and wstETH deposits and exits. ETH only.
- Moves out of the chain with real proofs, `switchTac`, a verifier drop, governance calls.
- Seat turns beyond the open path, competing landers or settlers, public mempool inclusion, a real gas market, reorgs.
- The freeze and settle delays in real time. They were time warps on anvil.
- The leader daemon end to end. Its Ziren settlement client and landing calldata encoder were driven by a script.
- The production Ziren core+compress host binary. The compressed proofs came from another binary of the same fork; every step after compression ran the production script.
- The wallet UI. Spend proofs were real, over scripted notes from a bench builder.
- The prover environment defaults (`RUST_MIN_STACK`, `RECURSION_SHARD_BATCH_SIZE`) now set in the production script were added after these runs.
