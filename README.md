# Tacit V2 "STARFISH" 2.0 beta: source and independent review

**Live on Ethereum mainnet since block 26,645,808 (December 16, 2026, 22:14 UTC).** This repository holds the source of the beta as it is deployed, the notes written for its reviewers, and the independent security reviews by JadeWard.

- **The reviews** are in [`review/jadeward/`](review/jadeward/):
  - [Summary of the five reviews, and of what is deployed](review/jadeward/JadeWard-Tacit-Starfish-Review-Summary.pdf) (PDF, 12 pages, version 1.0, December 19, 2026)
  - [Pre-Deploy Review of the beta](review/jadeward/JadeWard-Tacit-Starfish-Beta-Pre-Deploy-Review.pdf) (PDF, 17 pages, version 1.1, December 17, 2026), with its tests, patches and reproduction files in the same folder
- **For researchers:** the Starfish docs, [tacit.finance/starfish/docs/#researchers](https://tacit.finance/starfish/docs/#researchers), link the reproduction guide, the machine-checked work and a backup copy on IPFS.
- **Development** continues in [`z0r0z/tacit`](https://github.com/z0r0z/tacit). This repository is a snapshot: `contracts/starfish/` is that repository's folder at commit `58a15f340` (December 19, 2026), plus the reviewer's folder.

## What this is

A chain of notes on Ethereum holding ETH, TAC, DAI and wstETH. Users prove their own spends, a leader proves a block of them, and one contract (`TacitBlocksV2`) lands the block only if two independent verifiers accept it. If nobody serves the chain, anyone can freeze it and every note leaves with no proof system at all.

The contracts have no proxy and no upgrade path. What is deployed is what runs.

Spends inside the chain are built to hide who pays whom. Deposits and exits are public. What that claim does and does not mean, and which parts of it are machine-checked, is on the [privacy page](https://tacit.finance/starfish/docs/privacy/). **The reviewers did not review the hiding property** (see below).

## Deployed

Mainnet, from [`contracts/starfish/script/create3.json`](contracts/starfish/script/create3.json). The code pins are in [`contracts/starfish/programs/pins.json`](contracts/starfish/programs/pins.json).

| Contract | Address | Role |
|---|---|---|
| `TacitBlocksV2` | [`0x000000000000001a8f86d612db457d7c0252a282`](https://etherscan.io/address/0x000000000000001a8f86d612db457d7c0252a282) | core: holds all funds and lands the blocks |
| `TacitV2Zap` | [`0x0000000000005D6d505cdA49ff6C6B2Fa23c3632`](https://etherscan.io/address/0x0000000000005D6d505cdA49ff6C6B2Fa23c3632) | permit, Permit2 and wstETH deposit helper |
| `TacitV2Boxes` | [`0x0000000000004a589bA6E2edA4B4f4909bba600c`](https://etherscan.io/address/0x0000000000004a589bA6E2edA4B4f4909bba600c) | deposit boxes |
| `TacitSeatsV2` | [`0x000000000001c30175A9c8d3f72CD1b756FcD312`](https://etherscan.io/address/0x000000000001c30175A9c8d3f72CD1b756FcD312) | turn order (`TURNS`): house seats and staked TAC seats. `script/create3.json` keys this place `FixedTurns` |
| `ZirenBlockVerifier` | [`0x0000000000005E0dDc8E5D477Bcda62E21B5F1FC`](https://etherscan.io/address/0x0000000000005E0dDc8E5D477Bcda62E21B5F1FC) | verifier leg 0 (Ziren), wrapper |
| `SP1BlockVerifier` | [`0x000000000000D3a9d3c6ca12d444d32e4E42681B`](https://etherscan.io/address/0x000000000000D3a9d3c6ca12d444d32e4E42681B) | verifier leg 1 (SP1), wrapper |
| `SP1VerifierPraxis` | [`0x000000000000fa120efbce808Fb2E21a1fba21f6`](https://etherscan.io/address/0x000000000000fa120efbce808Fb2E21a1fba21f6) | SP1 proof verifier on the Praxis ceremony key |
| Ziren entry verifier | [`0x000000000001a133bB85ca514d60EF5A62ACbeEa`](https://etherscan.io/address/0x000000000001a133bB85ca514d60EF5A62ACbeEa) | verifier leg 0, proof verifier (36 kernels, at the addresses in `script/create3.json`) |
| `ZirenStreamGate` | [`0x0000000000015049BB296F7709d3994B1eC5Cd17`](https://etherscan.io/address/0x0000000000015049BB296F7709d3994B1eC5Cd17) | stateless helper for multi-transaction proof streaming |
| `TacitV2Hasher` | [`0x000000000000D60948F04baE9eEF705346924947`](https://etherscan.io/address/0x000000000000D60948F04baE9eEF705346924947) | exodus hashes |
| `TacitV2Calls` | [`0x000000000001D6c63B3B5A3013AB50215C407aFB`](https://etherscan.io/address/0x000000000001D6c63B3B5A3013AB50215C407aFB) | exit-and-call router |
| `TacitV2Lens` | [`0x0000000000013D13b17F26Ed92c1A145c047EF05`](https://etherscan.io/address/0x0000000000013D13b17F26Ed92c1A145c047EF05) | read-only landing precheck |

The Ziren entry verifier is made of the entry contract above, `ZirenWhirTail`, `ZirenClosing` and 36 kernel contracts. Their addresses are in `script/create3.json`.

Governance is the multisig [`0x006CD14F36F65eCbB29b2519cCBe63A0DC8549F2`](https://etherscan.io/address/0x006CD14F36F65eCbB29b2519cCBe63A0DC8549F2).

Read from the chain at block 26,666,596: leader window 1,200 s, force delay 3,600 s, minimum forced entry 65,536 bytes, force fee 0.001 ETH, 10 house seats, seat stake 1,000 TAC, seat slot 50 blocks. The deposit caps in [`docs/SURFACE.md`](docs/SURFACE.md) are the launch caps. Governance can change caps, and has raised them since: read the current value with `capOf(asset)` on the core.

## The independent review

[JadeWard](https://jadeward.com) reviewed the STARFISH work five times between December 8 and December 17, 2026, each time on a named commit. The summary, written December 19, says, in its own words:

- **Contracts, block program, spend relation:** "No Critical or High finding at any of the reviews." At the Pre-Deploy Review "nothing was found that takes, creates or redirects funds on a running chain, and no input that stops an honest user from getting out." That review found two Low issues and 18 notes.
- **Leader:** "One High, fixed the same day and checked again by run. No leader finding takes user funds."
- **Ziren verifier leg:** one Critical was found in the upstream zkVM during the engagement and fixed upstream. "Tacit's guest does not reach it, and Tacit's fork had already closed it."
- **What is deployed is what was reviewed.** The contract, block program and spend relation sources are unchanged between the commit of the Pre-Deploy Review and the commit Tacit deployed from. That source compiles to the pinned creation code (12 of 12 equal), and the code on mainnet matches the pins (50 of 50 addresses hold code at block 26,665,105). The summary calls this "a comparison, not a sixth review".

What the reviewers say about their own work, which applies to every use of the PDFs:

- "It is a summary of time-boxed reviews, and it certifies nothing."
- Code that changed after the commit a review names was not reviewed by it.
- **Not covered**, from the summary's section 9: the web application ("It has not been tested"); the hiding property of the proofs ("Only soundness was reviewed"); leader code after `32b043f22`; wallet and node code after December 10 (the key derivation of SB-1 excepted); the deployment transactions and genesis storage beyond what the summary lists; the rebuild of the generated verifier at the final addresses; Ziren's recursion machine as a whole and the fork's code that is unchanged from upstream; the derivation of the shrink key root from source; the Groth16 ceremony's transcript; any code committed after the commit a review names, and any change of the caps or of governance after December 19.
- **Open at the last review:** SB-2 (Low): with no payee named, the forced-queue fee goes to whoever lands. The contract is deployed and cannot change; it is a rule for whoever posts a forced entry. And the second-leader settlement note: two leaders that hold the same spend both pay the settlement, to settle before a second leader runs on mainnet.
- The summary was written while this repository was private ("Both repositories are private at the date of this summary"). The full reports of the first three reviews are kept by the reviewer; section 3 of the summary says where.

The reviewers' own folder, [`review/jadeward/`](review/jadeward/), has a README with the findings and the commands that reproduce them.

## How this tree compares with the reviewed package

The Pre-Deploy Review read package `e9c8bf9` (source commit `d10380e8e`). Against that package, this tree differs as follows (`git diff e9c8bf927 HEAD`):

- `contracts/starfish/src/`: seven files added, none changed or removed. The added files (`StarfishBoxes.sol`, `StarfishPool.sol`, `StarfishPoolFactory.sol` and `zk/`) are not part of the beta deployment: none of them is in `programs/pins.json` or `script/create3.json`.
- `contracts/starfish/spend/`: no change. `contracts/starfish/block/`: one line in a test file (`src/tests.rs`).
- `programs/pins.json`, `script/create3.json`, `script/DeployTacitBlocksV2.s.sol`: the final addresses, pins and program key, and the changed deploy-script check that section 7 of the summary lists.
- Tests, the verification harnesses (`fv/`), `e2e/`, `bench/`, `node/`, `wallet/` and the host folders of the two guests were added or extended after the package. They were not part of the Pre-Deploy Review.

## Check it yourself

From `contracts/starfish/`:

```sh
programs/install-forge-deps.sh           # the pinned libraries (needs forge v1.5.1; the compiler is solc 0.8.39)
script/verify-pins.sh <mainnet RPC URL>  # compiles this source from nothing; compares it with the pins and with mainnet
```

`verify-pins.sh` is read only. It does not rebuild the two guest programs (`programs/pins.sh`) or regenerate the Ziren entry and kernels (`programs/ziren-entry.sh`); the [reproduction guide](https://github.com/z0r0z/tacit/blob/main/docs/REPRODUCE-BETA.md) walks through those, and [`docs/REPRODUCE.md`](docs/REPRODUCE.md) covers the build and the tests.

**Last run.** December 19, 2026, 21:43 UTC, on a fresh clone of this repository at `138782a`, with forge 1.5.1 and solc 0.8.39, reading Ethereum mainnet. It exited 0 and ended with "source and deployed contracts match the pins". All 12 pinned creation-code hashes equal `programs/pins.json`. The Hasher's runtime code, the Ziren program key and the Ziren entry fixture equal their pins. All 50 addresses in `script/create3.json` hold code, the code hash at the Ziren entry's address and the hash over the 36 Ziren kernels equal their pins, and the deploy script's own `check()` passed. The output is in [`docs/verify-pins-2026-12-19.log`](docs/verify-pins-2026-12-19.log); a run of yours should print the same hashes.

The machine-checked work (Lean, Halmos, fuzzing, mutation) and what it does not cover are in [`contracts/starfish/fv/OVERVIEW.md`](contracts/starfish/fv/OVERVIEW.md) and [`contracts/starfish/fv/RESULTS.md`](contracts/starfish/fv/RESULTS.md).

## What a reviewer is asked to verify

1. **Security.** No one can take, create or redirect funds, beyond what [TRUST-AND-LIMITS.md](docs/TRUST-AND-LIMITS.md) already grants or accepts.
2. **Soundness.** The statement the block program proves, together with what `land` checks on chain, implies the invariants in [INVARIANTS.md](docs/INVARIANTS.md). This includes the spend AIR.
3. **Completeness.** An honest user can deposit, spend, exit and, at worst, get out through the forced queue or the exodus. No input anyone can post stops that, beyond the accepted limits.
4. **The immutable surface.** Everything in [SURFACE.md](docs/SURFACE.md) that cannot be changed after deployment is what it should be: code, constructor values, pins, addresses.

## Reading order

The documents in `docs/` were written for the reviewers before the deployment. Where they say "will", "pending" or "deploy day", read it as before December 16, 2026.

1. [docs/SURFACE.md](docs/SURFACE.md): what is deployed.
2. [docs/INVARIANTS.md](docs/INVARIANTS.md): what must hold, where it is enforced, which tests cover it.
3. [docs/TRUST-AND-LIMITS.md](docs/TRUST-AND-LIMITS.md): what is assumed, what is knowingly accepted.
4. The code, in priority order: `src/TacitBlocksV2.sol`, `block/src/lib.rs`, `spend/src/lib.rs`, the verifier legs, `src/TacitV2Hasher.sol`, `src/TacitSeatsV2.sol`, periphery, `script/DeployTacitBlocksV2.s.sol` (all under `contracts/starfish/`).
5. [docs/REPRODUCE.md](docs/REPRODUCE.md): build and test.
6. [docs/CHECKLIST.md](docs/CHECKLIST.md): what the reviewers were asked to check, before deployment.
7. [docs/REHEARSAL.md](docs/REHEARSAL.md): what was run on a mainnet fork before deployment, and what was not.
8. [docs/SLITHER.md](docs/SLITHER.md): static analysis triage.
9. [ziren-review/README.md](ziren-review/README.md): the Ziren verifier leg, from the proving system to the generated on-chain verifier.

## How it works, in one page

- **Notes and spends.** A note holds shares of its asset's pool. A spend has two inputs and two outputs of one asset and is proven client-side (`spend/`). The proof binds a body hash that fixes outputs, deposit, exit and fee.
- **Blocks.** The block program (`block/`) verifies each spend proof, inserts nullifiers into a sorted SHA-256 Merkle tree, appends notes, updates the pools and outputs 18 public words. Both guests (`sp1-block/program/`, `ziren-block/guest/`) run this same code.
- **Landing.** `land` checks the words against contract state, requires every enabled verifier to accept the same words, checks the published lists against the words, matches deposits, pays exits (or credits them for `withdraw`) and checks solvency per asset.
- **Turns.** A leader named by `TURNS` lands alone for 1200 s after the last landing. After that, or when a queued entry is backlogged, anyone may land.
- **Forced queue.** Anyone can post a spend on chain. Blocks must reach overdue entries in order, at least four per block. If the chain stalls on an entry, a block may pass it over unread after 7, 14, then 28 days, which opens a 24 h day with no queue obligation.
- **Exodus.** If the queue stays unserved (at the earliest 30 days past the force delay), anyone may freeze the chain for good. Owners bind their notes to an address by commit-reveal and notes are paid from Merkle openings against the frozen state.
- **Governance.** A multisig can switch the TAC token once, schedule a verifier drop, set deposit caps and retire the chain once. It cannot add a verifier or change code.
