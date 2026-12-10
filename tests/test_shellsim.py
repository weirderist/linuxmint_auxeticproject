#!/usr/bin/env python3
"""Tests of 2026-11-28: single shell runs from the Simulator page (webui/shellsim.py), the shell2 settings they use, the viewer route, the rules in two formats (shell_rules_model.py,
shell_rules.py --originals-only) and the compressed mesh download. No solver: shell_run.py runs in its stub mode (SHELL_RUN_STUB=1). Temporary folders only.
Run from the repository root: python tests/test_shellsim.py"""
import gzip, json, os, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix='shellsim_')
os.environ.update(AUX_SHELLSIM_DIR=os.path.join(TMP, 'sims'), SHELL_RUN_STUB='1', SHELL_RUNS_DIR=os.path.join(TMP, 'shell_runs'), CAMPAIGN_DIR=os.path.join(TMP, 'campaigns'), AUX_AUTORESUME='0')
os.makedirs(os.environ['CAMPAIGN_DIR'])
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs; sys.path.insert(0, os.path.join(ROOT, 'webui'))
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)

from fastapi import FastAPI
from fastapi.testclient import TestClient
import campaign_api as api, shellsim
app = FastAPI(); api.setup(app, lambda: False); shellsim.setup(app, api, lambda: False); cl = TestClient(app)

M = '1 1 2 2/1 1 2 2/2 2 1 1/2 2 1 1'
check('empty list at first', cl.get('/api/shellsim').json() == [])
for body, why in ((dict(name='x', matrix='1 3/1 1', cpi=22, wpi=16, tiles=2), 'digit 3'), (dict(name='x', matrix='1 1/1', cpi=22, wpi=16, tiles=2), 'ragged rows'),
                  (dict(name='', matrix=M, cpi=22, wpi=16), 'no name'), (dict(name='x', matrix=M, cpi=2, wpi=16), 'CPI out of range')):
    r = cl.post('/api/shellsim', json=body)
    check('refused: %s (422)' % why, r.status_code == 422, r.text[:80])
big = '/'.join([' '.join(['1'] * 40)] * 40)
r = cl.post('/api/shellsim', json=dict(name='big', matrix=big, cpi=22, wpi=16, tiles=2)); check('refused: more than 3600 stitches after tiling', r.status_code == 422 and '3600' in r.text, r.text[:90])
r = cl.post('/api/shellsim', json=dict(name='blocks', matrix=M, cpi=22, wpi=16, tiles=2)); j = r.json(); rid = j.get('id')
check('started: id from date and time, stitch count', r.status_code == 200 and shellsim.ID_RE.match(rid or '') and j['stitches'] == 64, r.text[:120])
pol = json.load(open(os.path.join(ROOT, 'campaigns', 'shell2_policy.json')))
s = json.load(open(os.path.join(TMP, 'sims', rid, 'settings.json')))
check('settings = the shell2 essential settings + the pattern, CPI, WPI, tiles', all(s[k] == v for k, v in pol['essential'].items()) and s['cpi'] == 22 and s['tiles'] == 2 and s['matrix'][0] == [1, 1, 2, 2] and s['ne'] == 12)
r2 = cl.post('/api/shellsim', json=dict(name='second', matrix=M, cpi=22, wpi=16, tiles=2))
check('a second run while one is running is refused (409) or the first already finished', r2.status_code == 409 or cl.get('/api/shellsim/' + rid).json()['state'] == 'done', r2.text[:80])
for _ in range(120):
    d = cl.get('/api/shellsim/' + rid).json()
    if d['state'] != 'running': break
    time.sleep(0.5)
