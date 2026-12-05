"""relax_solver.relax(step=CONTACT_STEP): a strong hold drags one straight yarn through a crossing one. With the bounded step the contact holds; without it the yarn passes through
(the contact list is fixed during one solve). Needs JAX. Run from the repository root:  python tests/test_yarn_contact_step.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import relax_state as rs, relax_solver as sv
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

R, E, n = 0.1, 100.0, 41
EA = E*np.pi*R**2; kc = 30*EA/R

def run(step, solver='lbfgs'):
    sv.SOLVER = solver
    s = np.linspace(-2.0, 2.0, n)
    A = np.c_[s, np.zeros(n), np.zeros(n)]; B = np.c_[np.zeros(n), s, np.full(n, 0.3)]          # B crosses above A, 3 R away: just outside contact
    yarns = [rs.Yarn(k, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None) for k, X in enumerate((A, B))]
    sim = rs.Sim('.', R, yarns, rs.Params(mu=0.5, EA=EA, EI=E*np.pi*R**4/4, GJ=0.0, k_contact=kc))
    cell = np.r_[np.zeros(n, int), np.ones(n, int)]; tgt = np.array([[0.0, 0.0, 0.0], [0.0, 0.0, -0.6]])          # hold B's mean 6 R below A
    sim.shell = dict(cell=cell, tgt=tgt, cnt=np.array([n, n], float), ks=0.001*EA/R)
    sv.relax(sim, E, kc, maxiter=200, rounds=60, step=step)
    a, b = sim.yarns[0].X, sim.yarns[1].X
    return (b[n//2, 2] - a[n//2, 2])/(2*R)          # > 0: B is still above A at the crossing (units of the yarn diameter)

free, bounded = run(None), run(sv.CONTACT_STEP)
check('without the step bound the yarn passes through (the failure being guarded)', free < 0, free)
check('with CONTACT_STEP the yarns stay on their sides at contact', bounded > 0.7, bounded)
fire = run(None, 'fire')          # FIRE is bounded with or without step
check('FIRE: the yarns stay on their sides', fire > 0.7, fire)
print('ALL OK' if ok else 'FAILURES'); sys.exit(0 if ok else 1)
