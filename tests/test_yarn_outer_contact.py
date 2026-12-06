"""relax_solver two-phase contact (Sperl et al. 2022, Sec. 6.3): effective_radius of a known geometry, the soft outer phase acts only between 2R and 2 r_out, it is part of the
contact energy (not stretch / bend), off leaves the energy unchanged, and a relaxation with it pushes two crossing yarns out to about 2 r_out. Needs JAX. Run from the repository root:
python tests/test_yarn_outer_contact.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import relax_state as rs, relax_solver as sv
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

R, E, n = 0.1, 100.0, 41
EA = E*np.pi*R**2; kc = 30*EA/R
s = np.linspace(-2.0, 2.0, n)

# effective radius: two parallel yarns 2.6 R apart -> r_est = 1.3 R
A = np.c_[s, np.zeros(n), np.zeros(n)]; B = np.c_[s, np.zeros(n), np.full(n, 0.26)]
r = sv.effective_radius([A, B], R)
check('effective radius of parallel yarns 2.6 R apart is 1.3 R', abs(r/R - 1.3) < 1e-6, r/R)
check('effective radius is never below R', sv.effective_radius([A, A + [0, 0, 0.1]], R) >= R)

def sim_at(h):
    X1 = np.c_[s, np.zeros(n), np.zeros(n)]; X2 = np.c_[np.zeros(n), s, np.full(n, h)]
    yarns = [rs.Yarn(k, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None) for k, X in enumerate((X1, X2))]
    return rs.Sim('.', R, yarns, rs.Params(mu=0.0, EA=EA, EI=E*np.pi*R**4/4, GJ=0.0, k_contact=kc))

sv.set_outer(None, None); off = sv.energy_parts(sim_at(0.24), kc, E)
F = 0.01*EA; k_out = sv.outer_stiffness(F, R, 1.3*R); sv.set_outer(1.3*R, k_out)          # a fully pressed crossing pushes with F
on = sv.energy_parts(sim_at(0.24), kc, E); far = sv.energy_parts(sim_at(0.27), kc, E)
check('off: no contact energy at 2.4 R (outside the stiff phase)', abs(off['contact']) < 1e-15, off['contact'])
check('on: soft contact energy at 2.4 R (inside 2 r_out = 2.6 R)', on['contact'] > 0, on['contact'])
check('on: nothing beyond 2 r_out', abs(far['contact']) < 1e-15, far['contact'])
check('soft phase is not counted as stretch or bending', abs(on['stretch']) < 1e-15 and abs(on['bend']) < 1e-12, (on['stretch'], on['bend']))
# calibration: the summed push of a perpendicular crossing at D = 2R is F (vertex spacing ds; the sum is a quadrature of the integral), and it does not grow when the yarns are resampled finer
def push(nn):
    ss = np.linspace(-2.0, 2.0, nn); X1 = np.c_[ss, np.zeros(nn), np.zeros(nn)]; X2 = np.c_[np.zeros(nn), ss, np.full(nn, 2*R)]
    yy = [rs.Yarn(k, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(nn - 1), np.zeros(nn, bool), None) for k, X in enumerate((X1, X2))]
    sm = rs.Sim('.', R, yy, rs.Params(mu=0.0, EA=EA, EI=E*np.pi*R**4/4, GJ=0.0, k_contact=kc)); off_, seg, tri, l0, lbar = sv.pack(sm); pairs, pm, _ = sv.near_pairs(sm, off_)
    x = np.vstack([X1, X2]).ravel(); args = (l0, seg, tri, lbar, sv.baseline_curvature(sm, tri), pairs, pm, EA, 0.0, kc, 2*R, *sv.shell_args(sm), None, 0.0, 0.0, None)
    g = np.asarray(sv._vg(x, *args)[1]).reshape(-1, 3); return float(g[nn:, 2].sum())          # dE/dz of the upper yarn = minus its push
p41, p161 = push(41), push(161)
check('a fully pressed crossing pushes with F (vertex spacing R)', abs(-p41/F - 1) < 0.15, -p41/F)
check('... and still with F at 4 x finer vertices (no growth with the pair count)', abs(-p161/F - 1) < 0.05, -p161/F)
fs = sim_at(0.24); x0 = np.vstack([y.X for y in fs.yarns]).ravel(); fs.params.mu = 0.5; w = sv.vertex_weights(fs)
pr = np.array([[n//2, n + n//2]]); fr = sv.friction_args(fs, x0, pr, np.ones(1), kc)
check('friction: the soft phase presses too (mu x k_out x w_p w_q x overlap)', abs(fr[2][0] - 0.5*k_out*w[n//2]*w[n + n//2]*(0.26 - 0.24)) < 1e-15, fr[2][0])
sm = sim_at(0.21); sv.relax(sm, E, kc, maxiter=300, rounds=10, step=sv.CONTACT_STEP)
gap = (sm.yarns[1].X[n//2, 2] - sm.yarns[0].X[n//2, 2])/R
check('relaxation pushes crossing yarns from 2.1 R toward 2 r_out = 2.6 R', 2.45 < gap < 2.75, gap)          # free yarns: nothing acts beyond 2 r_out, so L-BFGS may stop a little past it
sv.set_outer(None, None)
print('ALL OK' if ok else 'FAILURES'); sys.exit(0 if ok else 1)
