# JadeWard: pre-deploy review of STARFISH 2.0 beta

Review of this package at `e9c8bf9` (source commit `d10380e8e`), led by Saturn. Version 1.1, December 17, 2026: the second pass on generated code and constants is in.

**Result.** Nothing found that should stop deployment. Two Low and 18 notes.

| File | What it is |
|---|---|
| `JadeWard-Tacit-Starfish-Beta-Pre-Deploy-Review.pdf` | The report |
| `JadeWard-Tacit-Starfish-Review-Summary.pdf` | Summary of the five JadeWard reviews of STARFISH, December 8 to 17, and of what is deployed. Version 1.0, December 19 |
| `after-deploy/` | Source, pins and mainnet compared on December 19, with the script and its outputs |
| `REPORT.md` | The same, as text |
| `tests/JadeWardPoC.t.sol` | SB-1 (an exodus binding taken with a key pair seen elsewhere) and N-1 (the fee of an entry passed over) |
| `tests/JadeWardMissing.t.sol` | Six tests for checks of `land` that no test of the suite held |
| `patches/engine_cap_reclaim.diff` | One line in the scenario engine: it counted a deposit's funded amount where the contract counts its cost |
| `mutation/mutate.py`, `mutation/results.json` | The mutation campaign on `src/TacitBlocksV2.sol`: 55 mutants, as run |
| `executed_checks.md` | Every command run, with its result |
| `second-pass/` | The scripts of version 1.1 (below) |

## Findings

| Id | Finding | Severity | Evidence |
|---|---|---|---|
| SB-1 | A key pair revealed in one exodus is open on every deployment the seed uses later, and the package does not say so | Low | Executed |
| SB-2 | With no payee named, the forced-queue fee goes to whoever lands | Low | Read |

The notes are in section 6 of the report. Three of them were shown by run and come with a fix or a test:

- **N-3.** `fv/halmos/TacitBlocksV2Fixture.sol` holds an older bytecode (24,509 bytes; the contract compiles to 24,323). The 11 checks pass on both.
- **N-14.** `block/src/tests/engine.rs:832` models an early reclaim by the funded amount. The contract counts the cost and is right. A larger replay set fails at seed 1019, block 48.
- **N-15.** Six checks of `land` have no test: lines 1081, 1084, 1098, 1118, 1130 and 1136.

## Run it

From `contracts/starfish/`, with the pinned toolchain (`docs/REPRODUCE.md`).

```sh
# the two proofs of concept and the six missing tests
cp ../../review/jadeward/tests/*.t.sol test/
forge test --match-test test_JW

# the scenario engine against the contract, at scale (fails at seed 1019 as shipped, passes with the patch)
git apply ../../review/jadeward/patches/engine_cap_reclaim.diff
(cd block && TACIT_V2_REPLAY_OUT=$PWD/../test/fixtures/large.dat TACIT_V2_REPLAY_SEEDS=400 TACIT_V2_REPLAY_BLOCKS=60 \
  cargo +1.100.1 test --locked --release random_fixture)
TACIT_V2_REPLAY=test/fixtures/large.dat forge test --match-contract Replay --gas-limit 9223372036854775807

# the Halmos checks on the current bytecode: regenerate the fixture from GenFixture.s.sol's output, then
FOUNDRY_TEST=fv/halmos halmos --root . --match-contract TacitBlocksV2HalmosC

# the mutation campaign (about 5 minutes a mutant; it restores the source when it ends)
python3 ../../review/jadeward/mutation/mutate.py
```

Remove the copied tests and `git checkout` the engine before building pins: the tests change nothing in `src/`, but they are not part of the package.

## Version 1.1: the second pass

Version 1.0 listed eleven things it had not covered. Eight are now done or reduced. Nothing new was found; two notes were added (N-18, N-19).

| Check | Result |
|---|---|
| Rebuild of the generated verifier with solc 0.8.30 (command C in full) | All 44 generated files identical to `verifier/build/`; the three creation hashes are the README's; 36 kernel code hashes recomputed |
| Public values: one bit flipped in each of the 576 bytes, native verifier | 576 rejected |
| Guest ELF, disassembled | 22 syscall instructions, each with a constant code; deepest chain of direct calls 33,904 bytes for 64 MiB of stack |
| Poseidon2 round constants | Regenerated: equal to Plonky3's at 20 partial rounds and to the fork's table at 30 |
| WHIR figures for the shrink and the hiding wrap | Recomputed term by term (section 6 of the report) |
| `prod-759024ee.patch`, patched `sha2` | Read: prover side only; a 23-line shim |
| `TacitV2Hasher` | Every vector reproduced with an independent Poseidon2 and SHA-256 compression; the generator's output is the committed file |
| `Groth16Verifier.sol` | Differs from SP1 v6.1.0's in the pragma and delta only; delta is the key file's |
| Deploy script | Read in full; the 51 CREATE3 places recomputed from deployer and salt |

```sh
# from second-pass/, python3 with pycryptodome and capstone
python3 guest_syscalls.py <guest.elf> 7        # every syscall site
python3 guest_stack.py <guest.elf>             # frames, call depth, recursion
python3 poseidon2_constants.py <Plonky3 checkout> <ziren>/crates/primitives/src/lib.rs
python3 hasher_vectors.py <Plonky3 checkout> test/fixtures/exodus-hashes.json programs/pins.json
python3 groth16_key.py test/fixtures/praxis-groth16_vk.bin src/sp1-praxis/Groth16Verifier.sol
python3 create3_places.py script/create3.json
python3 kernel_hashes.py <rebuilt build dir>
```

## What was not covered

Section 7 of `REPORT.md` (section 10 of the PDF). What is left: everything marked pending in `docs/SURFACE.md` and the rebuild at the final addresses, command D of the Ziren folder, the hiding property of the proofs, the fork's code that is unchanged from upstream, a fork run of the deployment, and the Praxis ceremony transcript.