check('the stub run finishes: state done, metrics, log', d['state'] == 'done' and d['metrics'].get('plan_x') and d['log_tail'], str(d.get('state')) + ' ' + str(d.get('log_tail', [])[-2:]))
check('mesh served (KMSH)', cl.get('/api/shellsim/%s/mesh' % rid).content[:4] == b'KMSH')
c = cl.get('/api/shellsim/%s/colors?field=area_strain&clip=98' % rid); lg = json.loads(c.headers.get('X-Legend') or '{}')
check('strain colours and legend served', c.status_code == 200 and len(c.content) % 3 == 0 and lg.get('field') == 'area_strain')
check('list shows the run with its name and state', [x['name'] for x in cl.get('/api/shellsim').json()] [-1:] == ['blocks'] or any(x['name'] == 'blocks' and x['state'] == 'done' for x in cl.get('/api/shellsim').json()))
check('bad ids are 404', cl.get('/api/shellsim/..%2F..').status_code in (404, 422) and cl.get('/api/shellsim/20260101-000000').status_code == 404)
check('cancel of a finished run is refused (409)', cl.post('/api/shellsim/%s/cancel' % rid).status_code == 409)
for _ in range(120):          # one shell run at a time: posting while the second is still running gave 409 and then KeyError 'id'
    if not any(x['state'] == 'running' for x in cl.get('/api/shellsim').json()): break
    time.sleep(0.5)
r_del = cl.post('/api/shellsim', json=dict(name='to delete', matrix=M, cpi=22, wpi=16, tiles=2)).json()['id']
for _ in range(120):
    if cl.get('/api/shellsim/' + r_del).json()['state'] != 'running': break
    time.sleep(0.5)
dr = cl.delete('/api/shellsim/' + r_del)
check('delete (trash can): a finished run folder is removed and leaves the list; bad or unknown ids are 404; the other runs stay',
      dr.status_code == 200 and not os.path.exists(os.path.join(TMP, 'sims', r_del)) and r_del not in [x['id'] for x in cl.get('/api/shellsim').json()]
      and cl.delete('/api/shellsim/20260101-000000').status_code == 404 and cl.delete('/api/shellsim/..%2F..').status_code in (404, 405, 422) and os.path.isdir(os.path.join(TMP, 'sims', rid)), dr.text[:100])
check('the Simulator list has a trash can for shell runs that calls DELETE /api/shellsim/<id>', "Delete this shell run" in open(os.path.join(ROOT, 'webui', 'index.html'), encoding='utf8').read())

# ---- the pages: simulator dialog and viewer know the shell runs
idx = open(os.path.join(ROOT, 'webui', 'index.html'), encoding='utf8').read(); sv = open(os.path.join(ROOT, 'webui', 'shellview.js'), encoding='utf8').read()
check('New dialog has Yarn mesh / Shell and posts to /api/shellsim; the list shows shell runs', 'id="nKShell"' in idx and "'/api/shellsim'" in idx and 'renderShells' in idx)
check('shell viewer opens ?sim=<id> from /api/shellsim and waits for a running one', "P.get('sim')" in sv and "'/api/shellsim/'" in sv and 'waitSim' in sv)
check('legend end words sit on their own row (same place on both sides)', 'lg-ends' in sv)

# both mesh readers: no line comment in front of code on the same line (2026-11-28: a comment swallowed "let got = 0, out = ..." -> "out is not defined" in the viewer)
for fn in ('index.html', 'viewer_core.js'):
    src = open(os.path.join(ROOT, 'webui', fn), encoding='utf8').read(); ln = next(l for l in src.splitlines() if "resp.headers.get('X-Raw-Length')" in l)
    check('%s: the mesh reader declares got and out as code, not inside a comment' % fn, 'let got = 0, out =' in ln and '//' not in ln.split('let got')[0])

# ---- rules in two formats
import shell_rules_model as srm, shell_features as sf
import numpy as np
rng = np.random.default_rng(0); rows = []
for i in range(140):
    Mx = rng.integers(1, 3, size=(6, 6)).tolist(); f = sf.features(Mx, 2, 22, 16)
    rows.append(dict(features=f, targets=dict(thickness_rel=0.2 + 0.5 * f['knit_fraction'] + 0.01 * rng.standard_normal(), shrink_x=-0.3, shrink_y=None, fold_turn_x_rad=None, fold_turn_y_rad=None, wave_amp_rel=None), source='seed:x', control=False))
