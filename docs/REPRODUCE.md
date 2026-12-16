# Reproduce

From the root of this package. Needs git, curl, python3, a C toolchain, [Foundry](https://getfoundry.sh) (`foundryup`) and [rustup](https://rustup.rs). Network is used for the pinned compiler, libraries and crates.

```sh
foundryup --install v1.5.1
rustup toolchain install 1.100.1 --profile minimal
contracts/starfish/programs/install-forge-deps.sh          # forge-std v1.16.1, solady v0.1.26, pinned commits, into contracts/lib

(cd contracts/starfish && forge build)
(cd contracts/starfish && forge test)
(cd contracts/starfish && FOUNDRY_TEST=fv/adversarial forge test)
(cd contracts/starfish/block && cargo +1.100.1 test --locked)
(cd contracts/starfish/spend && cargo +1.100.1 test --locked --release)
contracts/starfish/script/verify-pins.sh                   # compiled code against programs/pins.json; add a mainnet RPC URL to check deployed code
```

Optional, with your own mainnet RPC: `(cd contracts/starfish && forge test --match-path 'test/*Fork*' --fork-url <url>)`.

## Expected

At `bef6a2274`, with Foundry v1.5.1:

| Command | This package | Full source tree |
|---|---|---|
| `forge test` | 426 passed, 0 failed, 3 skipped | 479 passed, 0 failed, 5 skipped |
| `FOUNDRY_TEST=fv/adversarial forge test` | 16 passed | 16 passed |
| `forge test` on the fork suites, with a mainnet `--fork-url` | 9 passed, 0 failed | 21 passed, 0 failed |

The package leaves out some of the full tree's tests. Fork suites skip without `--fork-url`. There are no failures, including the code-pin test.

`verify-pins.sh`: exit 0 without an RPC. With a mainnet RPC it exits 2 until the contracts are deployed (the source checks pass, the places hold no code) and 0 after.

`block`: 35 passed. `spend` (release): 15 passed, 3 ignored.

The guests are included for reading. Rebuilding their pinned binaries needs zkVM toolchains and is not one of these commands.

## Notes

- `contracts/starfish/script/DeployTacitBlocksV2.s.sol` in this package omits the production script's mainnet checks against addresses of earlier deployments. `src/` is unchanged.
- `ziren_zk.shrink_key_id` in `programs/pins.json` belongs to a direct route this deployment does not use, and was not regenerated for commit `9dad0989`.
