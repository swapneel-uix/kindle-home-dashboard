from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import json, argparse
lights=[dict(id='bedroom',name='Bedroom',icon='lamp',available=True,on=True,brightness=70),dict(id='living-room',name='Living Room Lamp',icon='lamp',available=True,on=False,brightness=40)]
parser = argparse.ArgumentParser()
parser.add_argument('--lights', nargs='+', metavar='NAME')
names = parser.parse_args().lights
if names:
    lights = [dict(lights[i % 2], id='light-%d' % (i+1), name=name)
              for i, name in enumerate(names)]
level=12
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def reply(self,obj):
  data=json.dumps(obj).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
 def do_GET(self):
  if self.path=='/api/lights':return self.reply(dict(lights=lights,battery=76,token='preview-only'))
  if self.path=='/api/device':return self.reply(dict(frontlight=level,token='preview-only'))
  return super().do_GET()
 def do_POST(self):
  global level
  b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  if self.path=='/api/device':level=b['level'];return self.reply(dict(frontlight=level))
  for light in lights:
   if b.get('action')=='all':light['on']=b['on']
   elif light['id']==b.get('id'):
    if b['action']=='power':light['on']=b['on']
    elif b['action']=='brightness':light.update(brightness=b['level'],on=True)
  self.reply(dict(lights=lights,battery=76))
root=Path(__file__).resolve().parents[1] / 'dashboard'
print('Simulated dashboard: http://localhost:8082/?kindleFullScreen=1',flush=True)
ThreadingHTTPServer(('127.0.0.1',8082),partial(Handler,directory=str(root))).serve_forever()
