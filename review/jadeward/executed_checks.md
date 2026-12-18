# Starfish beta: checks executed locally (WSL), 2026-12-16

- Archive hashes, guest ELF, vk_map.bin, Cargo.lock: match ziren-review/README.md (patch hash matches from the git blob; the Windows checkout converts line endings).
- Command A (vk_root from vk_map.bin): MATCH 0x0086542d...8052, 42 s.
- Command B (machine -> program.bin): byte-identical, 30,641 operations.
- Command C, first half: `export_fixture replay verifier/fixture out/fx --derived` then compile: machine.json, statement.json, raw.bin and program.bin identical to the fixture. `verify-packet` on raw.bin: native-accepted. solc 0.8.30 not installed, bytecode rebuild not run.
- reject-cases.json `raw_packet_u32le_plus_one_mod_0x7f000001` (126 offsets), native verifier: 126 native-rejected.
- Sweep, +1 mod p on every 97th u32 of raw.bin (668 mutations): 667 native-rejected, 1 decode-rejected, 0 accepted.
- Packet layout: 38-byte header, 27,922 fields (u32 LE), 4,608 digests. Fields 15764..15784 (21 fields) can each be changed (+1 mod p) and the native verifier still accepts. Neighbours 15763 and 15785 are rejected. Not tested on the EVM verifier.
- spend: 15 tests pass, 3 ignored; ignored `malformed_proofs_are_refused_without_panicking` (2,000 structural + 1,000 byte mutants, 0 accepted, no panic) and `security_bits` (in use: conjectured 128, proven 113, BCIKS20 96.6) run and pass.
- block: test suite passes.

# Second pass, 2026-12-17 (version 1.1)

- Command C, bytecode half: `build-native.py --two-step --extra "--dfs-merkle --merge-first-step" --fresh` with solc 0.8.30+commit.73712a01 (pycryptodome 3.24.1; the README names 3.23.0), 366 s, under a 16 GB memory cap. `cmp` of all 44 generated files against `verifier/build/` (36 kernels, CompiledWhirVerifier, NativeClosingDriver, ProofCacheModule, 4 creation files, native.json): identical. `src/` identical. keccak of entry, whir and closing creation code: 0x308811fc...6158, 0xcdb2f891...9155, 0xfcadcbea...c60d, the README's.
- `pocs/second-pass/kernel_hashes.py out/build`: 36 kernel `code_hash` values recomputed from `runtime`, 0 mismatches.
- `pocs/second-pass/public_value_flips.sh`: xor 1 into each of the 576 public-value bytes, honest `raw.bin`, `verify-packet --derived`: 576 native-rejected ("public values digest mismatch"), 0 accepted, 421 s. Honest values: native-accepted.
- `pocs/second-pass/guest_syscalls.py guest.elf 7` (capstone 5.0.7): 22 syscall instructions in syscall_sha256_compress (0x01010006), syscall_sha256_extend (0x30010005), syscall_halt (8 x 0x10, 8 x 0x1a, 1 x 0x00), read_vec_raw (0xf0, 0xf1), syscall_write (0x02).
- `pocs/second-pass/guest_stack.py guest.elf`: 860 functions, 789 with a frame, largest 19,456 (tacit_block_v2::run), no dynamic sp adjust, deepest direct-call chain 33,904 bytes, 40 functions on a direct-call cycle (core sort, p3_util transpose, panic_fmt), 367 indirect call or jump sites in 109 functions, no direct branch or jump onto a syscall or the instruction before it.
- `pocs/second-pass/poseidon2_constants.py <Plonky3 checkout 5ccd557> ziren/crates/primitives/src/lib.rs`: generator at (8,20) equals Plonky3's literal KoalaBear constants; at (8,30) equals the fork's 38 rows; internal tails zero; all canonical.
- `pocs/second-pass/poseidon2_copies.py`: constants.go 158/158, poseidon2_constants.hpp 158/158, vk_root.py 158/158; Kernel_00051_00052 carries the 128 external constants as literals and the 30 internal ones packed in four words, in order.
- `pocs/second-pass/whir_figures.rs`, built as an example of `ziren-shrink-export` with `--features machine,zkm-pcs/zk`: figures of section 6. Query counts 49, 41, 30, 27, 24 (shrink) and 47, 29, 23, 21 (hiding wrap).
- `pocs/second-pass/hasher_vectors.py <Plonky3 checkout 0d80373> test/fixtures/exodus-hashes.json programs/pins.json`: constants equal the generator's at (8,20); 64/64 permutations, 256/256 compress, 256/256 h64, 128/128 leaves, nullifiers and owners, 24/24 note paths, both empty trees; empty note root 0x22b9a0ca...67fd equals the pin.
- `node script/gen-hasher.mjs` in a scratch copy with `pocs/second-pass/keccak_for_gen_hasher.js` as `dapp/vendor/tacit-deps.min.js`: output identical to the committed `src/TacitV2Hasher.sol` (git blob), byte for byte.
- `diff` of `src/sp1-praxis/Groth16Verifier.sol` against `test/sp1-v6.1.0/v6.1.0/Groth16Verifier.sol`: pragma and DELTA_NEG_X_0, X_1, Y_0, Y_1 only. `pocs/second-pass/groth16_key.py`: delta x equal to the key file's, point on the twist curve, sign consistent with the compression flag; alpha x and 6/6 public-input points found in the contract. sha256 of the key file 37a97008...6654.
- `pocs/second-pass/create3_places.py script/create3.json`: 51 places recomputed (guarded salt, CreateX proxy, nonce 1), all equal, all salts the deployer's, none repeated; TacitV2Calls, TacitV2Lens, ZirenStreamGate are zero.
- Read, not run: `script/DeployTacitBlocksV2.s.sol` in full; `fork/prod-759024ee.patch`; `ziren-patches/RustCrypto-hashes` at dbfdbd08 against the published sha2 0.10.9.
