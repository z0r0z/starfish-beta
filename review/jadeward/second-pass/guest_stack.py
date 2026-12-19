import sys, struct, collections, bisect
sys.setrecursionlimit(100000)
d=open(sys.argv[1],'rb').read()
E='<'
(e_type,e_machine,e_version,e_entry,e_phoff,e_shoff,e_flags,e_ehsize,e_phentsize,e_phnum,e_shentsize,e_shnum,e_shstrndx)=struct.unpack(E+'HHIIIIIHHHHHH',d[16:52])
shs=[struct.unpack(E+'IIIIIIIIII',d[e_shoff+i*e_shentsize:e_shoff+i*e_shentsize+40]) for i in range(e_shnum)]
def nm(tab,n):
    e=d.find(b'\0',tab+n); return d[tab+n:e].decode(errors='replace')
names={nm(shs[e_shstrndx][4],s[0]):s for s in shs}
text=names['.text']; sym=names['.symtab']; strt=names['.strtab']
funcs=[]
for i in range(sym[5]//16):
    n,v,sz,info,oth,shn=struct.unpack(E+'IIIBBH',d[sym[4]+i*16:sym[4]+i*16+16])
    if info&15==2 and sz: funcs.append((v,sz,nm(strt[4],n)))
funcs=sorted(set(funcs)); starts=[f[0] for f in funcs]
base=text[3]; code=d[text[4]:text[4]+text[5]]
W=struct.unpack('<%dI'%(len(code)//4),code)
def fi(a):
    i=bisect.bisect_right(starts,a)-1
    return i if i>=0 and a<funcs[i][0]+funcs[i][1] else None
print('functions',len(funcs),'covered bytes',sum(f[1] for f in funcs),'text',len(code),'entry fn',funcs[fi(e_entry)][2] if fi(e_entry) is not None else None)
sysaddr=set(base+i*4 for i,w in enumerate(W) if (w>>26)==0 and (w&63)==12)
guard=set(a-4 for a in sysaddr)|sysaddr
# branch targets into guarded addrs
bad=[]
for i,w in enumerate(W):
    a=base+i*4; op=w>>26
    t=None
    if op in (2,3): t=((a+4)&0xf0000000)|((w&0x3ffffff)<<2)
    elif op in (4,5,6,7,20,21,22,23) or (op==1 and ((w>>16)&31) in (0,1,2,3,16,17,18,19)):
        imm=w&0xffff; imm-= (imm&0x8000)<<1; t=a+4+imm*4
    if t in guard and not (t in guard and (t-4 in sysaddr or t+4 in sysaddr) and False): bad.append((hex(a),hex(t)))
print('direct jumps/branches landing on a syscall or on the instruction that loads its code:',bad)
frame={}; calls=collections.defaultdict(set); indirect=collections.Counter(); dyn=[]
for idx,(v,sz,name) in enumerate(funcs):
    f=0
    for a in range(v,v+sz,4):
        w=W[(a-base)//4]; op=w>>26
        if op==9 and ((w>>21)&31)==29 and ((w>>16)&31)==29:
            imm=w&0xffff
            if imm&0x8000: f+=65536-imm if False else 0; f=max(f,0); frame.setdefault(idx,0); frame[idx]+= (65536-imm) if a< v+64 or True else 0
        if op==0 and (w&63) in (33,35,34) and ((w>>11)&31)==29: dyn.append((name[:60],hex(a)))  # addu/subu sp
        if op==3:
            t=((a+4)&0xf0000000)|((w&0x3ffffff)<<2); j=fi(t)
            if j is not None: calls[idx].add(j)
        if op==2:
            t=((a+4)&0xf0000000)|((w&0x3ffffff)<<2); j=fi(t)
            if j is not None and j!=idx: calls[idx].add(j)
        if op==0 and (w&63)==9: indirect[idx]+=1
        if op==0 and (w&63)==8 and ((w>>21)&31)!=31: indirect[idx]+=1
print('functions with a frame',len(frame),'largest',sorted(((frame[i],funcs[i][2][:70]) for i in frame),reverse=True)[:8])
print('dynamic sp adjust (alloca):',dyn[:10],len(dyn))
print('indirect call/jump sites',sum(indirect.values()),'in',len(indirect),'functions')
# SCC / recursion
color={}; depth={}; cyc=set()
def go(i,stack):
    if i in depth: return depth[i]
    if color.get(i)==1:
        cyc.add(i); return 0
    color[i]=1
    m=0
    for j in calls[i]:
        m=max(m,go(j,stack))
    color[i]=2
    depth[i]=frame.get(i,0)+m
    return depth[i]
e=fi(e_entry)
print('max static depth from entry (direct calls only):',go(e,[]),'bytes')
allmax=max(go(i,[]) for i in range(len(funcs)))
print('max static depth from any function:',allmax)
print('functions on a direct-call cycle:',[funcs[i][2][:80] for i in cyc][:20],len(cyc))
