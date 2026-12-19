# Tacit V2 "STARFISH" 2.0 beta: pre-deploy review

JadeWard, lead Saturn. Report for Tacit. Version 1.1, 17 December 2026: adds the second pass on generated code and constants (sections 5, 6 and 7).

| | |
|---|---|
| Package | `z0r0z/starfish-beta` at `e9c8bf9`, source commit `d10380e8e` |
| Asked | Security, soundness, completeness, the immutable surface |
| Result | Nothing found that should stop deployment. Two Low and 18 notes |
| Method | Source review of every item marked final, the package's own suites rerun at larger budgets, symbolic checks rerun on the current bytecode, a mutation campaign on the core contract, and the Ziren commands A, B and C in full |
| Status | Everything ran locally. Nothing was sent to a network or a deployed contract |

Paths are under `contracts/starfish/` unless they start with `ziren/` or `exporter/`.

## 1. Verdict

For the items marked **final** in `docs/SURFACE.md`, at the hashes named there, I found nothing that takes, creates or redirects funds on a running chain, and no input that stops an honest user from getting out.

Two things I would settle before deployment:

- **SB-1** (Low). A key pair revealed in one exodus is open on every deployment the seed uses afterwards. Your wallet crate knows this and commits everywhere first. The package under review does not say it, and the contract depends on it.
- **The formal checks do not cover the code in this package as shipped.** The Halmos fixture holds an older bytecode. I regenerated it and the checks pass on the current one (section 5).

What this review does not cover is in section 7. The largest items: the pending deltas, the Ziren command D, and the hiding property of the spend proof.

Version 1.1 goes back over the list version 1.0 left out. The generated verifier rebuilds to the shipped bytecode, byte for byte. The guest binary, the Poseidon2 constants, the hasher, the Groth16 key and the deploy script were each checked by a run. Nothing new was found; two notes were added (N-18, N-19).

## 2. What was done

| Part | How | Result |
|---|---|---|
| `TacitBlocksV2` and periphery | Read in full. 61 candidate issues were listed, and each was checked against the code by hand | SB-1, SB-2, notes |
| Wallet crate (main repository, not in the package) | Key derivation and exodus module read, to judge SB-1 | SB-1 is a known limit there |
| Block program `block/src` | Read against `land`, word by word | No finding |
| Spend relation `spend/src`, `vendor/p3-uni-stark` | Constraint by constraint; vendored crate diffed against upstream | No finding |
| Ziren fork, core chips and runtime | Diffed against ZKM `main` at `438b262d`, every change classified | No finding |
| Ziren fork, shard verifier, zk wrap, in-circuit checks | Read; upstream leads replayed on the fork | No finding |
| Shrink verifier, native and generated EVM | Read; WHIR tail line by line; equality count cross-checked | No finding |
| Project suites | Rerun as shipped, then at 10x the invariant budget and 78x the fuzz budget | As documented; one test gap (N-4) |
| Symbolic checks (Halmos) | Rerun as shipped, then on a regenerated fixture | 11 pass on the current bytecode |
| Mutation campaign | 55 hand-written mutants of the core contract, one per rule | 47 caught, 6 untested checks, 2 equivalent |
| Program against contract | The package's scenario engine at 50x the fixture: 400 random runs landed on the contract | Agreement after one fix to the engine (N-14) |
| Ziren commands | A, B and C in full, bytecode rebuild included | Match, byte for byte |
| Guest ELF, Poseidon2 constants, WHIR figures, prover patch, patched `sha2` | Disassembled, regenerated or recomputed | No finding; N-19 |
| `TacitV2Hasher`, Groth16 key, deploy script | Hasher regenerated and checked against my own implementation; key file parsed; script read in full, 51 addresses recomputed | No finding; N-18 |

**Risk classification.**

| | Impact: High | Impact: Medium | Impact: Low |
|---|---|---|---|
| **Likelihood: High** | Critical | High | Medium |
| **Likelihood: Medium** | High | Medium | Low |
| **Likelihood: Low** | Medium | Low | Low |

