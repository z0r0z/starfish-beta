from Crypto.Hash import keccak
import json,sys
b=sys.argv[1]
kk=lambda d: keccak.new(digest_bits=256,data=d).hexdigest()
for f in ["entry","whir","closing"]: print(f, kk(open(b+"/%s-creation.bin"%f,"rb").read()))
j=json.load(open(b+"/native.json"))
ks=j["kernels"]; print(len(ks), {k:(str(v)[:40]) for k,v in ks[0].items()})
bad=0
for k in ks:
    for key in ("runtime","bytecode","code","runtime_code"):
        if key in k:
            code=bytes.fromhex(k[key].replace("0x","")); 
            if kk(code)!=k["code_hash"].replace("0x",""): bad+=1
            break
    else: bad=-999
print("kernel code_hash mismatches",bad)
