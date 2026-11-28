import struct,json
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
r=Path(__file__).parent;b=(r/'mesquite-pan-n1').read_bytes()
def trial(values,state,callback=True,payload=True):
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x200000)
 phoff=struct.unpack_from('<I',b,28)[0];sz,n=struct.unpack_from('<HH',b,42)
 for i in range(n):
  p=struct.unpack_from('<8I',b,phoff+sz*i)
  if p[0]==1:u.mem_write(p[2],b[p[1]:p[1]+p[4]])
 obj=0x110000;ctx=0x111000;stop=0x180000;sp=0x170000
 def w(a,v):u.mem_write(a,struct.pack('<I',v))
 w(obj+16,0x1234);w(obj+36,0x5678 if callback else 0);w(obj+12,0x9012)
 u.mem_write(ctx+40,struct.pack('<4d',*values));w(ctx+76,state)
 u.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 regs=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]
 for i,k in enumerate(regs):u.reg_write(k,0x2220+i)
 u.reg_write(UC_ARM_REG_SP,sp);u.reg_write(UC_ARM_REG_LR,stop)
 # Exercise original callback dispatcher, patched wrapper, and new native bridge.
 u.reg_write(UC_ARM_REG_R0,10);u.reg_write(UC_ARM_REG_R1,ctx if payload else 0);u.reg_write(UC_ARM_REG_R2,obj)
 nums=[];calls=[]
 def hook(uc,a,s,data):
  if a==stop:uc.emu_stop();return
  if a==0x1ff20:
   assert uc.reg_read(UC_ARM_REG_SP)%8==0
   assert uc.reg_read(UC_ARM_REG_R0)==0x1234
   nums.append(struct.unpack('<d',struct.pack('<II',uc.reg_read(UC_ARM_REG_R2),uc.reg_read(UC_ARM_REG_R3)))[0]);uc.reg_write(UC_ARM_REG_R0,0x140000+len(nums)*8);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
  if a==0x2118c:
   st=uc.reg_read(UC_ARM_REG_SP);arr,exc=struct.unpack('<II',uc.mem_read(st,8));assert exc==0
   assert [uc.reg_read(k) for k in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]]==[0x1234,0x5678,0x9012,5]
   assert list(struct.unpack('<5I',uc.mem_read(arr,20)))==[0x140000+i*8 for i in range(1,6)]
   calls.append(True);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x4a7fc,stop+4,count=1000)
 assert u.reg_read(UC_ARM_REG_PC)==stop and u.reg_read(UC_ARM_REG_SP)==sp
 assert [u.reg_read(k) for k in regs]==[0x2220+i for i in range(8)]
 assert nums==(list(values)+[float(state)] if callback and payload else [])
 assert len(calls)==(1 if callback and payload else 0)
for s in [1,2,3]:trial([285.5,500.25,300.75,480.125],s)
trial([-3.5,0,758,1024],2);trial([1,2,3,4],2,False);trial([1,2,3,4],2,True,False)
# Verify dispatch trampoline passes context and resumes original native scrolling path.
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x200000);u.mem_write(0x8000,b[:0x9b2cc]);m=json.loads((r/'build.json').read_text());u.mem_write(m['segment_va'],b[m['segment_offset']:]);u.reg_write(UC_ARM_REG_R4,0x110000);u.reg_write(UC_ARM_REG_R5,0x111000);u.reg_write(UC_ARM_REG_SP,0x170000)
def dispatch(uc,a,s,d):
 if a==0x34258:
  assert [uc.reg_read(k) for k in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2]]==[0x11000c,10,0x111000];uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 if a==0x332f0:uc.emu_stop()
u.hook_add(UC_HOOK_CODE,dispatch);u.emu_start(0x332e4,0x332f4,count=100);assert u.reg_read(UC_ARM_REG_PC)==0x332f0
print('PASS: 6 ARM callback tests; numeric fields/state, absent callback/payload, argument ABI, stack/callee registers; dispatch trampoline resumes scrolling.')
