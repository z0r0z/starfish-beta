# After deployment: source, pins and mainnet

Made on December 19, 2026, against this repository's `main` at `c5e7ea4` (source commit `023bcac8c`). Read only: nothing was signed or sent.

| File | What it is |
|---|---|
| `codepins.log` | `codePins()` of the deploy script on a compile from nothing (solc 0.8.39, forge 1.10.0). The 12 hashes equal `code` in `programs/pins.json`, in the script's order |
| `deployed_vs_pins.py` | Reads the code at every place of `script/create3.json` and compares the entry's code hash, the kernels' list hash and the hasher's code hash with the pins. Needs `pycryptodome`. `python deployed_vs_pins.py <contracts/starfish> <RPC URL>` |
| `deployed_vs_pins.log` | Its output at block 26,665,105: 50 of 50 places hold code, the three hashes equal the pins |
| `check.log` | The deploy script's `check()` against mainnet with the canonical inputs, as `script/verify-pins.sh` runs it. Passes |
| `fuzz_n4.log` | `testFuzz_exitsArePaidAsTheBlockLands` at 20,000 runs on `c5e7ea4`. Passes (note N-4 of the report) |

`git diff e9c8bf9 c5e7ea4 -- contracts/starfish/src contracts/starfish/block contracts/starfish/spend` is empty: the reviewed contracts, block program and spend relation are the deployed ones.

Not done here: genesis storage and the creation transactions, a rebuild of the generated verifier at the final addresses, a rebuild of the two guest programs.