Impact is what is lost if the issue is used: funds, the ability to exit, the chain's liveness. Likelihood is how hard it is to use: who can do it, what it costs, what has to be true first. A note is informational: it moves no funds and is listed so the reader knows it.

Reading and running are kept apart below. A line that says "read" was not executed.

## 3. Findings

### SB-1. LOW. A key pair revealed in one exodus is open on every deployment the seed uses later, and the package does not say so

**Where.** `src/TacitBlocksV2.sol:1416` (`commit`), `:1432-1443` (`bind`), `:1451` (`exit`). Owner key: `src/TacitV2Hasher.sol` `ownerOf(bindKey, nullifierKey)`, `spend/src/lib.rs:125-132`.

**What happens.**

1. `bind` reveals `(bindKey, nullifierKey)`.
2. The owner key is `compress(compress(bindKey, tag), nullifierKey)`. No chain id and no contract address enter it, and the wallet derives both keys from the seed alone (`wallet/src/keys.rs:217` in the main repository: labels `tacit-v2-spend-key`, `tacit-v2-bind-key`). The same seed is the same owner on every deployment.
3. `commit` is open to anyone, at any time.
4. A binding goes to the earliest commitment (`:1439`).

So a pair revealed on deployment A can be committed on deployment B for an attacker's address. If B freezes later and the owner has no older commitment there, the attacker binds over the owner inside the 24 h settle period and every note of that owner that has not exited is credited to the attacker.

**This is known to you, and the wallet handles the case it can.** `wallet/src/exodus.rs` (main repository, `32b043f2`) says it in its header, and `exodus_commit_calls` / `exodus_bind_call` commit on every deployment the seed has notes on and refuse to bind until each commitment is mined. Its own words for what is left: "A deployment with no such commitment (one left out, or one the seed's notes reach only after it has bound) is lost to the first copier to commit there."

**What I add.**

- **It is not in this package.** TRUST-AND-LIMITS says exodus exits reveal the nullifier key, under privacy. It does not say that a bind is final for the seed, or that a user of another wallet, or of a list of deployments that is missing one, loses the notes there. The wallet is not part of the package under review, so a reader of the package can't know the contract depends on it for this.
- **Two deployments with this mechanism will be live together.** The chain at `0x0000000000000C9e1D42cBD694a1DD3715e22D83` already has `commit` and `bind` (selectors found in its code, read from mainnet), its owner key is derived the same way (same `owner_from` in its source), and it is not frozen. The beta makes a second one, and a successor would make a third.
- **A deployment made after a seed has bound can't be protected.** The wallet commits where the seed has notes. A contract that does not exist yet has no `commits` to write to, and once it exists the copier can commit as early as the owner. A seed that has bound anywhere should be retired.

**Run.** `tests/JadeWardPoC.t.sol`, `test_JW1_aKeyPairSeenElsewhereTakesEveryExit`, on the package's exodus fixture: the case with no earlier commitment of the owner's. The attacker's only input is the key pair. The owner commits and binds first after the freeze, the attacker binds one second before the settle period ends, the owner's two attempts to rebind are refused with `AlreadyBound`, and the exit credits the attacker the note's full payout. Passes.

**Suggested.**

- Add it to TRUST-AND-LIMITS as an accepted limit, with the wallet rule it relies on.
- State the rule for wallets: after a bind, move what is left to a new seed, and never use the old one on a new deployment.
- If a later version can change the derivation, mix `CHAIN` into the bind key. Then a reveal on one deployment says nothing about another.

### SB-2. LOW. With no payee named, the forced-queue fee goes to whoever lands

**Where.** `src/TacitBlocksV2.sol:1181-1184`.

If word 12 names no payee, the escrow of the entries a block read is paid to `msg.sender`. Outside the leader window anyone may land, and the words, proofs and lists are all in the calldata. A copy of the transaction with a higher fee takes the escrow. The honest lander pays for the proof and gets nothing.

Read, not run. It is avoided by always naming the payee in word 12, which the program binds. Worth a line in the leader's documentation, or a refusal of a zero payee when the escrow is not zero.

### Notes (informational)

