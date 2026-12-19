# Invariants

What must hold, where it is enforced, and which tests exercise it. Paths are under `contracts/starfish/`; `core` is `src/TacitBlocksV2.sol`. Line numbers are at source commit `023bcac8c`. Tests are a starting point for review and are not offered as proof.

Test files: `T` = `test/TacitBlocksV2.t.sol`, `E` = `test/TacitBlocksV2Exodus.t.sol`, `F` = `test/TacitBlocksV2Fuzz.t.sol`, `K` = `test/TacitBlocksV2K.t.sol`, `O` = `test/TacitBlocksV2OpenDay.t.sol`, `A` = `fv/adversarial/TacitBlocksV2Adversarial.t.sol`, `B` = `block/src/tests.rs`, `S` = `spend/src/tests.rs`.

## Value

| # | Invariant | Enforced at | Covering tests |
|---|---|---|---|
| V1 | **No minting in a spend.** Inputs + deposit = outputs + exit + fee, over the integers, in one asset | `spend/src/lib.rs:312` (balance constraints at `:426`) | S `honest_spends_hold`, `dishonest_spends_are_refused` |
| V2 | **No minting in a block.** Each pool moves by exactly what the block's spends pay in and out; shares and pool never underflow | `block/src/lib.rs:1268` (`apply`, pool and share updates at `:1336-1337`) | B `scenario_moves_every_pool_and_publishes_its_lists`, `random_blocks_keep_every_pool_whole`, `every_asset_moves_alone_within_a_block_and_across_blocks` |
| V3 | **Solvency per asset on landing.** A block cannot pay out more than the contract holds for that asset's notes, and its stated pools must equal the contract's own count | core `:1118`, `:1138`, `:1148`, `:1300` | T `test_exitBeyondAnAssetsEscrowRefused`, `test_everyAssetsPoolMustBeWhatTheChainHolds`, `test_movesThatAreNotTheWordsOrPayTooMuchAreRefused`; F `testFuzz_everyPoolMustBeWhatTheChainHolds`; A `invariant_C1_solvency`; `test/TacitBlocksV2Invariant.t.sol` `invariant_theBooksHold` |
| V4 | **A deposit is backed by what arrived.** ETH by exact `msg.value`, tokens by exact balance change | core `:797-806` | T `test_aDepositBringsExactlyItsAmount`, `test_aFeeOnTransferTokenIsRefused`; F `testFuzz_depositTakesExactlyWhatTheRulesAllow` |
| V5 | **Credits are paid once** | core `:1310-1317` | F `testFuzz_withdrawPaysWhatExitsCreditedOnce`; A `test_refund_forced_pays_once` |
| V6 | **A switched TAC is fully backed** by what the chain owes in TAC, at an address fixed at deployment | core `:744-758` | T `test_tacSwitchMovesTheChainToAFullyBackedNewTac`, `test_theSwitchedSupplyIsWhatTheChainOwes`; K `test_switchTacRefusesATokenThatIsNotTheOneFixedAtDeployment`; `test/TacitBlocksV2ReviewFixes.t.sol` |
| V7 | **Exodus exits never exceed the frozen pool**, and do not touch pending deposits or credits | core `:1368-1380`, `:1485-1491` | E `test_everyUnspentNoteExitsAndPaysItsShare`, `test_aShortfallScalesEveryExitAlike`, `test_theFreezeSetsAsideNoPendingDepositOrCredit`; A `test_exodus_exits_never_exceed_the_pool` |

## Double use

