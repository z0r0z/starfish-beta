# Trust assumptions and accepted limits

Line numbers are in `contracts/starfish/src/TacitBlocksV2.sol` unless a path is given. At source commit `023bcac8c`.

## Trust assumptions

- **Proofs.** A false block needs every enabled verifier to accept it. With both legs enabled that means breaking both (proof system, pinned program, on-chain verifier). After a drop it means breaking the one that remains. See limit 1.
- **The SP1 leg is Groth16 over BN254, on the sealed Praxis ceremony key, by choice.** It inherits BN254's security and requires that at least one contribution to that ceremony was honest. A BLS12-381 leg is planned for a later version; it is not part of this beta.
- **Programs.** The deployed program keys and verifier code correspond to the reviewed source. The pins and deploy checks exist to make that checkable.
- **Governance** (a multisig) can: switch the TAC token once, with no delay (`:744`); schedule dropping a verifier with 7 days' notice (`:625`, `:650`), verifier 0 only from a retired, stuck chain (`:656`); set deposit caps (`:700`); retire the chain once, which stops deposits only (`:726`). Nothing else.
- **Tokens** behave as TAC, DAI and wstETH do today. Payouts in a token depend on that token continuing to transfer.
- **Liveness before a freeze** assumes someone proves and lands. **Exit after a freeze** assumes Ethereum, `TacitV2Hasher`, and that owners hold their keys and note openings.
- **Privacy is not against everyone.** Whoever proves a block sees which nullifiers, outputs and values belong to one spend. Forced spends are public and linked to their poster. Exodus exits reveal the owner's nullifier key.
- **Wallet note keys are per deployment**, derived from the wallet seed, the chain id and the core address. What an exodus `bind` reveals on one deployment gives nothing for binding on another. (Wallet code, not part of this package.)
- **The epoch seed can be timed within four blocks.** `TacitSeatsV2` takes it from `prevrandao` in the first of the epoch's blocks 1 to 4 in which anyone calls `turn()` (`src/TacitSeatsV2.sol:245-255`), so if nobody calls in block 1 a seat holder could choose among those blocks. The house leader sends that call for block 1. The effect is bounded to turn priority within `WINDOW` (`:1061-1066`).

## Accepted limits

Known, and accepted for this beta. Disagreement is welcome.

### 1. Governance may drop the SP1 verifier at its discretion, leaving Ziren alone

`scheduleDrop` accepts any index while two verifiers are enabled (`:625-632`), and `drop` requires the chain to be stuck only for index 0 (`:656`). For verifier 1 the conditions are the 7-day `DROP_DELAY` (`:166`, `:652`), the 30-day grace window (`:170`, `:653`) and that one verifier stays (`:655`). Afterwards `land` checks the Ziren leg alone (`:1075-1078`).

Operating rule for this core: the SP1 leg is not to be dropped unless SP1 itself is broken. A drop is permanent, no verifier can be added, and the Ziren version pinned here cannot receive later hardening, so a drop would leave this exact Ziren version as the only check for the rest of the core's life. The contract does not enforce this rule.

### 2. A queue flood posted after a pass-over can freeze the chain at 30 days, without the flood lag

Normally an entry posted behind a flood adds a lag of up to 335 days to its freeze deadline (`:189`, `:977-986`, `:1397`). The third clause of `_exodusDue` (`:1399`) drops the lag while a pass-over run is on, once every entry queued before the run has been reached (`queueDone >= runFrom`), for an entry that fell overdue within `EXODUS_AFTER` of the last pass-over. `runFrom` is the queue length at the run's first pass-over (`:1159-1163`). So a flood posted after a pass-over gets no lag protection: once the older entries are read, its unreached entries are freezable at `FORCE_DELAY + 30 days`. Entries queued before the run keep their lag, whichever entry is named to `freeze`.

### 3. An input that crashes a guest, if one exists, can lead to a permanent freeze with 3 to 4 forced entries

This holds despite the 24 h open day, and takes fewer entries if a lander does not sweep all overdue ones. An entry no guest run can read blocks the queue until a pass-over, whose wait doubles within a run: 7, 14, 28 days (`:681-690`, `:1253-1260`, `:178`). The next would be 56, past the 30-day freeze (`:676-680`, `:184`). The open day after a pass-over (`:1032-1034`, `:1269`) lets exits and moves through but does not end the run. How many entries a pass-over takes is the lander's choice; one left behind has a freeze clock running from its posting and a pass-over clock running from the last landing. See `contracts/starfish/test/TacitBlocksV2OpenDay.t.sol:271-301`.

### 4. An asset's cap can be occupied by depositing to it

The cap is on what the pool holds for notes, first come first served, with no per-depositor limit. `deposit` refuses once `held + amount` exceeds it (`:795-796`) and `land` enforces the same on take-in (`:1123-1124`). Pending deposits do not count (`:329`), but a depositor whose deposits are taken in fills the cap for as long as it leaves the value in. Exits are unaffected.

### 5. `switchTac` can be blocked for a long time by a protected queue

It reverts while any TAC deposit is pending (`:747`). A pending deposit named by a queued entry cannot be reclaimed until the queue reaches or passes that entry or the chain freezes (`:824-828`, `:952-961`). The entry can hold its place for a long time, since a queue that is being served, or an entry posted behind a flood, is protected from freezing by its lag of up to 335 days (`:1391-1399`, `:189`).
