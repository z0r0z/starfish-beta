# Ziren verifier leg

Public. This is the Ziren verifier leg of the beta deployed on mainnet on December 16, 2026. JadeWard's review of this leg, and what it did not cover, is in `../review/jadeward/` (summary, sections 8 and 9).

## What to verify

For the one guest pinned below: an accepting run of the on-chain verifier for output digest `sha256(public values)` implies that guest executed and committed those public values.

| # | Claim | Start at |
|---|---|---|
| 1 | Core AIR and lookups constrain the guest's execution | `ziren/crates/core/machine/src/mips/mod.rs` |
| 2 | Core shard verifier | `ziren/crates/pcs/src/shard_level/verifier.rs:196`, in-circuit `ziren/crates/recursion/circuit/src/machine/core_jagged.rs:112` |
| 3 | Compress; child keys admitted only from `vk_map.bin` under `vk_root` | `ziren/crates/recursion/circuit/src/machine/compress_jagged.rs:107`, `.../machine/vkey_proof.rs:73`, `ziren/crates/prover/src/verify.rs:328` |
| 4 | zk Poseidon2 wrap | `ziren/crates/pcs/src/shard_level/zk_verifier.rs:33`, `ziren/crates/pcs/src/whir/zk.rs:1164` |
| 5 | Steps 4-5: the wrap verified in circuit, statement carried into the Keccak shrink | `ziren/crates/prover/src/shrink/zk_rec.rs:118`, `:167`, `ziren/crates/recursion/circuit/src/zk_shard.rs:664`, `.../machine/zk_rec.rs:34`, `:72` |
| 6 | Native shrink verifier (the reference for 7) | `ziren/crates/prover/src/shrink/compact.rs:89` |
| 7 | The generated EVM verifier accepts only what 6 accepts, for the pinned key | `exporter/generator/contracts/ziren-shrink-verifier/compile-machine.py:846` (`gkr` :251, `zerocheck` :400, `jagged` :681, `whir_refs` :746), `native/compile.py`; output in `verifier/build/` |
| 8 | Program key and recursion root are bound on chain | `compile-machine.py:450` |

## Files

| Path | Contents |
|---|---|
| `fork/ziren-9dad0989.tar.gz` | Proving system at `9dad0989406fb25943e8ffd2945a7abc8e5b321f`, unpacks to `ziren/`. Every file is byte-identical to the commit. Omitted: `audits/`, `docs/`, `.github/`, `crates/fv/lean4/`, one design note, three test files. Two of those are `#[cfg(test)]` modules, so `cargo test --lib` in `zkm-pcs` and `zkm-core-machine` needs their `mod` lines removed (`crates/pcs/src/lib.rs:17`, `crates/core/machine/src/utils/forgery_harness.rs:1937`). |
| `fork/prod-759024ee.patch` | Production prover, `759024ee487889529df187ae0a9c2ef835ac8608`, as a patch on the above. Prover-side speedup, same keys. |
| `exporter/exporter.tar.gz` | `generator/` (commit `796331a`, subset), `patch-generator.py` (apply first), `ziren-entry.sh` (the full pipeline as run; it also calls deploy scripts that are not part of this folder), `derive/` (shrink key derivation, `vk_root.py`). |
| `verifier/verifier.tar.gz` | `build/`: generated Yul, Solidity, creation bytecode, `native.json` (kernel bytecode and hashes). Build at pre-final addresses; the final runtime and creation code are in `contracts/starfish/test/fixtures/ziren-streaming-entry.hex` and `contracts/starfish/test/creation-fixture/`. `fixture/`: a real proof, its machine description, the guest ELF, `reject-cases.json`. |

## Pinned values

| Value | | Checked by |
|---|---|---|
| Guest ELF sha256 | `cd3dcae9f47f90de19c5b32f79dcc369c0d8cbd98e51ed0120d743235f30204c` | `shasum -a 256 verifier/fixture/guest.elf` |
| Program key | `0x00f874bec98d06bcadc18db0b98f7f82fc618cab7302705a6b830fe8fc903b28` | `fixture/program.json` `metadata.public_binding.application` (31-bit words, big-endian) |
| `vk_root` (42,017 keys) | `0x0086542dd97950bad8088e3a64111074a855a2c7b2697f771204df7a46168052` | command A |
| `vk_map.bin` sha256 | `08e0b9be3811ee396816fbfb2687eb568a1ddc59c0f92df5b68c1203fb29609d` | `shasum -a 256 ziren/crates/prover/vk_map.bin` |
| Shrink key root | `0x9e7bb88ab5c1a9ee00f1824407334d98ab7bced67c32a86aff2e39e6653d8322` | `fixture/machine/machine.json` `vk.root`; literal in `build/Kernel_00052_01024.yul`; command D |
| `Cargo.lock` sha256 | `50262a0c07a87fb4ea1ad05b747bd9c9cf226226faa3567d023032b85ff37f39` | `shasum -a 256 ziren/Cargo.lock` |
| Toolchains | Rust `nightly-2026-09-17`, solc `0.8.30+commit.73712a01` | |
| Creation code keccak: entry | `0x308811fc1091bdd1931f070f354b9a70735bfae0c991c60f15d7a07b270c6158` | `cast keccak` of `build/entry-creation.bin` |
| Creation code keccak: WHIR tail | `0xcdb2f8916389d4de8da00d3cedb4022cdeef3e1871fab3c856599ab60f959155` | `build/whir-creation.bin` |
| Creation code keccak: closing | `0xfcadcbea7a2bcbdb4d604afb32115d805e18fc9859ad72b870a1faa4b93ec60d` | `build/closing-creation.bin` |
| Kernels (36) code hashes | in `build/native.json` `kernels[].code_hash` | |

