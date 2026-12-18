import sys,re
p=2130706433
f=open(sys.argv[1]).read()
m=re.search(r'pub const RC_16_38_U32[^=]*=\s*\[(.*?)\n\];',f,re.S)
rows=[[int(x,16) for x in re.findall(r'0x[0-9a-fA-F]+',r)] for r in re.findall(r'\[(.*?)\]',m.group(1),re.S)]
consts=[x for r in rows[:4] for x in r]+[r[0] for r in rows[4:34]]+[x for r in rows[34:] for x in r]
mont=[(x<<32)%p for x in consts]
for path in sys.argv[2:]:
    s=open(path,errors='replace').read()
    nums=set(int(x,16) for x in re.findall(r'0x[0-9a-fA-F]{1,8}\b',s))|set(int(x) for x in re.findall(r'(?<![0-9a-fA-Fx])\d{6,10}(?![0-9a-fA-F])',s))
    c=sum(x in nums for x in consts); mm=sum(x in nums for x in mont)
    print('%-70s canonical %d/158  montgomery %d/158'%(path[-70:],c,mm))