**N-1. The fee of an entry passed over is paid to nobody.** `:1169`, `:1020`. You test this on purpose (`test_theEscrowOfEntriesPassedOverIsPaidToNoOne`) and the reason given there is sound. It is not in TRUST-AND-LIMITS, and an honest entry passed over by a censor loses its fee too. I ran it (`test_JW2_...`): still booked after the pass-over, `refundForced` refused before and after a freeze.

**N-2. The genesis note root is never a known root.** The constructor sets `noteRoot` and does not set `knownRoot`. A spend anchored at the empty tree can be neither queued nor, once it leaves the recent 32, landed. Only a deposit-only spend could want that anchor.

**N-3. The Halmos fixture is an older bytecode.** `fv/halmos/TacitBlocksV2Fixture.sol` holds 24,509 bytes of runtime code. The contract in this package compiles to 24,323. See section 5.

**N-4. One fuzz test fails at a larger budget, on its own assumption.** `testFuzz_exitsArePaidAsTheBlockLands` fails at run 4,607 of 20,000 with the receiver `0xD0F6…CbaB`. That is `SWITCHED_TAC`, a dead end the contract credits and does not pay. The test excludes the chain and the three tokens and misses this one. The contract is right.

**N-5. An exit to a dead end is credited to it for good.** By design, tested. A wallet should refuse those six addresses as an exit destination, the unborn switched TAC included.

**N-6. `MAX_FORCED_LEN` may be below the largest honest proof.** 126,976 bytes against a proof of up to about 126,108 plus 2,742 to 2,842 of payload. The estimate rests on a trace width I did not recompute. If right, a rare honest proof must be made again before it can be queued. No funds.

**N-7. `SPEND_VK` pins nothing by itself.** It is the SHA-256 of a description string (recomputed, matches). It is not in the spend transcript and nothing derives it from the AIR. What fixes the spend relation is the guest program key. The checklist line "`SPEND_VK` is the relation id of the reviewed `spend/`" is true and proves little.

**N-8. Spend proof: 128 bits conjectured, 113 by your bound, 96.6 by BCIKS20.** Your own `security_bits` test, run here. Stated so nobody reads 128 as proven.

**N-9. The shrink packet is malleable in 21 fields.** Fields 15764 to 15784 of `raw.bin` can each be changed and the native verifier still accepts (run). `native/steps.py:254` says "One accepted packet per proof". No effect on the statement: the record is keyed by the digest. Don't let anything rely on packet uniqueness.

**N-10. `verify` reads a record, and the record is for good.** Once anyone streams a proof for a digest, `ZirenBlockVerifier.verify(publicValues, anything)` is true for everyone. Replay is stopped by word 0 (`NotOnTop`), which I checked. Stated because it is easy to forget when the leg is reused.

N-11 is withheld from this copy.

**N-12. Everything in claims 4 and 5 hangs on the shrink key pin.** The zk wrap key and every chip height are constants taken at derivation. `ZKM_IMM_WRAP_VK` and the feature set change what is derived. The derivation conditions deserve a line in the checklist.

**N-13. `reject-cases.json` is narrow.** It mutates jagged-eval fields, six public-value bytes and the zero digest. Not exercised: non-canonical field encodings, truncated or extended inputs, state reuse across digests, direct calls to a module. By reading, each is refused.

**N-14. The scenario engine models an early reclaim by the funded amount; the contract counts the cost.** `block/src/tests/engine.rs:832` adds `p.amount` to the pool to decide whether a deposit is past its cap. The contract adds the shares' cost (`:825`, `_pastCaps(asset, _cost(asset, shareCount))`), and its comment says why. The contract is right. None of the 8 fixture seeds reaches the case, so the committed replay passes, and the larger set your own test header invites fails at the 20th run. One line: `patches/engine_cap_reclaim.diff`.

**N-15. Six checks of `land` have no test.** Section 5, mutation campaign. Tests given.

**N-16. A deposit paid at the exact cost stops being takeable as soon as any fee lands.** The rate only rises. The deposit stays reclaimable. Wallets should always fund with slack; the overage comes back.

