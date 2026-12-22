#!/usr/bin/env python3
"""Local WiZ bridge. Standard library only; secrets are never served over HTTP."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import hashlib
import hmac
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
import socket
import subprocess
import threading
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]

def compact(value):
    return json.dumps(value, separators=(',', ':')).encode()

def normalize(mac):
    return mac.lower().replace(':', '').replace('-', '')

_battery_value = None
_battery_checked = 0

def battery_percentage():
    global _battery_value, _battery_checked
    if time.monotonic() - _battery_checked < 60 and _battery_checked:
        return _battery_value
    _battery_checked = time.monotonic()
    try:
        result = subprocess.run(['/usr/bin/lipc-get-prop', '-i', 'com.lab126.powerd', 'battLevel'],
                                capture_output=True, text=True, timeout=2, check=True)
        value = int(result.stdout.strip())
        _battery_value = value if 0 <= value <= 100 else None
    except (OSError, ValueError, subprocess.SubprocessError):
        _battery_value = None
    return _battery_value

class ScreenLight:
    def __init__(self):
        self.lock = threading.Lock()

    def read(self):
        try:
            result = subprocess.run(['/usr/bin/lipc-get-prop', '-i', 'com.lab126.powerd', 'flIntensity'],
                                    capture_output=True, text=True, timeout=2, check=True)
            level = int(result.stdout.strip())
            return level if 0 <= level <= 24 else None
        except (OSError, ValueError, subprocess.SubprocessError):
            return None

    def set(self, level):
        if type(level) is not int or not 0 <= level <= 24:
            raise ValueError('Invalid screen brightness')
        try:
            subprocess.run(['/usr/bin/lipc-set-prop', '-i', 'com.lab126.powerd', 'flIntensity', str(level)],
                           capture_output=True, timeout=3, check=True)
        except (OSError, subprocess.SubprocessError) as exc:
            raise OSError('Screen light unavailable') from exc
        actual = self.read()
        if actual != level:
            raise OSError('Screen brightness could not be confirmed')
        return actual

class Bridge:
    def __init__(self, export, cache):
        data = json.loads(Path(export).read_text())
        self.key = bytes.fromhex(data['udp_signing_key'])
        self.cache = Path(cache)
        self.addresses = json.loads(self.cache.read_text()) if self.cache.exists() else {}
        self.devices = []
        # Keep the approved dashboard order and labels; identify by exported name.
        for ident, label, term in [('bedroom', 'Bedroom', 'bedroom'), ('living-room', 'Living Room Lamp', 'living')]:
            matches = [d for d in data['devices'] if term in d['name'].lower()]
            if len(matches) != 1:
                raise ValueError('Expected exactly one ' + term + ' light in the export')
            self.devices.append(dict(id=ident, name=label, icon='lamp', mac=normalize(matches[0]['mac_address'])))
        self.lock = threading.Lock()
        self.last_discovery = 0

    def discover(self):
        self.last_discovery = time.monotonic()
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.bind(('', 0)); sock.settimeout(.3)
            message = compact({'method': 'registration', 'params': {'phoneMac': 'AAAAAAAAAAAA', 'register': False, 'phoneIp': '1.2.3.4', 'id': '1'}})
            for _ in range(2):
                sock.sendto(message, ('255.255.255.255', 38899))
                until = time.monotonic() + 1
                while time.monotonic() < until:
                    try:
                        payload, address = sock.recvfrom(8192)
                        mac = json.loads(payload).get('result', {}).get('mac')
                        if mac and normalize(mac) in [d['mac'] for d in self.devices]:
                            self.addresses[normalize(mac)] = address[0]
                    except (socket.timeout, ValueError):
                        pass
        self.cache.write_text(json.dumps(self.addresses))
        self.cache.chmod(0o600)

    def rpc(self, device, method, params=None):
        ip = self.addresses.get(device['mac'])
        if not ip:
            raise OSError('Light not discovered')
        params = dict(params or {})
        params['sigTs'] = int(time.time())
        signature = base64.b64encode(hmac.new(self.key, compact(params), hashlib.sha256).digest()).decode()
        message = compact({'method': method, 'env': 'pro', 'params': params, 'hmac': signature})
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect((ip, 38899)); sock.settimeout(1)
            for _ in range(2):
                sock.send(message)
                until = time.monotonic() + 1
                while time.monotonic() < until:
                    try:
                        response = json.loads(sock.recv(8192))
                        if response.get('method') != method:
                            continue
                        if response.get('error'):
                            raise OSError('Light rejected local request')
                        result = response.get('result', {})
                        if result.get('success') is False:
                            raise OSError('Light rejected command')
                        return result
                    except (socket.timeout, ValueError):
                        break
        raise OSError('Light did not respond')

    def read(self, device):
        result = {k: device[k] for k in ('id', 'name', 'icon')}
        try:
            pilot = self.rpc(device, 'getPilot')
            if not isinstance(pilot.get('state'), bool):
                raise OSError('Missing light state')
            brightness = pilot.get('dimming')
            result.update(available=True, on=pilot['state'], brightness=brightness if isinstance(brightness, (int, float)) else None)
        except OSError:
            result.update(available=False, on=None, brightness=None)
        return result

    def states(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            states = list(pool.map(self.read, self.devices))
        if any(not d['available'] for d in states) and time.monotonic() - self.last_discovery > 60:
            self.discover()
            with ThreadPoolExecutor(max_workers=2) as pool:
                states = list(pool.map(self.read, self.devices))
        return states

    def act(self, body):
        action = body.get('action')
        if action not in ('power', 'adjust', 'all', 'brightness'):
            raise ValueError('Unknown action')
        if action in ('power', 'all') and type(body.get('on')) is not bool:
            raise ValueError('on must be a boolean')
        if action == 'adjust' and (type(body.get('delta')) is not int or body['delta'] not in (-10, 10)):
            raise ValueError('delta must be -10 or 10')
        if action == 'brightness' and (type(body.get('level')) is not int or not 10 <= body['level'] <= 100):
            raise ValueError('Brightness must be 10 to 100')
        targets = self.devices if action == 'all' else [d for d in self.devices if d['id'] == body.get('id')]
        if not targets:
            raise ValueError('Unknown light')
        errors = []
        def command(d):
            try:
                if action == 'brightness':
                    params = {'state': True, 'dimming': body['level']}
                elif action == 'adjust':
                    pilot = self.rpc(d, 'getPilot')
                    if not isinstance(pilot.get('dimming'), (int, float)):
                        raise OSError('Brightness unavailable')
                    params = {'state': True, 'dimming': max(10, min(100, int(pilot['dimming']) + body['delta']))}
                else:
                    params = {'state': body['on']}
                self.rpc(d, 'setPilot', params)
            except OSError:
                return d['name'] + ': command failed'
        with ThreadPoolExecutor(max_workers=2) as pool:
            errors = [e for e in pool.map(command, targets) if e]
        time.sleep(.25)
        states = self.states()
        for state in states:
            if state['id'] in [d['id'] for d in targets] and not state['available']:
                errors.append(state['name'] + ': state could not be verified')
            elif action in ('power', 'all') and state['id'] in [d['id'] for d in targets] and state['on'] != body['on']:
                errors.append(state['name'] + ': requested power state not confirmed')
            elif action == 'brightness' and state['id'] in [d['id'] for d in targets] and state['brightness'] != body['level']:
                errors.append(state['name'] + ': brightness not confirmed')
        return {'lights': states, 'error': '; '.join(errors) or None}

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def json_response(self, payload, status=200):
        data = compact(payload)
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers(); self.wfile.write(data)

    def trusted_host(self):
        host = self.headers.get('Host', '')
        return host in self.server.allowed_hosts

    def do_GET(self):
        if not self.trusted_host():
            return self.json_response({'error': 'Unrecognized host'}, 403)
        path = urlsplit(self.path).path
        if path == '/api/device':
            with self.server.screen.lock:
                return self.json_response({'frontlight': self.server.screen.read(), 'token': self.server.token})
        if path == '/api/lights':
            try:
                with self.server.bridge.lock:
                    return self.json_response({'lights': self.server.bridge.states(), 'token': self.server.token, 'battery': battery_percentage(), 'batteryIndicator': 1, 'brightnessSlider': 1, 'screenBrightness': 1, 'standbyVersion': 3})
            except OSError:
                return self.json_response({'error': 'Local network unavailable'}, 503)
        # Explicit allowlist prevents serving backend, exports or directory listings.
        if path not in ('/', '/index.html', '/style.css', '/app.js', '/live-controller.js', '/clock.js', '/standby.js', '/fonts/DMSans-Regular.ttf', '/fonts/DMSans-Medium.ttf', '/fonts/DMSans-Bold.ttf', '/fonts/OFL.txt', '/fonts/Satoshi-Regular.ttf', '/fonts/Satoshi-Medium.ttf', '/fonts/Satoshi-Bold.ttf', '/fonts/Satoshi-FFL.txt'):
            return self.send_error(404)
        return super().do_GET()

    def do_POST(self):
        if not self.trusted_host() or self.headers.get('X-Controller-Token') != self.server.token:
            return self.json_response({'error': 'Refresh the dashboard to reconnect'}, 403)
        origin = self.headers.get('Origin')
        if origin and origin != 'http://' + self.headers.get('Host', ''):
            return self.json_response({'error': 'Origin rejected'}, 403)
        if urlsplit(self.path).path not in ('/api/action', '/api/device'):
            return self.send_error(404)
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 1024:
                raise ValueError('Invalid request size')
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError('Expected object')
            if urlsplit(self.path).path == '/api/device':
                if body.get('action') == 'refresh':
                    try:
                        subprocess.run(['/usr/bin/eips', '-f', ''], check=True, timeout=3,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    except (OSError, subprocess.SubprocessError):
                        return self.json_response({'error': 'Display refresh failed'}, 503)
                    return self.json_response({'refreshed': True})
                if body.get('action') != 'frontlight':
                    raise ValueError('Invalid device action')
                with self.server.screen.lock:
                    level = self.server.screen.set(body.get('level'))
                return self.json_response({'frontlight': level})
            with self.server.bridge.lock:
                response = self.server.bridge.act(body)
            self.json_response(response)
        except (ValueError, TypeError):
            self.json_response({'error': 'Invalid command'}, 400)
        except OSError:
            self.json_response({'error': 'Local network unavailable'}, 503)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--export', required=True)
    parser.add_argument('--cache', required=True)
    parser.add_argument('--port', type=int, default=8080)
    parser.add_argument('--bind', default='127.0.0.1', help='Listen address; use 127.0.0.1 on Kindle')
    args = parser.parse_args()
    bridge = Bridge(args.export, args.cache)
    ips = {'127.0.0.1', 'localhost'}
    for ip in bridge.addresses.values():
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect((ip, 38899)); ips.add(sock.getsockname()[0])
    server = ThreadingHTTPServer((args.bind, args.port), partial(Handler, directory=str(ROOT / 'dashboard')))
    server.bridge = bridge
    server.screen = ScreenLight()
    server.token = secrets.token_urlsafe(32)
    server.allowed_hosts = {ip + ':' + str(args.port) for ip in ips}
    print('WiZ dashboard ready on port', args.port, flush=True)
    server.serve_forever()

if __name__ == '__main__':
    main()
