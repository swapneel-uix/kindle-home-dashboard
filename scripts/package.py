#!/usr/bin/env python3
"""Build a PRIVATE USB install tree, fetching hash-pinned WebLaunch inputs."""
from pathlib import Path
import hashlib,json,shutil,urllib.request
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
manifest=json.loads((ROOT/'launcher/upstream.json').read_text())
exe=ROOT/'native/mesquite-pan-n1'
expected='4f6d1bb0f477fdefc587a1f6ed6cabc6f4ad6a1f50f64c329c1171dafd865242'
if not exe.exists() or hashlib.sha256(exe.read_bytes()).hexdigest()!=expected:
 raise SystemExit('Build the native patch first; see docs/INSTALL.md.')
inputs={}
for name,digest in manifest['files'].items():
 url='https://raw.githubusercontent.com/PaulFreund/WebLaunch/'+manifest['commit']+'/'+name
 data=urllib.request.urlopen(url,timeout=30).read()
 if hashlib.sha256(data).hexdigest()!=digest:raise SystemExit('Upstream checksum mismatch: '+name)
 inputs[name]=data.decode()
app=OUT/'extensions/NativeHome'
shutil.copytree(ROOT/'launcher',app,dirs_exist_ok=True)
(app/'upstream.json').unlink(missing_ok=True)
s=inputs['bin/index.html'].replace('com.PaulFreund.WebLaunch','com.swapneel.NativeHome')
s=s.replace("var appName = 'com.swapneel.NativeHome';", "var appName = 'com.swapneel.NativeHome';\n                var contentWindow = null;")
needle='kindle.chrome.createContentWindow(sessionSettings.url);'
assert s.count(needle)==1
s=s.replace(needle,'''contentWindow = kindle.chrome.createContentWindow(sessionSettings.url);
                    kindle.gestures.onpan = function (ax, ay, bx, by, state) {
                        if (contentWindow && typeof contentWindow.nativePanUpdate === 'function')
                            contentWindow.nativePanUpdate(ax, ay, bx, by, state);
                    };''')
s=s.replace('function closeApp()','function closeApp()')
needle='pillowHelper.UnRegisterStatusBarEventCallback(appName);'
s=s.replace(needle,'''kindle.gestures.onpan = null;
                    if (contentWindow && typeof contentWindow.nativePanCancel === 'function') contentWindow.nativePanCancel();
                    '''+needle)
(app/'bin/index.html').write_text(s)
s=inputs['bin/config.xml'].replace('com.PaulFreund.WebLaunch','com.swapneel.NativeHome')
needle='name="drag" value="yes"';assert needle in s
s=s.replace(needle,needle+' properties="drag-fire-rate:50"')
(app/'bin/config.xml').write_text(s)
(app/'bin/pillowHelper.js').write_text(inputs['bin/pillowHelper.js'])
shutil.copyfile(exe,app/'bin/mesquite-pan-n2')
controller=OUT/'home-controller';controller.mkdir(exist_ok=True)
for directory in ['backend','dashboard']:shutil.copytree(ROOT/directory,controller/directory,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
shutil.copyfile(ROOT/'manage.py',controller/'manage.py')
(controller/'private').mkdir(exist_ok=True)
print('Private install tree ready:',OUT)
print('Add your private configuration using scripts/configure.py. Never publish dist/.')