import shell_rules as sr
res = dict(campaign='t', generated='now', n_finished=140, originals_only=True, label=sr.LABEL, targets=[sr.analyse_target(rows, t, boots=6) for t in sf.TARGETS])
model, md = srm.export(res)
check('model file: schema, only the targets with a rule, intercept + terms with feature means', model['schema'] == srm.SCHEMA and 'thickness_rel' in model['targets'] and 'shrink_y' not in model['targets'] and all('mean' in c for c in model['targets']['thickness_rel']['terms']))
Mx = [[1, 1, 2], [1, 2, 2], [2, 2, 1]]; p = srm.predict(model, Mx, 2, 22, 16)['thickness_rel']; f = sf.features(Mx, 2, 22, 16)
check('predict() recovers the planted rule (0.2 + 0.5 x knit share) within 0.03', abs(p - (0.2 + 0.5 * f['knit_fraction'])) < 0.03, '%.4f vs %.4f' % (p, 0.2 + 0.5 * f['knit_fraction']))
check('readable file: plain names, up/down sentences, R2, the label, GP runs left out', 'share of knit loops' in md and 'Goes **up** with' in md and 'R2 =' in md and 'not confirmed on real fabric' in md and 'GP-chosen runs left out' in md)
d2 = tempfile.mkdtemp(dir=TMP); srm.write(res, d2)
check('write(): rules_model.json loads with load(), rules_readable.md exists', srm.load(os.path.join(d2, 'rules_model.json'))['targets'] and os.path.isfile(os.path.join(d2, 'rules_readable.md')))
src = open(os.path.join(ROOT, 'scripts', 'shell_learning', 'shell_rules.py'), encoding='utf8').read()
check('shell_rules.py: --originals-only leaves out proposer runs and writes both formats', "'--originals-only' in a" in src and "startswith('proposer')" in src and 'srm.write(res, d)' in src)

