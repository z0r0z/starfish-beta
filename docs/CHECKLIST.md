# Checklist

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

## Arrives as a delta: second look

- [ ] Ziren guest ELF hash and program key
- [ ] SP1 guest ELF hash and program key, rebuilt from the final tree (same as pinned now, or the new values)
- [ ] Generated Ziren entry verifier rebuilt at final addresses: creation code against `ziren-review/verifier/`, runtime code hash, kernel list hash
- [ ] `FINAL_ZIREN_PROGRAM_VKEY` in the deploy script (zero now; mainnet deployment refuses while it is)
- [ ] `programs/pins.json`: all code pins, the Ziren values, the guest runtime commit
- [ ] `script/create3.json`: Ziren places, and the unassigned places
- [ ] End-to-end prove time of the final programs against the 1200 s leader window (confirm or change `LAUNCH_WINDOW`)
- [ ] Any formal proofs that are to be relied on, rerun on the final source. None is claimed for this draft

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
