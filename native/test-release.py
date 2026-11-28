exec(open('native/test.py').read().split('for s in [1,2,3]')[0].replace('r=Path(__file__).parent','r=Path("native")'))
for pending in [0,1]:
 for origin in [False,True]:
  u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x200000)
  phoff=struct.unpack_from('<I',b,28)[0];sz,n=struct.unpack_from('<HH',b,42)
  for i in range(n):
   p=struct.unpack_from('<8I',b,phoff+sz*i)
   if p[0]==1:u.mem_write(p[2],b[p[1]:p[1]+p[4]])
  g=0x110000;e=0x111000;stop=0x180000
  u.mem_write(g+8,bytes([pending]));u.mem_write(g+24,bytes([origin]));u.mem_write(g+76,struct.pack('<I',2));u.mem_write(e,struct.pack('<I',7));u.mem_write(e+16,struct.pack('<2d',619.5,280.25));u.mem_write(e+40,struct.pack('<I',1))
  u.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(UC_ARM_REG_FPEXC,0x40000000);u.reg_write(UC_ARM_REG_SP,0x170000);u.reg_write(UC_ARM_REG_LR,stop);u.reg_write(UC_ARM_REG_R0,g);u.reg_write(UC_ARM_REG_R1,e)
  def hook(uc,a,s,d):
   if a==stop:uc.emu_stop()
   if a==0x1fda0:
    uc.mem_write(uc.reg_read(UC_ARM_REG_R1),struct.pack('<i',10));uc.mem_write(uc.reg_read(UC_ARM_REG_R2),struct.pack('<i',20));uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
   if a==0x36b88:
    uc.mem_write(g+8,b'\0');uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
  u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x2c0b8,stop+4,count=500)
  assert struct.unpack('<I',u.mem_read(g+76,4))[0]==3
  assert u.mem_read(g+16,2)==b'\1\1'
  assert struct.unpack('<2d',u.mem_read(g+56,16))==(619.5+(10 if origin else 0),280.25+(20 if origin else 0))
  assert u.reg_read(UC_ARM_REG_SP)==0x170000
print('PASS: release with pending/expired timer and local/absolute coordinates; state3, final coords, recognition flags, stack.')
