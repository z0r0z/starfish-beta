# Read only. Compares the code deployed at the places of script/create3.json with programs/pins.json.
# usage: deployed_vs_pins.py <contracts/starfish dir> <rpc url>
import json, sys, urllib.request
from Crypto.Hash import keccak
root, rpc = sys.argv[1], sys.argv[2]
def k(b): return "0x" + keccak.new(digest_bits=256, data=b).hexdigest()
def call(method, params):
    req = urllib.request.Request(rpc, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
                                 {"Content-Type": "application/json", "User-Agent": "curl/8"})
    r = json.load(urllib.request.urlopen(req, timeout=60))
    if "error" in r: raise SystemExit(r["error"])
    return r["result"]
places = json.load(open(root + "/script/create3.json"))
pins = json.load(open(root + "/programs/pins.json"))
blk = call("eth_blockNumber", [])
print("block", int(blk, 16))
lst = b""; empty = 0; n = 0; seen = {}
for name, v in places.items():
    if not isinstance(v, dict): continue
    n += 1
    code = bytes.fromhex(call("eth_getCode", [v["address"], blk])[2:])
    if not code: empty += 1; print("--  ", name, v["address"], "no code"); continue
    h = k(code); seen[name] = h
    if name.startswith("ZirenKernel") and name[11:].isdigit():
        lst += bytes(12) + bytes.fromhex(v["address"][2:]) + bytes.fromhex(h[2:])
    print(f"    {name:22s} {v['address']} {len(code):6d} {h}")
print("places", n, "empty", empty)
def cmp(what, got, pin): print(("ok  " if got == pin else "FAIL"), what, got, "" if got == pin else "pinned " + pin)
cmp("Ziren entry code hash", seen.get("ZirenShrinkVerifier"), pins["ziren"]["entry_codehash"])
cmp("Ziren kernels hash   ", k(lst), pins["code"]["ziren_kernels_hash"])
cmp("Hasher runtime hash  ", seen.get("TacitV2Hasher"), pins["exodus"]["hasher_codehash"])
