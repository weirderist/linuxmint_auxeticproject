"""scripts/tools/measure_curvature.py (2026-12-09): the circle fit returns the signed curvature of an arc, and ~0 for a flat band.
Run: python tests/test_measure_curvature.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
from measure_curvature import kasa

t = np.linspace(-1.0, 1.0, 40); u = 3.4*np.sin(t); z = 3.4*(1 - np.cos(t))
assert abs(kasa(u, z) - 1/3.4) < 1e-9 and abs(kasa(u, -z) + 1/3.4) < 1e-9          # centre above (+z) = +, below = -
assert abs(kasa(np.linspace(0, 12, 40), np.full(40, 0.3))) < 1e-6                     # a straight line of loop centres reads ~0
assert np.isnan(kasa(u[:3], z[:3]))                                                     # too few points
print('ALL OK')