**N-17. Governance on chain today.** `0x006C…49F2` is a 45-byte proxy to `0xd54c…4fb0`, five owners, `threshold()` returns 2. It is not a standard Safe. TAC (`0xA131…8279`) is 2,982 bytes, not a proxy, no `owner()`. The core and switched-TAC addresses hold no code yet. Read through a public endpoint on 16 December; confirm on deploy day.

**N-18. `checkEntryBinding` compares the pins file with itself.** `script/DeployTacitBlocksV2.s.sol:1394` checks that `ziren.entry_application` equals `ziren.program_vkey`, two fields of `pins.json`. The entry shows no key on chain, so what ties its code hash to the program key is the rebuild of the verifier from the machine description. That rebuild reproduces here (section 6). Whoever signs off the final pins should run it at the final addresses, not rely on the script's check.

**N-19. The shrink's 145 bits count the 28-bit grind.** Without it, each WHIR query phase is worth 117.4 to 119.5 bits, each folding step 117.6 to 123.6 and the batching 114.2 at the 544-stripe cap. The folding and batching figures use a proximity-gap bound from a 2026 preprint (ePrint 2026/2056, Theorem 4.4). Under the earlier bound the code also carries, the folding steps are worth 111.0 to 115.0. Table in section 6. Stated so nobody reads 145 as a figure that holds with no grinding.

## 4. Checked and found in order

**Core contract.** Solvency per asset on landing, pools equal to the contract's own count, deposits backed by what arrived, credits paid once, the switched TAC fully backed, exodus exits within the frozen pool. One state, once (`NotOnTop`). Overdue entries reached in order. Pass-over only when stuck. Reentrancy lock on every value-moving entry point. Dead ends screened on deposit, withdraw, fee payee and retire. Verifier drops: notice, grace, one always left, index 0 only from a stuck retired chain.

**Boxes, Zap, Calls, Lens.** Signatures bound to owner, asset, epoch and domain; `revoke` writes only the caller's own slots; the zap pulls only from its caller; a router escrow does only what its intent says. The Lens precheck fails open on the turn in some blocks; it guards gas, not funds.

**Program against contract, read side by side.** Both price every spend of a block at the rate before the block, so a deposit's cost is the same on both sides whatever else the block holds. The cap is counted in a different order on each side and the count only grows, so the result is the same. A queued exit stays takeable: the rate only rises, and its keys can only be used by a valid proof of the same spend. A builder can't call a queued note spent without a membership proof. The Lens repeats `_admit` check for check.

**Block program.** Nullifier insertion needs the true predecessor and an empty slot, on paths of fixed depth. One body, one deposit nullifier. A queued entry the guest takes is one `land` accepts: same cost formula, same caps word, same anchors. No panic found on posted bytes; both guests build with overflow checks.

**Spend relation.** Balance holds over the integers. A dead input carries no value. A note has one nullifier. The body hash is bound by Fiat-Shamir, with all 61 public values absorbed before the first challenge. Malformed proofs are refused without a panic. The vendored crate differs from upstream in `verifier.rs` only, and the change can't drop a constraint.

**Ziren fork.** Every change against ZKM `main` adds a constraint or is host or test code. The fork already closes what I had open against upstream: the keccak shard, lookup arity, precompile pointer bounds, the CloClz padding row, the program padding row, `initial_timestamp`, the zk real height, the verifier's environment reads. The pinned guest reaches input reads, WRITE, SHA_EXTEND, SHA_COMPRESS, COMMIT, COMMIT_DEFERRED_PROOFS and HALT, and nothing else.

**Shrink verifier on chain.** Program key, `vk_root` and the shrink key root are literals in the generated code. All 683 equalities and 32 digest-byte checks of the program are in the kernels: 715 call sites counted, 683 + 32. The WHIR tail matches the Rust verifier on twelve steps. Short calldata, a codeless callee and out-of-gas all fail closed.

## 5. Tests and formal checks

### As shipped

| Run | Result |
|---|---|
| `forge test` (forge 1.5.1) | 422 pass, 1 fails (`test_theCodePinsAreTheCompiledCode`, expected) |
| `FOUNDRY_TEST=fv/adversarial forge test` | 16 pass |
| `block`: `cargo test` | passes |
| `spend`: `cargo test --release` | 15 pass, 3 ignored |
| `spend`, ignored: malformed proofs | 2,000 structural and 1,000 byte mutants, no panic, none accepted |

