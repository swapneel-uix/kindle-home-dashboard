#!/usr/bin/env python3
"""Select two bulbs from a private WiZ export without printing its key or MACs."""
import argparse,json,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('export',type=Path);args=p.parse_args()
data=json.loads(args.export.read_text());key=data.get('udp_signing_key','')
try: decoded=bytes.fromhex(key)
except ValueError:raise SystemExit('The export signing key must be hexadecimal.')
if not decoded:raise SystemExit('The export does not contain udp_signing_key.')
devices=data.get('devices',[])
if len(devices)<2:raise SystemExit('This version requires two lights in the export.')
for i,d in enumerate(devices,1): print(str(i)+'. '+str(d.get('name','Unnamed')))
try:
 bedroom=int(input('Number for Bedroom: '))-1
 living=int(input('Number for Living Room Lamp: '))-1
 if bedroom==living or min(bedroom,living)<0 or max(bedroom,living)>=len(devices):raise ValueError()
 selected=[]
 for i,name in [(bedroom,'Bedroom'),(living,'Living Room Lamp')]:
  mac=devices[i]['mac_address']; normalized=mac.replace(':','').replace('-','')
  if len(normalized)!=12:raise ValueError()
  int(normalized,16);selected.append({'name':name,'mac_address':mac})
except (ValueError,KeyError):raise SystemExit('Choose two different valid lights with MAC addresses.')
out=Path(__file__).resolve().parents[1]/'dist/home-controller/private'
out.mkdir(parents=True,exist_ok=True);os.chmod(out,0o700)
target=out/'wiz-export.json'
if target.exists():raise SystemExit('Configuration already exists; back it up and remove it before replacing.')
fd=os.open(str(target),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f:json.dump({'udp_signing_key':key,'devices':selected},f,indent=2)
print('Private configuration saved. The key was not printed.')
