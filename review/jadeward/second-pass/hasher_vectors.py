import sys, re, json, importlib.util, hashlib, struct
P3=sys.argv[1]; fx=json.load(open(sys.argv[2])); pins=json.load(open(sys.argv[3]))
spec=importlib.util.spec_from_file_location('gc',P3+'/poseidon2/generate_constants.py'); gc=importlib.util.module_from_spec(spec); spec.loader.exec_module(gc)
p=2130706433; n=31; t=16
g=gc.GrainLFSR(n,t,8,20); ei,inn,ef=gc.generate_round_constants_poseidon2(g,p,n,t,8,20)
flat=lambda rows:[x for r in rows for x in r]
print('fixture constants = regenerated (8,20):',fx['rcInitial']==flat(ei),fx['rcInternal']==inn,fx['rcFinal']==flat(ef))
inv=lambda k: pow(pow(2,k,p),p-2,p)
V=[p-2,1,2,inv(1),3,4,p-inv(1),p-3,p-4,inv(8),inv(3),inv(24),p-inv(8),p-inv(3),p-inv(4),p-inv(24)]
print('fixture diagonal = documented V:',fx['diag']==V)
# my own permutation (not the script's)
def m4(x):
    a,b,c,d=x
    return [(2*a+3*b+c+d)%p,(a+2*b+3*c+d)%p,(a+b+2*c+3*d)%p,(3*a+b+c+2*d)%p]
def ext(s):
    s=[y for i in range(0,16,4) for y in m4(s[i:i+4])]
    col=[sum(s[i+4*k] for k in range(4))%p for i in range(4)]
    return [(s[i]+col[i%4])%p for i in range(16)]
def perm(s):
    s=ext(list(s))
    for r in range(4):
        s=ext([pow((s[i]+ei[r][i])%p,3,p) for i in range(16)])
    for r in range(20):
        s[0]=pow((s[0]+inn[r])%p,3,p); tot=sum(s)%p
        s=[(tot+V[i]*s[i])%p for i in range(16)]
    for r in range(4):
        s=ext([pow((s[i]+ef[r][i])%p,3,p) for i in range(16)])
    return s
pi,po=fx['permIn'],fx['permOut']
print('permutation vectors:',sum(perm(pi[i:i+16])==po[i:i+16] for i in range(0,len(pi),16)),'/',len(pi)//16)
dig=lambda h:[int(h[2+8*i:10+8*i],16) for i in range(8)]
hexd=lambda d:'0x'+''.join('%08x'%x for x in d)
def compress(a,b):
    a=dig(a); b=dig(b); o=perm(a+b); return hexd([(o[i]+a[i])%p for i in range(8)])
print('compress vectors:',sum(compress(a,b)==o for a,b,o in zip(fx['compressA'],fx['compressB'],fx['compressOut'])),'/',len(fx['compressOut']))
z='0x'+'00'*32; ok=fx['noteZeros'][0]==z
for i in range(32):
    z=compress(z,z); ok&=(fx['noteZeros'][i+1]==z)
print('32-level empty note tree:',ok,'| root',z,'| pins empty_note_root equal:',pins['exodus']['empty_note_root']==z)
K=[int(hashlib.sha256(b'').hexdigest(),16)]  # placeholder, replaced below
def primes(n):
    out=[];c=2
    while len(out)<n:
        if all(c%q for q in out if q*q<=c): out.append(c)
        c+=1
    return out
def frac_root(x,r):
    # floor(frac(x^(1/r)) * 2^32) with integers
    lo,hi=0,1<<64
    X=x<<(32*r)
    while lo<hi:
        mid=(lo+hi+1)//2
        if mid**r<=X: lo=mid
        else: hi=mid-1
    return lo & 0xffffffff
pr=primes(64); K=[frac_root(q,3) for q in pr]; IV=[frac_root(q,2) for q in pr[:8]]
rotr=lambda x,k:((x>>k)|(x<<(32-k)))&0xffffffff
def h64(a,b):
    blk=bytes.fromhex(a[2:]+b[2:]); w=list(struct.unpack('>16I',blk))
    for i in range(16,64):
        s0=rotr(w[i-15],7)^rotr(w[i-15],18)^(w[i-15]>>3); s1=rotr(w[i-2],17)^rotr(w[i-2],19)^(w[i-2]>>10)
        w.append((w[i-16]+s0+w[i-7]+s1)&0xffffffff)
    a_,b_,c,d,e,f,g_,h=IV
    for i in range(64):
        S1=rotr(e,6)^rotr(e,11)^rotr(e,25); ch=(e&f)^(~e&g_&0xffffffff); t1=(h+S1+ch+K[i]+w[i])&0xffffffff
        S0=rotr(a_,2)^rotr(a_,13)^rotr(a_,22); mj=(a_&b_)^(a_&c)^(b_&c); t2=(S0+mj)&0xffffffff
        h,g_,f,e,d,c,b_,a_=g_,f,e,(d+t1)&0xffffffff,c,b_,a_,(t1+t2)&0xffffffff
    return '0x'+''.join('%08x'%((x+y)&0xffffffff) for x,y in zip(IV,[a_,b_,c,d,e,f,g_,h]))
# self-test of my SHA-256 compression: sha256 of the empty message is one padded block
pad=bytes([0x80])+b'\0'*63
print('own SHA-256 compression self-test:',h64('0x'+pad[:32].hex(),'0x'+pad[32:].hex())[2:]==hashlib.sha256(b'').hexdigest())
print('h64 vectors:',sum(h64(a,b)==o for a,b,o in zip(fx['h64A'],fx['h64B'],fx['h64Out'])),'/',len(fx['h64Out']))
z='0x'+'00'*32; ok=fx['nfZeros'][0]==z
for i in range(32):
    z=h64(z,z); ok&=(fx['nfZeros'][i+1]==z)
print('32-level empty nullifier tree:',ok)
# leaves / nullifiers / owners per the interface's formulas
def D(xs): return hexd(xs+[0]*(8-len(xs)))
okL=okN=okO=0
for i in range(len(fx['leaves'])):
    rho=fx['rhos'][6*i:6*i+6]; v=fx['values'][i]; owner=fx['owners'][i]
    lf=compress(compress(owner,D([rho[3],rho[4],rho[5],5])),hexd([rho[0],rho[1],rho[2],fx['assets'][i]]+[(v>>(16*k))&0xffff for k in range(4)]))
    okL+=lf==fx['leaves'][i]
    idx=fx['indices'][i]
    okN+=compress(fx['nullifierKeys'][i],D([2,idx&0xffff,idx>>16]))==fx['nullifiers'][i]
    okO+=compress(compress(fx['bindKeys'][i],D([4])),fx['nullifierKeys'][i])==fx['owners'][i]
print('leaf / nullifier / owner vectors:',okL,okN,okO,'/',len(fx['leaves']))
okP=0
for i in range(len(fx['pathLeaf'])):
    cur=fx['pathLeaf'][i]; idx=fx['pathIndex'][i]
    for d_ in range(32):
        s=fx['pathSiblings'][32*i+d_]
        cur=compress(cur,s) if (idx>>d_)&1==0 else compress(s,cur)
    okP+=cur==fx['pathRoot'][i]
print('note path vectors:',okP,'/',len(fx['pathLeaf']))
