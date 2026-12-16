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
```

Optional, with your own mainnet RPC: `(cd contracts/starfish && forge test --match-path 'test/*Fork*' --fork-url <url>)`.

## Expected

`forge test`: no failures, including the code-pin test. Fork suites skip without `--fork-url`. On the full source tree at `aa8b49cd5` this is 479 passed, 0 failed, 4 skipped; this package leaves out a few tests, so its total is slightly lower.

`block`: 35 passed. `spend` (release): 15 passed, 3 ignored.

The guests are included for reading. Rebuilding their pinned binaries needs zkVM toolchains and is not one of these commands.
