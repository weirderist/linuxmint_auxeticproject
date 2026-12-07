"""Compressible stiff core (2026-12-07): contact starts at 2 CORE R, the soft layer is calibrated against the pressed core, 1.0 = the old tube. Run: python tests/test_yarn_core.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv

R, kc = 1.0, 10.0
def contact(d):
    X = np.array([[0.0, 0, 0], [0.0, 0, d]]); seg = np.zeros((0, 2), int); tri = np.zeros((0, 3), int)
    return float(sv._energy(X.ravel(), np.zeros(0), seg, tri, np.zeros(0), np.zeros((0, 3)), np.array([[0, 1]]), np.ones(1), 0.0, 0.0, kc, 2*R, np.zeros(2, int), np.zeros((1, 3)), np.ones(1), 0.0))
old = contact(1.6)
assert abs(old - 0.5*kc*0.4**2) < 1e-12, old                               # tube: overlap below 2R
sv.set_core(0.7)
assert contact(1.6) == 0.0 and abs(contact(1.2) - 0.5*kc*0.2**2) < 1e-12        # core 0.7: free down to 1.4 R
k = sv.outer_stiffness(3.0, R, 1.15*R); D = 1.4*R
assert abs(k*np.pi*D*(2.3*R - D)**2 - 3.0) < 1e-9                          # a fully pressed crossing (axes at the core) pushes with F
sv.set_core(None); assert abs(contact(1.6) - old) < 1e-12                   # off again: the old energy
print('ALL OK')
