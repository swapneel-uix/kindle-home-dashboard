from pathlib import Path
import struct,hashlib,json
root=Path(__file__).parent
obj=(root/'bridge.o').read_bytes();shoff=struct.unpack_from('<I',obj,32)[0];shsize,shnum,shstr=struct.unpack_from('<HHH',obj,46)
secs=[struct.unpack_from('<10I',obj,shoff+i*shsize) for i in range(shnum)]
ss=secs[shstr];names=obj[ss[4]:ss[4]+ss[5]]
def name(i):return names[secs[i][0]:].split(b'\0',1)[0].decode()
ti=next(i for i in range(shnum) if name(i)=='.text');t=secs[ti];code=obj[t[4]:t[4]+t[5]]
assert not any(s[1] in (4,9) and s[7]==ti and s[5] for s in secs),'unexpected code relocations'
sym=next(s for s in secs if s[1]==2);st=secs[sym[6]];strings=obj[st[4]:st[4]+st[5]];symbols={}
for i in range(sym[4],sym[4]+sym[5],16):
 n,v,z,info,other,idx=struct.unpack_from('<IIIBBH',obj,i)
 if idx==ti:symbols[strings[n:].split(b'\0',1)[0].decode()]=v
import argparse
parser=argparse.ArgumentParser(description='Patch only the tested PW1 Mesquite executable')
parser.add_argument('--input',required=True,type=Path)
args=parser.parse_args()
src=args.input.read_bytes()
if hashlib.sha256(src).hexdigest() != '2d7961b946c3d905eeae01007a7c88eac0f035809b7a30cb8e44c12d863be2a6':
 raise SystemExit('Unsupported Mesquite checksum: no output written. Do not bypass this check.')
b=bytearray(src)
phoff=struct.unpack_from('<I',b,28)[0];size,num=struct.unpack_from('<HH',b,42)
ph=[struct.unpack_from('<8I',b,phoff+i*size) for i in range(num)]
va=(max(p[2]+p[5] for p in ph if p[0]==1)+0x7fff)&~0x7fff
off=(len(b)+0x7fff)&~0x7fff
idx=next(i for i,p in enumerate(ph) if p[0]==4)
struct.pack_into('<8I',b,phoff+idx*size,1,off,va,va,len(code),len(code),5,0x8000)
b.extend(b'\0'*(off-len(b)));b.extend(code)
patches=[]
for at,expected,symbol in [(0x332e4,0xe284000c,'dispatch_bridge'),(0x4a4f4,0xe1a0c00d,'pan_bridge'),(0x2c1c0,0xe3a03000,'release_bridge')]:
 pos=at-0x8000;assert struct.unpack_from('<I',b,pos)[0]==expected
 target=va+symbols[symbol];delta=target-at-8;assert delta%4==0 and -(1<<25)<=delta<(1<<25)
 word=0xea000000|((delta>>2)&0xffffff);struct.pack_into('<I',b,pos,word);patches.append({'address':hex(at),'target':hex(target),'original':hex(expected),'replacement':hex(word)})
assert struct.unpack_from('<I',b,0x2c1d0-0x8000)[0]==0x0a00004d
struct.pack_into('<I',b,0x2c1d0-0x8000,0x0a000001) # no pending timer: skip cancellation, still mark release
patches.append({'address':'0x2c1d0','original':'0x0a00004d','replacement':'0x0a000001'})
if hashlib.sha256(b).hexdigest() != '4f6d1bb0f477fdefc587a1f6ed6cabc6f4ad6a1f50f64c329c1171dafd865242':
 raise SystemExit('Unexpected output checksum: check assembler/version; no output written.')
(root/'mesquite-pan-n1').write_bytes(b)
report={'source_sha256':hashlib.sha256(src).hexdigest(),'output_sha256':hashlib.sha256(b).hexdigest(),'segment_va':va,'segment_offset':off,'code_bytes':len(code),'symbols':symbols,'patches':patches}
(root/'build.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