### At a larger budget

| Run | Budget | Result |
|---|---|---|
| Invariants in `test/` | 2,500 runs of 120 calls | 7 pass |
| Invariants in `fv/adversarial` | 2,500 runs of 120 calls, 300,000 calls each | 5 pass |
| Fuzz tests | 20,000 runs each | 30 pass, 1 fails (N-4) |

### Symbolic (Halmos 0.3.3)

| Suite | As shipped | On the current bytecode |
|---|---|---|
| `TacitBlocksV2HalmosC`, 11 checks | 11 pass, on a 24,509-byte fixture | **11 pass**, fixture regenerated with `GenFixture.s.sol`, 24,323 bytes |
| `TacitBlocksV2Halmos`, 5 checks | `setUp` fails: Halmos can't run the constructor's SHA-256 | same |

`check_layout` passes on the regenerated fixture, so the storage slots the checks write are the right ones.

### Mutation campaign

55 mutants of `src/TacitBlocksV2.sol`, written by hand, one per rule of INVARIANTS.md: a check removed or weakened on one line. Each ran against `forge test` and, if that did not catch it, against the `fv/adversarial` profile. A neutral mutant (a constant changed with no rule changed) set the baseline: two tests fail on any change of bytecode (`test_theCodePinsAreTheCompiledCode`, `test_theCoreSizeIsTheOnePinned`) and are not counted.

| | Mutants |
|---|---|
| Caught by a test of behaviour | 47 |
| Survived | 8 |

The eight:

| Line | Check removed | Verdict |
|---|---|---|
| `:1081` | nullifier list against word 5 | No test. Test given |
| `:1084` | an anchor must be a known root | No test. Test given |
| `:1098` | deposit list against word 7 | No test. Test given |
| `:1118` | a deposit's shares cost no more than it paid | No test. Test given |
| `:1130` | exit list against word 8 | No test. Test given |
| `:1136` | an exit names an address | No test. Test given |
| `:959` | a queued entry names its poster's own deposit | Equivalent: the key is already built from `msg.sender` |
| `:655` | one verifier stays, at `drop` | Equivalent: `scheduleDrop` already holds it, and nothing lowers the count in between |

So six checks of `land` are held by no test. INVARIANTS.md lists tests for A3; they cover the leaves and memos list and the moves, not the nullifiers, deposits or exits lists. The contract has every one of these checks. If a later change dropped one, the suite would stay green apart from the size pin.

`tests/JadeWardMissing.t.sol` has one test for each. All six pass on the source, and each fails on its mutant (run).

The `:1118` one is worth a second look. My first test did not catch its mutant, because the pool check at `:1148` refused the block first. With the pool word set to what the contract itself counts, only `:1118` stands between a block and a pool that takes in more than the depositor paid. It is the contract's own guard against a wrong block program, and it had no test.

### Program against contract, at scale

`block/src/tests/engine.rs` makes random runs with the real block program, and `TacitBlocksV2Replay.t.sol` lands each block on the contract and compares state, note root, pools, credits and balances after every one. The committed fixture has 8 runs. I made more.

| Run | Result |
|---|---|
| Rust model alone, 200 seeds of 150 blocks: 28,875 blocks, 66,671 spends | passes |
| 60 runs (seeds 1000 to 1059) landed on the contract | **fails**: `TooSoon()` at seed 1019, block 48 |
| The same after a one-line change to the engine | passes |
| 400 runs: 23,806 blocks, 55,076 spends | **passes**: agreement after every block |

The failure is the engine's (N-14). After the change, 400 random runs agree block by block. That is the strongest run I have for R4.

### Hasher, Groth16 key and deploy script

