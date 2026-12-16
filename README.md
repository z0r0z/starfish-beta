# Tacit V2 "STARFISH" 2.0 beta: pre-deploy security review

Private. Unreleased code.

> Source commit `bef6a2274`.

## What this is

A chain of private notes on Ethereum holding ETH, TAC, DAI and wstETH. Users prove their own spends, a leader proves a block of them, and one contract (`TacitBlocksV2`) lands the block only if two independent verifiers accept it. If nobody serves the chain, anyone can freeze it and every note leaves with no proof system at all.

The contracts have no proxy and no upgrade path. What is deployed is what runs, which is why we want it checked before it is deployed.

## What we ask you to verify

1. **Security.** No one can take, create or redirect funds, beyond what [TRUST-AND-LIMITS.md](docs/TRUST-AND-LIMITS.md) already grants or accepts.
2. **Soundness.** The statement the block program proves, together with what `land` checks on chain, implies the invariants in [INVARIANTS.md](docs/INVARIANTS.md). This includes the spend AIR.
3. **Completeness.** An honest user can deposit, spend, exit and, at worst, get out through the forced queue or the exodus. No input anyone can post stops that, beyond the accepted limits.
4. **The immutable surface.** Everything in [SURFACE.md](docs/SURFACE.md) that cannot be changed after deployment is what it should be: code, constructor values, pins, addresses.

## What a greenlight means

A greenlight says: for the items marked **final** in [SURFACE.md](docs/SURFACE.md), at the commit and hashes named there, you found nothing that should stop deployment beyond the listed limits (or you list what you accept and on what conditions). It does not cover items marked **pending**; those arrive as a delta for a second, narrower look, and the deploy-day conditions are in [CHECKLIST.md](docs/CHECKLIST.md). It does not cover anything outside this package. Ziren's proving-system fork, key catalog, exporter and generated verifier are in [ziren-review/](ziren-review/README.md).

## Reading order

1. [docs/SURFACE.md](docs/SURFACE.md): what gets deployed.
2. [docs/INVARIANTS.md](docs/INVARIANTS.md): what must hold, where it is enforced, which tests cover it.
3. [docs/TRUST-AND-LIMITS.md](docs/TRUST-AND-LIMITS.md): what is assumed, what is knowingly accepted.
4. The code, in priority order: `src/TacitBlocksV2.sol`, `block/src/lib.rs`, `spend/src/lib.rs`, the verifier legs, `src/TacitV2Hasher.sol`, `src/TacitSeatsV2.sol`, periphery, `script/DeployTacitBlocksV2.s.sol` (all under `contracts/starfish/`).
5. [docs/REPRODUCE.md](docs/REPRODUCE.md): build and test.
6. [docs/CHECKLIST.md](docs/CHECKLIST.md): what to review, deploy day.
7. [docs/REHEARSAL.md](docs/REHEARSAL.md): what was run on a mainnet fork, and what was not.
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
