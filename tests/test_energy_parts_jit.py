import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)));          # S5: energy_parts must use one compiled energy (eager calls leaked JIT code -> Kaggle OOM)
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np, relax_state as rs, relax_solver as sv
R, E, n = 0.1, 100.0, 41; EA = E*np.pi*R**2; kc = 30*EA/R; s = np.linspace(-2.0, 2.0, n)
def sim_at(h):
    X1 = np.c_[s, np.zeros(n), np.zeros(n)]; X2 = np.c_[np.zeros(n), s, np.full(n, h)]
    ys = [rs.Yarn(k, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None) for k, X in enumerate((X1, X2))]
    return rs.Sim('.', R, ys, rs.Params(mu=0.0, EA=EA, EI=E*np.pi*R**4/4, GJ=0.0, k_contact=kc))
vals = []
for h in (0.24, 0.25, 0.26, 0.27, 0.28, 0.29):
    vals.append(sv.energy_parts(sim_at(h), kc, E)['total'])
# eager reference for one point
sim = sim_at(0.25); EA_, EI_ = sv.bend_stiffness(sim, E); off, seg, tri, l0, lbar = sv.pack(sim); pairs, pm, _ = sv.near_pairs(sim, off)
x = np.vstack([y.X for y in sim.yarns]).ravel(); kb0 = sv.baseline_curvature(sim, tri); sa = sv.shell_args(sim); ta = sv.twist_args(sim, tri, E)
ref = float(sv._energy(x, l0, seg, tri, lbar, kb0, pairs, pm, EA_, EI_, kc, 2*sim.R, *sa, *ta, cr=sv.corot_args(sim)))
print('jit vs eager rel diff', abs(vals[1]-ref)/max(abs(ref),1e-30)); print('compiled versions after 6 rounds:', sv._ej._cache_size())
assert abs(vals[1]-ref) <= 1e-12*max(abs(ref),1e-30) and sv._ej._cache_size() <= 2; print('LEAK CHECK OK')