| Check | Result |
|---|---|
| `TacitV2Hasher`: constants in `exodus-hashes.json` against the Poseidon paper's generator at 8 full and 20 partial rounds | Equal, and equal to Plonky3's literals. Diagonal equal to the documented one |
| The vector file against my own Poseidon2 and my own SHA-256 compression | 64 permutations, 256 `compress`, 256 `h64`, 128 leaves, 128 nullifiers, 128 owners, 24 note paths, both 32-level empty trees: all equal. The empty note root is the one in `pins.json` |
| `gen-hasher.mjs` run again | Output is the committed `TacitV2Hasher.sol`, byte for byte. The generator imports keccak from a file that is not in the package; I supplied keccak-256 |
| `Groth16Verifier.sol` against SP1 v6.1.0's | Differs in the pragma and the four delta constants, nothing else |
| Delta against `praxis-groth16_vk.bin` | Same point: x equal, on the curve, sign as the file's flag says. Alpha and the 6 public-input points also equal. The file's SHA-256 is `VERIFIER_HASH` |
| Deploy script, 1,470 lines, read in full | No finding. On mainnet every value taken from the environment is either refused unless canonical or fixed by a pin: governance, caps, timings, turns, tokens, Permit2, the live chain, the TAC salt. The chain's place is fixed by the mined `SWITCHED_TAC`, and with it the deployer |
| The 51 CREATE3 places of `create3.json`, recomputed from deployer and salt | 51 match, every salt is the deployer's, none repeats. Calls, Lens and Gate are unset |
| "No constructor here keeps its caller" (`_sameRuntime`) | True for every contract the check is used on. The router, whose constructor creates a contract, has its own check |

As packaged, a mainnet run is refused by named checks, which is what SURFACE.md says: the Ziren pins are placeholders, `FINAL_ZIREN_PROGRAM_VKEY` is zero, three places and three code pins are unset. One detail for the final build: the places file holds 40 kernel places and the provisional build has 36, so `deployZiren` needs `ZirenKernelCount` in the file. I did not run the deployment on a fork, for the same reason. The Praxis ceremony itself (283 contributions) is not in the package and was not checked.

## 6. Ziren commands run

| Command | Result |
|---|---|
| Archive hashes, guest ELF, `vk_map.bin`, `Cargo.lock` | match the README |
| A: `vk_root` from `vk_map.bin` | `0x0086542d…8052`, match, 42 s |
| B: machine description to verifier program | `program.bin` identical, 30,641 operations |
| C, native half: replay, re-export, compile | `machine.json`, `statement.json`, `raw.bin`, `program.bin` identical; `verify-packet`: accepted |
| The 126 packet cases of `reject-cases.json`, native | 126 rejected |
| My sweep: +1 mod p on every 97th word of the packet | 668 mutations, 0 accepted |

| C, bytecode half: rebuild with solc `0.8.30+commit.73712a01` | All 44 generated files identical to `verifier/build/`: 36 kernels, 3 modules, 4 creation files, `native.json`. The three creation hashes are the README's. 366 s |
| Kernel code hashes of `native.json`, recomputed from the runtime code | 36 of 36 |
| Public values: one bit flipped in each of the 576 bytes, honest proof, native | 576 rejected (`public values digest mismatch`) |

Not run: command D (120 GB). The zero-digest case can't be put to the native tool, which derives the digest from the values. I ran C with pycryptodome 3.24.1; the README names 3.23.0.

The rebuild changes what the kernel reading means. I read 3 kernels of 36 line by line. All 36 are now shown to be the generator's output for the pinned machine description, so what has to be right is the generator, which I read.

### Guest binary

`guest.elf`, SHA-256 `cd3dcae9…204c`, disassembled.

| Check | Result |
|---|---|
| Syscall instructions | 22, in 5 functions. HALT 1, WRITE 1, COMMIT 8, COMMIT_DEFERRED_PROOFS 8, HINT_LEN 1, HINT_READ 1, SHA_EXTEND 1, SHA_COMPRESS 1. The codes are the fork's |
| Where each code comes from | A constant loaded one or two instructions before the syscall. No branch or direct jump lands between the load and the syscall |
| Stack | Starts at `0x7f000000`, 64 MiB reserved. No dynamic stack allocation. Largest frame 19,456 bytes (`tacit_block_v2::run`). Deepest chain of direct calls 33,904 bytes. Recursion only in the core sort routines, a Plonky3 transpose and the panic path |
| Heap against stack | The allocator refuses an allocation that would pass the live stack pointer or reach the input region (`syscalls/memory.rs`) |

