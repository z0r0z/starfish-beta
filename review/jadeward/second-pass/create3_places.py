import json,sys
from Crypto.Hash import keccak
k=lambda b: keccak.new(digest_bits=256,data=b).digest()
j=json.load(open(sys.argv[1]))
cx=bytes.fromhex(j['createx'][2:]); dep=bytes.fromhex(j['deployer'][2:])
ph=k(bytes.fromhex('67363d3d37363d34f03d5260086018f3'))
print('proxy initcode hash',ph.hex())
ok=bad=0; seen_a=set(); seen_s=set(); zeros=[]
for name,v in j.items():
    if not isinstance(v,dict): continue
    salt=bytes.fromhex(v['salt'][2:]); addr=v['address'].lower()
    assert len(salt)==32
    own = salt[:20]==dep and salt[20]==0
    guarded=k(b'\0'*12+dep+salt)
    proxy=k(b'\xff'+cx+guarded+ph)[12:]
    a='0x'+k(b'\xd6\x94'+proxy+b'\x01')[12:].hex()
    good = own and a==addr and addr not in seen_a and salt not in seen_s
    seen_a.add(addr); seen_s.add(salt)
    lz=len(addr[2:])-len(addr[2:].lstrip('0'))
    zeros.append(lz)
    if good: ok+=1
    else: bad+=1; print('BAD',name,own,a,addr)
print('places',ok+bad,'ok',ok,'bad',bad,'leading zero nibbles min',min(zeros))
print('keys:',[n for n in j if not isinstance(j[n],dict)], 'kernels',sum(1 for n in j if n.startswith('ZirenKernel')))
