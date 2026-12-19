// keccak-256, plain implementation for the generator's selector computation
const RC=[0x1n,0x8082n,0x800000000000808an,0x8000000080008000n,0x808bn,0x80000001n,0x8000000080008081n,0x8000000000008009n,0x8an,0x88n,0x80008009n,0x8000000an,0x8000808bn,0x800000000000008bn,0x8000000000008089n,0x8000000000008003n,0x8000000000008002n,0x8000000000000080n,0x800an,0x800000008000000an,0x8000000080008081n,0x8000000000008080n,0x80000001n,0x8000000080008008n];
const ROT=[0,1,62,28,27,36,44,6,55,20,3,10,43,25,39,41,45,15,21,8,18,2,61,56,14];
const M=(1n<<64n)-1n; const rol=(x,n)=>n===0?x:((x<<BigInt(n))|(x>>BigInt(64-n)))&M;
function f(s){for(let r=0;r<24;r++){const C=[];for(let x=0;x<5;x++)C[x]=s[x]^s[x+5]^s[x+10]^s[x+15]^s[x+20];
for(let x=0;x<5;x++){const D=C[(x+4)%5]^rol(C[(x+1)%5],1);for(let y=0;y<25;y+=5)s[x+y]^=D;}
const B=new Array(25);for(let x=0;x<5;x++)for(let y=0;y<5;y++)B[y+5*((2*x+3*y)%5)]=rol(s[x+5*y],ROT[x+5*y]);
for(let x=0;x<5;x++)for(let y=0;y<5;y++)s[x+5*y]=B[x+5*y]^((~B[(x+1)%5+5*y]&M)&B[(x+2)%5+5*y]);
s[0]^=RC[r];}}
export function keccak_256(data){const rate=136;const b=Array.from(data);b.push(0x01);while(b.length%rate)b.push(0);b[b.length-1]|=0x80;
const s=new Array(25).fill(0n);for(let o=0;o<b.length;o+=rate){for(let i=0;i<rate;i++)s[i>>3]^=BigInt(b[o+i])<<BigInt(8*(i&7));f(s);}
const out=new Uint8Array(32);for(let i=0;i<32;i++)out[i]=Number((s[i>>3]>>BigInt(8*(i&7)))&0xffn);return out;}
