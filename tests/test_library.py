"""The library of the page (webui/library.json, K 24 Dec 2026): one example per pattern, models built here since then, everything with ?all=1; nothing is deleted. Run: venv/Scripts/python tests/test_library.py"""
import json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'webui'))
import main
from fastapi.testclient import TestClient
c = TestClient(main.app); bad = []
def check(what, ok): print(('PASS ' if ok else 'FAIL ') + what); ok or bad.append(what)
real = json.loads((ROOT / 'webui' / 'library.json').read_text(encoding='utf8')); titles = [f['title'] for f in real['fabrics']]
check('library file: titles are unique, every fabric names a run', len(set(titles)) == len(titles) and all(f['runs'] for f in real['fabrics']))
with tempfile.TemporaryDirectory() as t:
    t = Path(t); meta = json.dumps(dict(matrix=[[1]], structure={}, info=[]))
    for n in ('t-a-1', 't-a-2', 't-b-1', 't-trial-9', '20261223-101010', '20261224-101010-mine'): (t / n).mkdir(); (t / n / 'meta.json').write_text(meta)
    for n in ('t-a-2', 't-b-1', 't-trial-9'): (t / n / 'relaxed_axis.csv').write_text('course,x,y,z\n0,0,0,0\n')
    main.RESULTS, main.LIBRARY = t, t / 'library.json'; ids = lambda q='': [r['id'] for r in c.get('/api/results' + q).json()]
    check('without the file everything is listed', len(ids()) == 6)
    main.LIBRARY.write_text(json.dumps(dict(own_since='20261224', fabrics=[dict(title='B', runs=['t-b-1']), dict(title='A', runs=['t-a-1', 't-a-2']), dict(title='C', runs=['t-missing'])])))
    rows = c.get('/api/results').json(); lib = {r['id']: (r['library'], r['title']) for r in rows if r['library'] is not None}
    check('one run per pattern, the first one that is relaxed, in the order of the file; missing ones are left out', lib == {'t-b-1': (0, 'B'), 't-a-2': (1, 'A')})
    check('beside it only the models built since own_since', sorted(r['id'] for r in rows if r['library'] is None) == ['20261224-101010-mine'])
    check('?all=1 lists every folder, and all folders are still there', len(ids('?all=1')) == 6 and len(list(t.glob('*/meta.json'))) == 6)
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(bool(bad))
