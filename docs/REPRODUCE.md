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

The code pins in `programs/pins.json` have not been regenerated for this source yet. To see the suite with them filled in (this edits `pins.json`; use a copy of the package if you want to keep it as received):

```sh
contracts/starfish/programs/fill-code-pins.sh
(cd contracts/starfish && forge test)
```

Optional, with your own mainnet RPC: `(cd contracts/starfish && forge test --match-path 'test/*Fork*' --fork-url <url>)`.

## Expected

Measured by running the commands above, as written, on a fresh home directory on x86_64 Linux.

| Run | Result |
|---|---|
| `forge test`, as shipped | 428 tests: 422 passed, 1 failed (expected, below), 5 skipped |
| `forge test`, after `fill-code-pins.sh` | 428 tests: 423 passed, 0 failed, 5 skipped |
| `FOUNDRY_TEST=fv/adversarial forge test` | 16 passed, 0 failed |
| `block`: `cargo test` | 35 passed, 0 failed |
| `spend`: `cargo test --release` | 15 passed, 0 failed, 3 ignored |

On a 64-thread machine `forge build` took about 3.5 minutes and everything else about 3 minutes together.

The one expected failure until pins are regenerated is `test_theCodePinsAreTheCompiledCode`.

The skips are the fork suites without `--fork-url` and tests that need the Ziren entry's runtime code, which does not exist yet. The deploy fork suite also skips on a fork until then.

The guests are included for reading. Rebuilding their pinned binaries needs zkVM toolchains and is not one of these commands.
