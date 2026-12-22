"""webui build (S10b 22 Dec): with automatic repeats every pattern becomes a piece of at least 12 x 12 stitches, whole repeats in both directions; a typed number is used as before.
Run: python tests/test_auto_repeats.py"""
import os, sys, tempfile, types
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / 'webui'); sys.path.insert(0, '.')
import main as M
from fastapi.testclient import TestClient
got = []
class P:
    returncode = 0
    def __init__(self, cmd, **k): got.append(cmd)
    def wait(self): return 0
    def poll(self): return 0
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    M.RESULTS = Path(t); M.subprocess = types.SimpleNamespace(**{**vars(M.subprocess), 'Popen': P}); M._build_watch = lambda *a: None; c = TestClient(M.app)
    def built(**b):
        M.BUILD.update(proc=None, done=None); r = c.post('/api/build', json=dict(dict(name='x', cpi=22, wpi=16), **b)); assert r.status_code == 200, r.text
        a = got[-1]; return [x.split() for x in a[a.index('--matrix') + 1].split('/')], a[a.index('--tiles') + 1]
    m, n = built(matrix='1 2 2 2 1/1 2 1 1 2'); assert n == '1' and len(m) == 12 and all(len(r) == 15 for r in m) and m[2] == m[0] and m[0][5:10] == list('12221'), (len(m), m[0], n)
    m, n = built(matrix='1 2/2 1', tiles=3); assert n == '1' and m == [['1', '2']*3, ['2', '1']*3]*3          # typed repeats too become one matrix
    m, n = built(matrix='1', tiles=12); assert n == '1' and len(m) == 12 == len(m[0])          # was built, then refused by Simulate (at most 8 tiles), without a clearance check
    for b in (dict(matrix='1 2', cpi=100), dict(matrix='1 2', cpi=3), dict(matrix=' '.join(['1']*61)), dict(matrix='1 2', cpi=0)):          # refused before the build, in plain words
        M.BUILD.update(proc=None, done=None); r = c.post('/api/build', json=dict(dict(name='x', cpi=22, wpi=16), **b)); assert r.status_code == 422 and isinstance(r.json()['detail'], str), (b, r.text)
    m, n = built(matrix='/'.join(['1 2 ' * 7] * 13)); assert len(m) == 13 and len(m[0]) == 14 and n == '1'          # already large enough: unchanged
print('ALL OK')
