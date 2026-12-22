"""stretch_test.GRIP_H (S10b 22 Dec): the clamp force is a central difference of the energy. Two pressed yarns overlap their stiff core by about 1e-5 R, so the old step 1e-3 R
measured the contact spring over a distance it does not have (up to 1.5 N too much for every contact at a clamp). Energy only, no solve. Run: python tests/test_grip_force_step.py"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import relax_solver as sv, relax_state as rs, stretch_test as T
R, E, over = 0.18, 1900.0, 1e-5
def yarn(c, d, z): X = np.outer(np.linspace(-2, 2, 24), d) + [0, 0, z]; return rs.Yarn(c, X, np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(23), np.zeros(24, bool), None)          # an even number of points: no vertex pair is exactly above another
sv.set_core(0.7); a, b = yarn(0, [1.0, 0, 0], 0.0), yarn(1, [0, 1.0, 0], 0.0); gap = lambda z: min(np.linalg.norm(p - q) for p in a.X for q in b.X + [0, 0, z])
z = 0.1
for _ in range(60): z += 0.5*(2*0.7*R*(1 - over) - gap(z))          # closest vertices overlap by over x 2 core R
b.X = b.X + [0, 0, z]; EA, EI = sv.section(E, R); kc = 30*EA/R; sim = rs.Sim('.', R, [a, b], rs.Params(mu=0.0, EA=EA, EI=EI, GJ=0.0, k_contact=kc, ref_scale=0.0)); sim.kb0 = np.zeros((44, 3))
f, x = sv.energy_function(sim, kc, E, friction=False); X = x.reshape(-1, 3)
def pull(h): return (f((X + np.r_[np.zeros((24, 3)), np.tile([0, 0, h], (24, 1))]).ravel()) - f((X - np.r_[np.zeros((24, 3)), np.tile([0, 0, h], (24, 1))]).ravel()))/(2*h)
d = X[:24, None] - X[None, 24:]; n = np.linalg.norm(d, axis=2); exact = float((kc*np.maximum(0, 2*0.7*R - n)*d[:, :, 2]/n).sum())
new, old = pull(T.GRIP_H*R), pull(1e-3*R); print('exact %.6f N, step GRIP_H %.6f N, step 1e-3 R %.4f N' % (exact, new, old))
assert exact < 0 and abs(new - exact) < 1e-3*abs(exact) + 1e-6 and abs(old) > 5*abs(exact)
assert open(T.__file__, encoding='utf-8').read().count('1e-3*R') == 0, 'a clamp force still uses the old step'
print('ALL OK')