# ---- compressed mesh download (main.py)
import main
f = os.path.join(TMP, 'm.bin'); open(f, 'wb').write(b'KMSH' + bytes(3 << 20))
from pathlib import Path
main.GZ_CACHE = Path(TMP) / "gz"; g = main._gz_copy(Path(f)); check('mesh gzip copy: unpacks to the same bytes, cached once per version', gzip.open(g).read() == open(f, 'rb').read() and main._gz_copy(Path(f)) == g and str(main.GZ_CACHE) in str(g))
# ---- Run on: Kaggle (tasks 56/58): the Simulate command becomes scripts/kaggle/yarn_kaggle.py run with the same relax_job arguments
from fastapi import HTTPException
mk = lambda **kw: main.SimBody(**kw)          # Simulate = shell run + yarn fold (short_fold), 2026-12-09
c1 = main._fold_cmd(Path('RES'), mk(where='kaggle'), Path('SH'), 12); c0 = main._fold_cmd(Path('RES'), mk(E=600, ref_scale=0.4), Path('SH'), 12)
check('Kaggle: short_fold.py ... --kaggle (the fold runs on a Kaggle GPU with FIRE)', c1[2].endswith('short_fold.py') and c1[-1] == '--kaggle')
fa = c0[c0.index('--fold-args') + 1].split()
check('ThinkPad: short_fold.py into the model folder, the form values as shell_fold arguments', c0[2].endswith('short_fold.py') and '--kaggle' not in c0 and '--in-model' in c0 and fa[fa.index('--E') + 1] == '600.0' and fa[fa.index('--ref-scale') + 1] == '0.4')
check('old saved settings (server / workstation, device) load as ThinkPad', mk(where='server').where == mk(where='workstation', device='gpu', kc_ratio=30).where == 'thinkpad')
import json as _json
rd = Path(TMP) / 'kres'; rd.mkdir(); (rd / 'job_request.json').write_text(_json.dumps(dict(where='kaggle')))
check('queue notice: uploading before kaggle.json exists', main._kaggle_state(rd, True)['state'] == 'uploading')
(rd / 'kaggle.json').write_text(_json.dumps(dict(state='queued', slug='s', user='u')))
check('queue notice: state queued passed to the page', main._kaggle_state(rd, True)['state'] == 'queued')
(rd / 'job_request.json').write_text(_json.dumps(dict(where='server')))
check('queue notice: none for a run that was not on Kaggle', main._kaggle_state(rd, True) is None)
seen = []; real_popen = main.subprocess.Popen
main.subprocess.Popen = lambda cmd, **kw: (seen.append(cmd), type('P', (), {'pid': 0})())[1]
main._launch('x', rd, c1, resume=True); main._launch('x', rd, c0, resume=True); main.subprocess.Popen = real_popen; main.JOBS.pop('x', None)
check('resume: --resume appended (short_fold passes it to the fold, on Kaggle inside the job)', seen[0][-1] == '--resume' and seen[1][-1] == '--resume')
check('the page has the Kaggle notice', 'id="kagState"' in open(os.path.join(ROOT, 'webui', 'index.html'), encoding='utf8').read())
# Z / S (K 2026-12-10): the page sends the twist direction, the fold command carries it, shell_fold records it (no effect: twist drive off, task 65)
fa = main.SimBody(twist_dir='S').fold_args(); check('twist direction: SimBody passes --twist-dir to the fold (default Z)', fa[fa.index('--twist-dir') + 1] == 'S' and main.SimBody().fold_args()[main.SimBody().fold_args().index('--twist-dir') + 1] == 'Z')
try: main.SimBody(twist_dir='X'); bad = True
except Exception: bad = False
check('twist direction: only Z or S accepted', not bad)
ih = open(os.path.join(ROOT, 'webui', 'index.html'), encoding='utf8').read(); sfp = open(os.path.join(ROOT, 'scripts', 'shell_derived_target', 'shell_fold.py'), encoding='utf8').read()
check('twist direction: on the Simulate form, sent as text, recorded by shell_fold', 'id="fTwist"' in ih and "twist_dir: '#fTwist'" in ih and "k === 'twist_dir'" in ih and 'twist_dir=g.twist_dir' in sfp)
kg = open(os.path.join(ROOT, 'scripts', 'kaggle', 'yarn_kaggle.py'), encoding='utf8').read()
fl = kg.split('FETCH_PREFIX = ')[1].splitlines()[0]; il = kg.split('INPUT_FILES = ')[1].splitlines()[0]
check('yarn_kaggle: kernel name differs from its dataset (409 otherwise), fetch never overwrites the built fab_* files, no .env uploaded', "ks = slug + '-k'" in kg and 'fab_' not in fl and '.env' not in il)
check('yarn_kaggle: the knitted-edge ties go up with a push and come back with a fetch (a stretch test of a knitted fold keeps its edges)', "'edge_ties.csv'" in il and "'edge_ties.csv'" in fl)
check('yarn_kaggle: a stretch push uploads the fold summary (stretch_test --contact-law source reads the contact law from it)', "'fold_summary.json'" in il)
# ---- every page script parses (2026-11-28: a misplaced comment twice commented out code: "out is not defined" in the viewer, and the home page boxes never loaded)
import esprima, re as _re
for fn in ('home.html', 'index.html', 'shell.html', 'shellview.html', 'strain.html', 'run.html', 'legacy/campaigns.html'):
    src = open(os.path.join(ROOT, 'webui', fn), encoding='utf8').read()
    for attrs, body in _re.findall(r'<script([^>]*)>(.*?)</script>', src, _re.S):
        if 'src=' in attrs or 'importmap' in attrs or not body.strip(): continue
        try: (esprima.parseModule if 'module' in attrs else esprima.parseScript)(body); ok_ = True; err = ''
        except Exception as e: ok_ = False; err = str(e)[:120]
        check('%s: inline script parses' % fn, ok_, err)
for fn in ('shell.js', 'chartkit.js', 'run.js', 'legacy/campaigns.js'):
    try: esprima.parseScript(open(os.path.join(ROOT, 'webui', fn), encoding='utf8').read()); ok_ = True; err = ''
    except Exception as e: ok_ = False; err = str(e)[:120]
    check('%s parses' % fn, ok_, err)
for fn in ('shellview.js', 'viewer_core.js', 'strain.js'):
    try: esprima.parseModule(open(os.path.join(ROOT, 'webui', fn), encoding='utf8').read()); ok_ = True; err = ''
    except Exception as e: ok_ = False; err = str(e)[:120]
    check('%s parses (module)' % fn, ok_, err)
print('\n' + ('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad))); sys.exit(1 if bad else 0)
