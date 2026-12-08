"""yarn_kaggle.cancel (2026-12-07, task 74): deletes a live kernel and records 'cancelled'; leaves finished runs alone. Kaggle CLI mocked. Run: python tests/test_yarn_kaggle_cancel.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'kaggle'))
import yarn_kaggle as yk

calls = []
yk.kc.run = lambda args, **k: (calls.append(args), (0, 'deleted'))[1]
with tempfile.TemporaryDirectory() as d:
    rec = dict(user='u', slug='s-k', state='running'); json.dump(rec, open(os.path.join(d, 'kaggle.json'), 'w'))
    assert yk.cancel(d, log=lambda *a: None) and calls[-1] == ['kernels', 'delete', 'u/s-k', '-y'], calls
    assert json.load(open(os.path.join(d, 'kaggle.json')))['state'] == 'cancelled'
    n = len(calls); assert not yk.cancel(d, log=lambda *a: None) and len(calls) == n          # already cancelled: no second delete
    json.dump(dict(rec, state='fetched'), open(os.path.join(d, 'kaggle.json'), 'w'))
    assert not yk.cancel(d, log=lambda *a: None) and len(calls) == n                          # a finished run is never deleted
    json.dump(dict(rec, state='running'), open(os.path.join(d, 'kaggle.json'), 'w'))
    yk.kc.run = lambda args, **k: (1, 'ConnectionError: read timed out')
    st, _ = yk.status(d); assert st.startswith('unknown') and json.load(open(os.path.join(d, 'kaggle.json')))['state'] == 'running', st   # a failed check never marks the kernel as failed
print('ALL OK')
