# Checklist

> **Status since deployment.** This is the list the reviewers worked from before the deployment; the beta has been live since December 16, 2026. Part of it was re-run against mainnet by JadeWard on December 19, 2026 (`review/jadeward/`, summary, section 7), and the compiled-code and deployed-code checks can be repeated with `contracts/starfish/script/verify-pins.sh <RPC URL>`. Operator settings named here, for example `BLOCK_KEYS=6`, were the launch values for the review: operators tune them, and they are not part of the immutable contracts.

## Final: review now

- [ ] Block program: `block/src/`
- [ ] Spend relation, AIR and parameters: `spend/src/`, `vendor/p3-uni-stark/`
- [ ] `TacitV2Hasher`
- [ ] SP1 verifier on the Praxis key: `src/sp1-praxis/`, and its wrapper `SP1BlockVerifier`
- [ ] Ziren leg wrapper and streaming gate: `ZirenBlockVerifier`, `ZirenStreamGate`, `IZirenStream`
- [ ] `TacitSeatsV2`, `FixedTurns`
- [ ] Periphery: `TacitV2Boxes`, `TacitV2Zap`, `TacitV2Calls`, `TacitV2Lens`
- [ ] `TacitBlocksV2`
- [ ] Deploy script logic and launch values: `script/DeployTacitBlocksV2.s.sol`
- [ ] Ziren proving-system fork, key catalog, exporter and key derivation: `ziren-review/`
- [ ] The invariants in [INVARIANTS.md](INVARIANTS.md) and the limits in [TRUST-AND-LIMITS.md](TRUST-AND-LIMITS.md)

## Also final at this commit

- [ ] Both guest ELF hashes and program keys (both rebuild to their pins)
- [ ] Generated Ziren entry verifier at its final address: code hash, 36-kernel list
- [ ] `FINAL_ZIREN_PROGRAM_VKEY`, `programs/pins.json`, `script/create3.json`

## Supplied for review

- [ ] Mainnet-fork rehearsal and deploy simulation, including what they did not exercise: [REHEARSAL.md](REHEARSAL.md). A forced spend taken and paid by a block is among the things not exercised
- [ ] Slither triage: [SLITHER.md](SLITHER.md)
- [ ] One-command bytecode check: `contracts/starfish/script/verify-pins.sh`

## Must be true on deploy day

- [ ] The tree being deployed is the reviewed commit plus reviewed deltas, nothing else
- [ ] `forge test` passes with no failures, including the code-pin and core-size tests
- [ ] Both guests rebuild to the pinned ELF hashes and program keys
- [ ] `SPEND_VK` is the relation id of the reviewed `spend/`
- [ ] Verifier set is [Ziren leg, SP1 leg], in that order, each with the pinned code and pointing at the pinned verifier
- [ ] The Ziren entry's creation transaction has been replayed: it starts with no recorded proofs
- [ ] Every CREATE3 place is empty before deployment and holds the expected code after it, at the address in `create3.json`
- [ ] The switched-TAC salt still gives `0x00000000000032A8b4B1cC7f99b5403Ae705715e` from the final core address and compile
- [ ] Governance is the intended multisig, with the intended signers and threshold
- [ ] TAC, DAI, wstETH, Permit2 and the boxes' second argument are the addresses in [SURFACE.md](SURFACE.md)
- [ ] Caps, window, force delay, minimum forced length, force fee and house seats are the values in [SURFACE.md](SURFACE.md)
- [ ] The deploy script's own `check` passes against the deployed contracts
- [ ] Deployed bytecode is verified on a public explorer
- [ ] Every Ziren prove leg runs with `RUST_MIN_STACK=67108864` and `RECURSION_SHARD_BATCH_SIZE=6`, on a binary built with `RUSTFLAGS="-C target-cpu=x86-64-v4"`. Without the stack setting the prover can segfault on real blocks, and a block nobody can prove leads to limit 3 in [TRUST-AND-LIMITS.md](TRUST-AND-LIMITS.md)
- [ ] The leader runs with `BLOCK_KEYS=6`, and its tip-coverage check is re-tuned for 6-key blocks (it counts spends). A full 45-key block takes about 55 minutes to prove. Obligated forced entries are read even above the cap

## Must be true of any guest later run against this deployment

- [ ] The stack-depth check on its ELF passes. This Ziren version has no stack guard band
- [ ] Every `syscall` site in its ELF is resolved and none is the keccak sponge precompile
