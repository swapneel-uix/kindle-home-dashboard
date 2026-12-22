import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from backend.server import Bridge


class Selection(unittest.TestCase):
    def test_selection_and_group_scope(self):
        for answer, order in [('3', 'C'), ('3,1,4', 'CAD'), ('all', 'ABCD')]:
            with self.subTest(answer=answer), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root/'scripts').mkdir()
                shutil.copy('scripts/configure.py', root/'scripts')
                export = root/'input.json'
                export.write_text(json.dumps(dict(udp_signing_key='aa', devices=[
                    dict(name=name, mac_address='%012x' % i)
                    for i, name in enumerate('ABCD', 1)])))
                subprocess.run([sys.executable, str(root/'scripts/configure.py'), str(export)],
                               input=answer+'\n', text=True, capture_output=True, check=True)
                bridge = Bridge(root/'dist/home-controller/private/wiz-export.json', root/'cache')
                self.assertEqual([d['name'] for d in bridge.devices], list(order))
                with patch.object(bridge, 'rpc', return_value={'state': False}) as rpc:
                    result = bridge.act({'action':'all', 'on':False})
                    self.assertFalse(result['error'])
                    self.assertCountEqual([c.args[0]['name'] for c in rpc.call_args_list
                                           if c.args[1]=='setPilot'], list(order))