| # | Invariant | Enforced at | Covering tests |
|---|---|---|---|
| D1 | **No double-spend.** Every nullifier enters a sorted Merkle tree once, within and across blocks | `block/src/lib.rs:336-339`, `:1046-1049` | B `no_note_spends_twice`, `an_absent_nullifier_is_shown_absent_and_a_spent_one_never_is` |
| D2 | **A deposit is taken in once** | `block/src/lib.rs:415-428`; core `:1106-1125` | B `a_queued_spend_naming_its_own_deposits_key_is_passed_over`; F `test_aLandingTakesInTheDepositItNames` |
| D3 | **A block applies to exactly one state, once** | core `:1240`, `:1155` | T `test_notOnTopRefused`; K `test_checkPassesAFreshBlockAndRefusesAnOvertakenOne` |
| D4 | **No exodus exit of a spent note, and no second exit of a note** | core `:1473-1481` | E `test_aSpentNoteNeverExits`, `test_aNoteExitsOnce` |

## Authority

| # | Invariant | Enforced at | Covering tests |
|---|---|---|---|
| A1 | **Only the owner spends a note.** A spend proves knowledge of the spend key behind the note's owner key | `spend/src/lib.rs:312-430` | S `dishonest_spends_are_refused`, `a_revealed_bind_key_spends_nothing` |
| A2 | **A prover or leader cannot redirect a spend.** Exit address, outputs, memos and edge amounts are under the body hash, which the spend proof binds | `block/src/lib.rs:1105`; `spend/src/lib.rs:268-270` | S `a_proof_verifies_and_binds_its_statement`; B `refused_spends`, `a_move_is_held_to_an_exits_rules` |
| A3 | **A leader cannot alter what is published.** Every list is checked against the proven words | core `:1080-1082`, `:1096-1098`, `:1129-1130`, `:1289-1292`, `:1499-1527` | T `test_movesThatAreNotTheWordsOrPayTooMuchAreRefused`; `test/TacitBlocksV2Fixture.t.sol` `test_aChangedMemoOrLeafIsRefused` |
| A4 | **Only the owner exits in an exodus.** Exits pay the earliest revealed commitment's address, after a settle period | core `:1416-1443`, `:1455` | E `test_bindingNeedsTheFreezeAndAnOldEnoughCommitment`, `test_aCopierNeverOvertakesTheOwner`, `test_anEarlierCommitmentTakesTheBindingBack`, `test_anotherOwnersNoteIsRefused` |
| A5 | **A deposit box moves only on its owner's signature** | `src/TacitV2Boxes.sol:179-260` | `test/TacitV2Boxes.t.sol`; F `testFuzz_onlyTheOwnersSignatureMovesABox` |
| A6 | **The zap pulls only from its caller** | `src/TacitV2Zap.sol:121-193` | `test/TacitV2Zap.t.sol`; `fv/adversarial/PeripheryAdversarial.t.sol` |
| A7 | **A router escrow can only do what its intent says** | `src/TacitV2Calls.sol:152-200`, `:285-318` | `test/TacitV2Calls.t.sol`, `test/TacitV2CallsCore.t.sol` |
| A8 | **Every enabled verifier must accept a block** | core `:1068-1078` | T `test_everyVerifierMustAccept`; `test/SP1BlockVerifier.t.sol`; `test/ZirenBlockVerifier.t.sol` |
| A9 | **Verifiers cannot be added or replaced; drops are delayed and verifier 0 is harder to drop** | core `:522-564`, `:625-673` | T `test_droppingTheSecondVerifierTakesNoticeThenLeavesTheFirst`, `test_theFirstVerifierDropsOnlyWhenTheChainIsStuck`, `test_aScheduledDropLapsesAfterItsGrace`; F `testFuzz_dropTimingAndTheStuckRule` |
| A10 | **Governance has no other power over funds** | `onlyGovernance` sites: core `:625`, `:635`, `:700`, `:726`, `:744` | F `testFuzz_governanceIsGovernanceOnlyAndOnce`; E `test_governanceAfterTheFreezeReachesNoExit` |

## Getting out

