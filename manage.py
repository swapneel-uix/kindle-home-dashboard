#!/usr/bin/env python3
import json, os, signal, subprocess, sys, time
from pathlib import Path
from urllib.request import urlopen
BASE = Path(__file__).resolve().parent
RUNTIME = Path('/var/tmp/home-controller')
URL = 'http://127.0.0.1:8081/api/lights'

def probe():
    with urlopen(URL, timeout=12) as r:
        data = json.load(r)
    if sorted(d.get('id') for d in data.get('lights', [])) != ['bedroom', 'living-room'] or not data.get('token'):
        raise RuntimeError('Unexpected service on port 8081')
    if data.get("screenBrightness") != 1 or data.get("standbyVersion") != 3:
        raise RuntimeError("Screen brightness update requires server restart")
    return data

def main():
    RUNTIME.mkdir(mode=0o700, exist_ok=True)
    try:
        data = probe()
    except Exception:
        pidfile = RUNTIME/'server.pid'
        if pidfile.exists():
            try:
                pid = int(pidfile.read_text())
                argv = Path('/proc/%d/cmdline' % pid).read_bytes().split(b'\0')
                if str(BASE/'backend/server.py').encode() not in argv:
                    raise RuntimeError('PID does not identify our server')
                os.kill(pid, signal.SIGTERM)
                for _ in range(30):
                    if not Path('/proc/%d' % pid).exists():
                        break
                    time.sleep(0.1)
                else:
                    raise RuntimeError('Old server did not stop')
            except (FileNotFoundError, ProcessLookupError):
                pass
        with open(RUNTIME / 'server.log', 'wb') as log:
            process = subprocess.Popen([sys.executable, str(BASE/'backend/server.py'),
                '--bind','127.0.0.1','--port','8081',
                '--export',str(BASE/'private/wiz-export.json'),
                '--cache',str(BASE/'private/discovery.json')],
                stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                start_new_session=True, close_fds=True)
        (RUNTIME/'server.pid').write_text(str(process.pid))
        for attempt in range(20):
            time.sleep(1)
            if process.poll() is not None:
                raise RuntimeError('Server exited; check server.log')
            try:
                data = probe()
                break
            except Exception:
                continue
        else:
            process.terminate()
            raise RuntimeError('Server did not become ready')
    # Status only: never write the command token or WiZ signing key to logs.
    (BASE/'last-start.json').write_text(json.dumps({'time':time.time(), 'lights':data['lights']},indent=2))
    print('Local server ready; available lights:',sum(bool(d['available']) for d in data['lights']))

if __name__ == '__main__':
    main()
