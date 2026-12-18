import sys, struct, collections, bisect
from capstone import *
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
    if info&15==2: funcs.append((v,sz,nm(strt[4],n)))
funcs.sort(); starts=[f[0] for f in funcs]
def fn(a):
    i=bisect.bisect_right(starts,a)-1
    return funcs[i] if i>=0 else (0,0,'?')
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32+CS_MODE_LITTLE_ENDIAN)
base=text[3]; code=d[text[4]:text[4]+text[5]]
ins=[]
for k in range(0,len(code),4):
    w=struct.unpack('<I',code[k:k+4])[0]
    ins.append(w)
def dis(a):
    k=a-base
    r=list(md.disasm(code[k:k+4],a))
    return (r[0].mnemonic+' '+r[0].op_str) if r else '.word %08x'%ins[k//4]
sites=[base+i*4 for i,w in enumerate(ins) if (w>>26)==0 and (w&63)==12]
print('syscall instructions:',len(sites))
byfn=collections.defaultdict(list)
for a in sites: byfn[fn(a)].append(a)
for f,l in byfn.items():
    print('\n== %s @%x size %d  sites %s'%(f[2][:110],f[0],f[1],[hex(x) for x in l]))
    for a in l:
        for b in range(a-4*int(sys.argv[2]),a+8,4): print('   %x  %s'%(b,dis(b)))
        print('   --')
print('\n== entry')
for b in range(e_entry,e_entry+4*14,4): print('   %x  %s'%(b,dis(b)))
