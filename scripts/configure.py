#!/usr/bin/env python3
"""Select bulbs from a private WiZ export without printing its key or MACs."""
import argparse,json,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('export',type=Path);args=p.parse_args()
data=json.loads(args.export.read_text());key=data.get('udp_signing_key','')
try: decoded=bytes.fromhex(key)
except ValueError:raise SystemExit('The export signing key must be hexadecimal.')
if not decoded:raise SystemExit('The export does not contain udp_signing_key.')
devices=data.get('devices',[])
if not devices:
    raise SystemExit('No devices found in this export.')
for i, device in enumerate(devices, 1):
    print(i, device.get('name') or 'Unnamed')
answer = input('Light numbers in display order (e.g. 3,1 or all): ').strip()
selected = []
seen = set()
try:
    numbers = range(1, len(devices)+1) if answer.lower() == 'all' else map(int, answer.split(','))
    for number in numbers:
        if not 1 <= number <= len(devices):
            raise ValueError()
        device = devices[number-1]
        mac = device['mac_address'].lower().replace(':','').replace('-','')
        if len(mac) != 12 or any(c not in '0123456789abcdef' for c in mac) or mac in seen:
            raise ValueError()
        seen.add(mac)
        name = (device.get('name') or '').strip() or 'Light ' + str(number)
        selected.append({'name':name, 'mac_address':mac})
except (ValueError, KeyError, AttributeError):
    raise SystemExit('Choose distinct listed lights with valid MAC addresses.')
out=Path(__file__).resolve().parents[1]/'dist/home-controller/private'
out.mkdir(parents=True,exist_ok=True);os.chmod(out,0o700)
target=out/'wiz-export.json'
if target.exists():raise SystemExit('Configuration already exists; back it up and remove it before replacing.')
fd=os.open(str(target),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f:json.dump({'udp_signing_key':key,'devices':selected},f,indent=2)
print('Private configuration saved. The key was not printed.')
