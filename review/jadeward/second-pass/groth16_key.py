import sys,re
vk=open(sys.argv[1],'rb').read(); sol=open(sys.argv[2]).read()
q=21888242871839275222246405745257275088696311157297823662689037894645226208583
c=lambda n:int(re.search(n+r'\s*=\s*(\d+);',sol).group(1))
nx0,nx1,ny0,ny1=c('DELTA_NEG_X_0'),c('DELTA_NEG_X_1'),c('DELTA_NEG_Y_0'),c('DELTA_NEG_Y_1')
print('vk.bin length',len(vk))
blob=vk[224:288]; flag=blob[0]>>6
a1=int.from_bytes(blob[:32],'big')&((1<<254)-1); a0=int.from_bytes(blob[32:],'big')
# which of X_0/X_1 is the imaginary part: compare both ways
print('flag bits',bin(flag),'| X matches (X_1=A1? X_0=A0?):',(nx1==a1 and nx0==a0),'| swapped:',(nx0==a1 and nx1==a0))
# on-curve check over Fp2 = Fp[u]/(u^2+1), twist b' = 3/(9+u)
def mul(x,y): return ((x[0]*y[0]-x[1]*y[1])%q,(x[0]*y[1]+x[1]*y[0])%q)
def inv(x):
    d=pow((x[0]*x[0]+x[1]*x[1])%q,q-2,q); return (x[0]*d%q,(-x[1])*d%q)
for label,(X,Y) in {'X_0 real':((nx0,nx1),(ny0,ny1)),'X_1 real':((nx1,nx0),(ny1,ny0))}.items():
    b=mul((3,0),inv((9,1)))
    rhs=mul(mul(X,X),X); rhs=((rhs[0]+b[0])%q,(rhs[1]+b[1])%q)
    print(label,'-> on the twist curve:',mul(Y,Y)==rhs)
# sign: delta = -(neg delta): y = q - negY ; gnark "largest" compares A1 first then A0
for label,(yr,yi) in {'X_0 real':(ny0,ny1),'X_1 real':(ny1,ny0)}.items():
    y=((q-yr)%q,(q-yi)%q); neg=(yr,yi)
    largest = (y[1],y[0])>(neg[1],neg[0])
    print(label,'-> y of delta is the lexicographically largest:',largest,'(flag 0b11 means largest, 0b10 smallest)')
# the other fields equal upstream's file, so compare the rest of the key bytes with the contract's constants for alpha (G1, compressed x)
ax=int.from_bytes(vk[0:32],'big')&((1<<254)-1)
print('alpha x in contract:',str(ax) in sol)
n=int.from_bytes(vk[288:292],'big'); print('public input points (K):',n)
ks=[int.from_bytes(vk[292+32*i:324+32*i],'big')&((1<<254)-1) for i in range(n)]
print('K x-coordinates found in contract:',sum(str(k) in sol for k in ks),'/',n)
