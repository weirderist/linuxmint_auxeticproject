"""shell_fold --resume continues the SAME relaxation (S10 22 Dec): a 4 x 4 jersey with bound edges relaxed for 8 rounds in one go, and for 4 rounds + a resume to 8, must follow the same energies.
Before, the checkpoint left out where the touching yarns had stuck by friction, so every contact let go at the resume. Also relax_state.own_move: a rigid spin is no shape change. Real solver, tiny piece.
Run: python tests/test_fold_resume_memory.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SF = os.path.join(ROOT, 'scripts', 'shell_derived_target', 'shell_fold.py'); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import relax_state as rs
rng = np.random.default_rng(0); P = rng.standard_normal((200, 3))*[5, 5, 1]; t = 0.3; Q = np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])
assert rs.own_move(P @ Q.T + [3, -2, 1], P) < 1e-12 and np.abs(P @ Q.T + [3, -2, 1] - P).max() > 1          # spin and drift only
P2 = P.copy(); P2[7, 2] += 0.5; assert abs(rs.own_move(P2 @ Q.T, P) - 0.5) < 0.03          # one vertex really moved
NX = NY = 4; SUB = 2; CPI, WPI = 22.0, 16.0; W, C = 25.4/WPI, 25.4/CPI; ii, jj = np.meshgrid(np.arange(NX*SUB + 1), np.arange(NY*SUB + 1)); x = ii*W/SUB; y = jj*C/SUB; X = np.stack([x, y, 0.03*np.sin(x)*np.cos(y)], -1)
def fold(out, outer, *more):
    r = subprocess.run([sys.executable, SF, '--run', sr, '--out', out, '--linear-path', '--ignore-busy', '--ne', '10', '--no-guide', '--outer', str(outer), '--settle-rounds', '400', '--maxiter', '40', '--sides', '4', '--contact-outer', 'auto', '--corotate',
        '--gain', '0', '--ref-scale', '0', '--edges', 'bound', '--solver', 'pn', '--corot-blend', '1e-9,1e-2', *more], capture_output=True, text=True)
    assert r.returncode in (0, 2) and 'fold done' in r.stdout, r.stdout[-1500:] + r.stderr[-1500:]
    with np.load(os.path.join(out, 'fold_checkpoint.npz')) as z: return [e['E'] for e in json.loads(str(z['elog']))], r.stdout, len(z['fa_ij']) if 'fa_ij' in z.files else 0
with tempfile.TemporaryDirectory() as b:
    sr = os.path.join(b, 'shellrun'); os.makedirs(sr); json.dump(dict(synthetic=True), open(os.path.join(sr, 'metrics.json'), 'w')); np.savez(os.path.join(sr, 'shell.npz'), X=X, W=W, C=C, sub=SUB, nx=NX, ny=NY)
    json.dump(dict(kappa_scale=1.0, h_scale=1.0, nu=0.4, sub=SUB, steps=15, iter=10, seed=0, bending='plate', solver='lbfgs', ne=10.0, matrix=[[1, 1], [1, 1]], cpi=CPI, wpi=WPI, tiles=2), open(os.path.join(sr, 'settings.json'), 'w'))
    EA, _, na = fold(os.path.join(b, 'A'), 8); B = os.path.join(b, 'B'); E1, _, nb = fold(B, 4); assert na > 0 and nb > 0 and len(E1) == 4, (na, nb, len(E1))
    ck = os.path.join(B, 'fold_checkpoint.npz')
    with np.load(ck) as z: d = {k: z[k] for k in z.files}
    d['phase'] = np.array('final'); np.savez(ck, **d); sf = os.path.join(B, 'fold_source.json'); s = json.load(open(sf)); s['args']['outer'] = 8; json.dump(s, open(sf, 'w'))          # as a continuation is made (kaggle-runs skill)
    import shutil; N = os.path.join(b, 'N'); shutil.copytree(B, N); np.savez(os.path.join(N, 'fold_checkpoint.npz'), **{k: v for k, v in d.items() if not k.startswith('fa_')})          # N = a checkpoint as written before the fix
    EB, log, _ = fold(B, 8, '--resume'); assert 'friction memory of %d contacts restored' % nb in log, log[:1500]
    EN, log, _ = fold(N, 8, '--resume'); assert 'holds no friction memory' in log
    e = lambda E: float(np.abs(np.array(E)/np.array(EA) - 1)[4:].max()); print('largest relative difference to the uninterrupted run: with the memory %.2g, without %.2g' % (e(EB), e(EN)))
    assert len(EB) == 8 and e(EB) < 5e-6 and e(EN) > 20*e(EB)
print('ALL OK')
