import sys, re, importlib.util
P=sys.argv[1]; fork=sys.argv[2]
spec=importlib.util.spec_from_file_location('gc',P+'/poseidon2/generate_constants.py'); gc=importlib.util.module_from_spec(spec); spec.loader.exec_module(gc)
p=2130706433; n=31; t=16
def gen(RF,RP):
    g=gc.GrainLFSR(n,t,RF,RP)
    return gc.generate_round_constants_poseidon2(g,p,n,t,RF,RP)
print('alpha',gc.compute_alpha(p),'round numbers from the script at M=128:',gc.compute_round_numbers(p,t,gc.compute_alpha(p),128))
# Plonky3 literals
src=open(P+'/koala-bear/src/poseidon2.rs').read()
def lit(name):
    m=re.search(name+r'[^=]*=\s*KoalaBear::new(?:_2d)?_array\((.*?)\);',src,re.S)
    return [int(x,16) for x in re.findall(r'0x[0-9a-fA-F]+',m.group(1))]
ei,inn,ef=gen(8,20)
flat=lambda rows:[x for r in rows for x in r]
print('(8,20) vs Plonky3 literals: initial',flat(ei)==lit('KOALABEAR_POSEIDON2_RC_16_EXTERNAL_INITIAL'),'internal',inn==lit('KOALABEAR_POSEIDON2_RC_16_INTERNAL'),'final',flat(ef)==lit('KOALABEAR_POSEIDON2_RC_16_EXTERNAL_FINAL'))
f=open(fork).read()
m=re.search(r'pub const RC_16_38_U32[^=]*=\s*\[(.*?)\n\];',f,re.S)
rows=[[int(x,16) for x in re.findall(r'0x[0-9a-fA-F]+',r)] for r in re.findall(r'\[(.*?)\]',m.group(1),re.S)]
print('fork rows',len(rows),[len(r) for r in rows]==[16]*38)
ei,inn,ef=gen(8,30)
print('(8,30) vs fork: initial',rows[:4]==ei,'internal',[r[0] for r in rows[4:34]]==inn,'internal tails zero',all(x==0 for r in rows[4:34] for x in r[1:]),'final',rows[34:]==ef)
print('all canonical (<p):',all(x<p for r in rows for x in r))