| # | Invariant | Enforced at | Covering tests |
|---|---|---|---|
| G1 | **Overdue queued spends must be reached**, in order, whatever time a block names | core `:1267-1272` | T `test_anOverdueEntryIsReachedWhateverTimeABlockNames`, `test_aBlockMustReadAtMostFourOverdueEntries`; F `testFuzz_theQueueWordsAndTheOverdueRule` |
| G2 | **A leader cannot hold the chain by not landing** | core `:1061-1067`, `:1037-1039` | T `test_leaderOnlyWithinTheWindow`, `test_aBacklogLandingReachesPastTheBacklog` |
| G3 | **An unreadable entry does not stop the chain for good** | core `:1253-1260`, `:681-690` | T `test_aBlockPassesAnEntryOverOnlyOnceTheChainIsStuck`; `O`. See limit 3 |
| G4 | **An unserved queue leads to an exodus**, and landing other entries does not reset the clock | core `:1359-1399` | E `test_freezeWaitsForBothClocksToTheSecond`, `test_aLandingDoesNotResetTheClock`, `test_aCensorPassingAnEntryOverRunsIntoTheExodus`; `test/TacitBlocksV2Flood.t.sol` (incl. `test_anEntryPostedAfterThePassOverDoesNotOpenTheFreezeOfAFloodQueuedBeforeIt`, `test_anEntryBehindAnUnreadPreRunTailFreezesAtItsOwnLag`). See limit 2 |
| G5 | **A served or idle chain cannot be frozen by others** | core `:1391-1399` | E `test_anIdleChainNeverFreezes`; `test/TacitBlocksV2Flood.t.sol` `test_aQueueReadAtTheServiceRateIsNeverFreezable` |
| G6 | **After a freeze every unspent note can exit**, with no proof system and no governance | core `:1416-1494` | `test/TacitBlocksV2ExodusE2E.t.sol`; `test/TacitBlocksV2ExodusInvariant.t.sol`; `test/TacitV2Hasher.t.sol` |
| G7 | **A deposit not taken in comes back** | core `:816-830` | T `test_reclaimPaysTheRefundAddress`, `test_aLoweredCapKeepsNoOneIn`; F `testFuzz_reclaimTiming`; E `test_afterTheFreezeReclaimsAndWithdrawsPayInFull` |
| G8 | **A receiver or token that refuses payment does not block a landing** | core `:1215-1229` | T `test_aReceiverThatRefusesIsCreditedAndTheBlockLands`; `test/TacitBlocksV2Flows.t.sol` `test_aWalletThatBurnsItsGasCostsTheLanderOnlyThePush` |
| G9 | **Caps and retirement never stop exits** | core `:700-708`, `:726-732`, `:786` | T `test_aLoweredCapKeepsNoOneIn`, `test_retireStopsDepositsOnly` |

## Robustness

| # | Invariant | Enforced at | Covering tests |
|---|---|---|---|
| R1 | A malformed spend proof is refused without panicking the guest | `spend/src/shape.rs`, `spend/src/lib.rs:801-820` | S `malformed_proofs_are_refused_without_panicking`, `every_other_shape_is_refused`, `a_proof_has_one_encoding` |
| R2 | A posted entry the block cannot take is passed over and does not make the block unprovable | `block/src/lib.rs:1180-1232` | B `queued_spends`, `an_entry_that_would_overflow_its_pool_is_passed_over`; `block/src/tests/liveness.rs`, `block/src/tests/escape.rs` |
| R3 | State-changing entry points that move value cannot be re-entered | core `:484-499` | K `test_aTokenThatCallsBackWhileItPaysCannotReenter`; T `test_freezeAndRefundForcedAreLockedWhileTheChainCalls` |
| R4 | Contract and block program agree on the encoding of state, words and lists | core `:585-604`, `:1233-1273`; `block/src/lib.rs` | B `genesis_is_the_contracts`; `test/TacitBlocksV2Fixture.t.sol` `test_landsWhatTheBlockProgramMakes`; `test/TacitBlocksV2Replay.t.sol` |