The 367 indirect call sites were not followed, so the depth figure is for direct calls.

### Poseidon2 constants

| Check | Result |
|---|---|
| The Poseidon paper's generator at 8 full, 20 partial rounds | Gives Plonky3's KoalaBear constants exactly, so my run of the generator is the right one |
| The same generator at 8 and 30 | Gives the fork's 38 rows exactly (`crates/primitives/src/lib.rs`) |
| Copies of the table | The gnark circuit, the C++ header, `vk_root.py` and kernel 51 to 52 each carry the same 158 constants |
| Internal diagonal of the AIR | Plonky3's |

The round-number script gives 8 and 20 for 128 bits on this field. 30 is the same permutation structure with ten more partial rounds. I did not assess the cryptanalysis the fork cites for the choice.

### WHIR figures, recomputed

Bits per term before any grinding, from the schedules the code resolves at stacking height 21. I checked the query and domain arithmetic by hand and against the generated tail (49, 41, 30, 27, 24 queries on domains of 2^24, 2^21, 2^19, 2^17, 2^15).

| Term | Shrink (on chain) | Hiding wrap |
|---|---|---|
| Query phases | 117.4 to 119.5 | 112.0 to 115.0 |
| Folding steps, bound charged by the code | 117.6 to 123.6 | 115.7 to 120.7 |
| Folding steps, earlier bound at multiplicity 3 | 111.0 to 115.0 | 107.1 to 114.5 |
| Batching at the 544-stripe cap | 114.2 | 115.2 |
| Grind per challenge | 28 bits (27.99 credited) | 27 bits (26.99) |
| Target with the grind counted | 145 (batching 128) | 129.5 |

Every term meets its target once the grind is counted. The bound the code charges is from a 2026 preprint; I checked the arithmetic, not the code's transcription of that theorem (N-19).

### Prover patch and patched `sha2`

`prod-759024ee.patch` touches the prover only: batch size from the environment, cached debug switches, faster proof-of-work search that asserts the witness it returns. No verifier check changes. The `sha2` the guests build against (`ziren-patches/RustCrypto-hashes` at `dbfdbd08`) differs from the published 0.10.9 by one switch and one 23-line file, which builds the message schedule from the block and calls the two SHA-256 syscalls on stack arrays.

The keccak sponge shard that was open on ZKM `main` at `438b262d` was already closed in your fork, and your guest doesn't call keccak. ZKM fixed it upstream on December 17 (PR #634).

## 7. Not covered

Version 1.0 listed eleven items here. Eight are now done or reduced (sections 5 and 6). What is left:

- Everything marked **pending** in SURFACE.md, and the rebuild at the final addresses.
- Command D, the shrink key root from source (120 GB).
- The hiding property of the spend proof and of the zk wrap. Only soundness was reviewed.
- The Ziren fork's code that is unchanged from upstream was not re-read; its status is the upstream review's.
- 33 of the 36 kernels were not read line by line. They are the generator's output, byte for byte.
- The theorem behind the folding and batching figures, and the cryptanalysis behind 30 partial rounds.
- Indirect calls in the guest's stack depth.
- A fork run of the deployment, and the Praxis ceremony transcript.

## 8. Files

| File | What it is |
|---|---|
| `tests/JadeWardPoC.t.sol` | `test_JW1_…` (SB-1) and `test_JW2_…` (N-1). Drop in `test/`, `forge test --match-test test_JW` |
| `tests/JadeWardMissing.t.sol` | Six tests for the checks of `land` no test held |
| `patches/engine_cap_reclaim.diff` | The one-line change to the scenario engine (N-14) |
| `mutation/mutate.py`, `mutation/results.json` | The mutation campaign, as run |
| `executed_checks.md` | Every command run, with its result |
| `second-pass/` | The scripts of version 1.1: ELF disassembly, constant regeneration, hasher vectors, key file, CREATE3 places, WHIR figures |
