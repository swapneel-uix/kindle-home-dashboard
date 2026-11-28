from pathlib import Path
import hashlib,os,shutil
base=Path('/mnt/us/extensions/NativeHome')
checks=[(Path('/usr/bin/mesquite'),'2d7961b946c3d905eeae01007a7c88eac0f035809b7a30cb8e44c12d863be2a6'),(base/'bin/mesquite-pan-n2','4f6d1bb0f477fdefc587a1f6ed6cabc6f4ad6a1f50f64c329c1171dafd865242')]
for p,expected in checks:
    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise RuntimeError('Checksum mismatch: '+str(p))
dest=Path('/var/tmp/native-home');dest.mkdir(mode=0o700,exist_ok=True)
shutil.copyfile(base/'bin/mesquite-pan-n2',dest/'mesquite')
os.chmod(str(dest/'mesquite'),0o700)
print('Firmware and diagnostic checksums verified; runtime copy prepared.')
