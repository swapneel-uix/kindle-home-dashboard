import importlib.util,threading,json,unittest
from unittest.mock import patch
from functools import partial
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
spec=importlib.util.spec_from_file_location('server','backend/server.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_level_validation(self):
  d=m.ScreenLight()
  with patch.object(m.subprocess,'run') as run:
   for level in (True,-1,25,'12',None,1.5):
    with self.assertRaises(ValueError):d.set(level)
   run.assert_not_called()
 def test_set_and_confirm(self):
  d=m.ScreenLight()
  with patch.object(m.subprocess,'run') as run,patch.object(d,'read',return_value=12):
   self.assertEqual(d.set(12),12);self.assertEqual(run.call_args.args[0][-2:],['flIntensity','12'])
  with patch.object(m.subprocess,'run'),patch.object(d,'read',return_value=8):
   with self.assertRaises(OSError):d.set(12)
 def test_http(self):
  class Screen:
   lock=threading.Lock();level=12
   def read(self):return self.level
   def set(self,level):
    if type(level)is not int or not 0<=level<=24:raise ValueError()
    self.level=level;return level
  srv=m.ThreadingHTTPServer(('127.0.0.1',0),partial(m.Handler,directory=str(Path('dashboard').resolve())))
  srv.screen=Screen();srv.token='test';port=srv.server_port;srv.allowed_hosts={'127.0.0.1:'+str(port)}
  t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
  url='http://127.0.0.1:'+str(port)
  try:
   self.assertEqual(json.load(urlopen(url+'/api/device'))['frontlight'],12)
   for token,status,level in [('wrong',403,8),('test',400,99),('test',200,18)]:
    req=Request(url+'/api/device',data=json.dumps({'action':'frontlight','level':level}).encode(),headers={'X-Controller-Token':token,'Content-Type':'application/json'})
    try:
     with urlopen(req) as response:self.assertEqual(response.status,status);self.assertEqual(json.load(response)['frontlight'],level)
    except HTTPError as e:self.assertEqual(e.code,status)
   self.assertEqual(srv.screen.level,18)
  finally:srv.shutdown();srv.server_close()
if __name__ == '__main__': unittest.main()
