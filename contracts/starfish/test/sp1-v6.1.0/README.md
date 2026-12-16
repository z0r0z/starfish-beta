SP1's on-chain Groth16 verifier for circuit version v6.1.0 (what `sp1-sdk` 6.10 proves to), copied from
succinctlabs/sp1-contracts tag `v6.1.0` (`2ac5ecbbe473421a963d67e55f182e9a36576f7c`; MIT). Test-only: `test/SP1VerifierPraxis.t.sol`
checks that the Praxis sample proof does not verify under it (a different key).
One change: `Groth16Verifier.sol`'s `pragma solidity 0.8.20` is `^0.8.20` here, so it compiles with the project's solc.