## Commands

Run from this folder, after:

```sh
tar xzf fork/ziren-9dad0989.tar.gz
tar xzf exporter/exporter.tar.gz
tar xzf verifier/verifier.tar.gz
python3 -I exporter/patch-generator.py exporter/generator ../../ziren
```

```sh
# A. recursion root from the key map (python3, stdlib, about a minute)
python3 -I exporter/derive/vk_root.py current ziren/crates/prover/vk_map.bin ziren/crates/verifier/bn254-vk/vk_root.bin

# B. machine description -> verifier program, byte for byte (python3, seconds)
python3 -B exporter/generator/contracts/ziren-shrink-verifier/compile-machine.py verifier/fixture/machine out/compiled
cmp out/compiled/program.bin verifier/fixture/program.bin

# C. native verification of the proof, re-export, and rebuild of the bytecode (Linux x86-64, Rust, solc 0.8.30, pycryptodome 3.23.0)
export ZKM_SKIP_PROGRAM_BUILD=true
(cd exporter/generator && cargo build --release -p ziren-shrink-export --features machine --example export_fixture)
EXP=$PWD/exporter/generator/target/release/examples/export_fixture
$EXP replay verifier/fixture out/fx --derived
python3 -B exporter/generator/contracts/ziren-shrink-verifier/compile-machine.py out/fx/machine out/fx/compiled
cp out/fx/statement.json out/fx/compiled/
python3 -B exporter/generator/scripts/build-native.py --fixtures "$PWD/out/fx" --out "$PWD/out/build" --solc "$(command -v solc)" --two-step --extra "--dfs-merkle --merge-first-step" --fresh
for f in entry-creation.bin whir-creation.bin closing-creation.bin native.json; do cmp out/build/$f verifier/build/$f; done

# D. shrink key root from source, with no proof or key file as input
#    (Ubuntu 22.04 x86-64 as root, >=32 cores, >=120 GB RAM, about 75 min; installs packages)
#    input.bin: any block input the guest accepts (not included)
mkdir job && tar czf job/src.tar.gz -C ziren .
cp exporter/derive/derive_shrink_key.rs verifier/fixture/guest.elf job/ && cp input.bin job/
printf 50262a0c07a87fb4ea1ad05b747bd9c9cf226226faa3567d023032b85ff37f39 > job/lock_sha256
bash exporter/derive/derive.sh job    # compare DERIVED_ROOT with the shrink key root above
```

To match deployed code: run C at the final addresses' build, compare creation code, then compare each deployed kernel's `EXTCODEHASH` with `native.json` `kernels[].code_hash` and the root literal with D.

## Cases that must be rejected

`verifier/fixture/reject-cases.json`, against `verifier/fixture/`:

| Key | Mutation |
|---|---|
| `public_values_byte_flips` | xor 1 into byte i of the 576-byte public values, submit the honest proof with the new digest |
| `zero_output_digest` | honest proof, output digest `bytes32(0)` |
| `raw_packet_u32le_plus_one_mod_0x7f000001` | at each listed byte offset of `raw.bin`, replace the little-endian u32 `x` by `(x + 1) mod 0x7f000001` |

Native verdict on a packet: `$EXP verify-packet verifier/fixture <packet> --derived` prints `native-accepted`, `native-rejected: ...` or `decode-rejected: ...` (exit code is 0 in all three).

## Status

| Item | State |
|---|---|
| Fork, `vk_map.bin`, `vk_root`, guest ELF, program key, shrink key root | Final for review. Guest built twice from clean, identical; shrink key root derived from source once and matched. |
| Creation bytecode, kernels | Final build at final addresses is in `contracts/starfish/test/creation-fixture/`; two clean builds byte-identical. The tarball here is the pre-final-address build. |
| Runtime code hashes, kernel list hash, deployment addresses | Final: `contracts/starfish/programs/pins.json`, `contracts/starfish/script/create3.json`. |
| Run so far | One real proof end to end, accepted natively and on a local Osaka anvil with the transaction gas cap. All cases in `reject-cases.json` refused on that anvil. 746-case differential against the native verifier, no unexpected disagreement. |
| Not run | Native verifier on the public-values cases. A landing on mainnet itself (two blocks settled and landed on a mainnet fork: `docs/REHEARSAL.md`). Full test suite of the proving-system fork on this package. Command C and D exactly as written above (they are condensed from the scripts that were run). |

## Archive hashes

```
4f4c0e1bd4f03e8d28f977bbd9ea2521d0566d8f8f82d10bca92132a8d8939c2  fork/ziren-9dad0989.tar.gz
c69bb7178d1bb366ee4b0b7362737666c25dfd7f521781c26c53ddf27f22176b  fork/prod-759024ee.patch
c2a93c26668cb2e78b734df81eb02825cc918322b373c901015ca155cdc0ea05  exporter/exporter.tar.gz
9a27e32d55f877a6a748b259c179dbe5859b4affe44eafd1028e2ffdcec7e93f  verifier/verifier.tar.gz
```
