#!/usr/bin/env python3
"""Audit the public source tree; excluded local build inputs are never uploadable."""
from pathlib import Path
import re,subprocess
root=Path(__file__).resolve().parents[1]
# Git's candidate list honors .gitignore and includes newly added source files.
result=subprocess.run(['git','ls-files','--cached','--others','--exclude-standard'],cwd=root,text=True,capture_output=True,check=True)
failures=[]
for name in set(result.stdout.splitlines()):
 p=root/name
 if not p.is_file():continue
 data=p.read_bytes()
 if data.startswith(b'\x7fELF') or name.endswith(('.bin','.o','.ttf','.woff','.zip')):failures.append(name+': binary/dependency artifact')
 if name.startswith(('dist/','private/')) or p.name in ('wiz-export.json','discovery.json'):failures.append(name+': private/generated path')
 try:s=data.decode()
 except UnicodeDecodeError:continue
 if re.search(r'"udp_signing_key"\s*:\s*"[0-9a-fA-F]{16,}"',s):failures.append(name+': possible signing key')
 if re.search(r'(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})',s):failures.append(name+': possible GitHub credential')
 if re.search(r'/' + r'Users/[^/\s]+/',s):failures.append(name+': author machine path')
if failures:raise SystemExit('\n'.join(failures))
print('Public source audit passed. Also manually review git diff --cached before publishing.')
