"""Packing density from twist and Neckar's contact law (2026-12-08). yarn_defaults reproduces the table of Das (NPTEL Theory of Yarn Structure, lecture 7: carded cotton,
mu^2.5 / (1 - (mu/0.8)^3)^3 = Q Z^2 sqrt(T)) and its worked example; relax_solver.outer_law: force = -dPhi/dd, equal to the linear law at a light touch, stiffer toward the core,
and outer_stiffness gives the asked crossing force. Run: python tests/test_packing.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import yarn_defaults as YD, relax_solver as sv

for mu, v in [(0.38, .1251), (0.40, .1511), (0.46, .2702), (0.50, .4094)]: assert abs(mu**2.5 / (1 - (mu / 0.8)**3)**3 - v) < 2e-4          # the lecture's table
assert abs(YD.packing_from_twist(29.5, 719.43) - 0.46) < 1e-3 and abs(2 * YD.radius_at(29.5, 0.46) - 0.2308) < 2e-3                  # its example (0.2308 mm printed, rounding)
t = YD.tex_of(12); a, b = YD.packing_from_twist(t, 400), YD.packing_from_twist(t, 600); assert a < b < 0.8                           # more twist, denser yarn
assert abs(YD.twist_from_packing(t, a) - 400) < 1e-6
assert abs(YD.outer_cap(dict(R=0.1309), 0)[0] - YD.OUTER_MAX_R * 0.1309) < 1e-12 and YD.outer_cap(dict(R=0.1309, ne=12), 12.5)[0] > 0.1309

r = 1.28; mu0 = 0.37; d = np.linspace(1.2, 2 * r + 0.1, 400); sv.set_outer(r, 1.0, mu0)
Phi, h = sv.outer_law(d)
num = -np.gradient(Phi, d); m = (d > 1.4) & (d < 2 * r - 0.02)          # from the CORE_R 0.7 core outward (closer, the 8-point quadrature meets the singularity at mu_m)
assert np.allclose(num[m], h[m], rtol=2e-3, atol=1e-6), np.abs(num[m] - h[m]).max()
assert np.all(Phi[d >= 2 * r] == 0) and np.all(h[d >= 2 * r] == 0)
lin = np.maximum(0, 2 * r - d); near = (2 * r - d > 0) & (2 * r - d < 0.01); assert np.allclose(h[near], lin[near], rtol=0.02)         # light touch = linear spring
assert h[np.argmin(abs(d - 1.4))] > 2 * lin[np.argmin(abs(d - 1.4))]                                                               # stiffer near the core
k = sv.outer_stiffness(0.1, 1.0, r, mu0); assert abs(2 * np.pi * k * 2.0 * float(sv.outer_law(np.array(2.0))[0]) - 0.1) < 1e-12
sv.set_outer(r, 1.0); assert abs(sv.outer_stiffness(0.1, 1.0, r) - 0.1 / (np.pi * 2.0 * (2 * r - 2.0)**2)) < 1e-12                    # linear law unchanged
sv.set_outer(None, None)

# Neckar free-diameter build (build_knit --diameter neckar): R from the twist, stiffness on Peirce's R, core at the maximum packing
Rn, mun = YD.neckar_radius(12, YD.default_tpi(12)); Rp = YD.peirce_radius(12)
assert abs(YD.packing_at(t, Rp) - 0.60) < 0.01 and 0.35 < mun < 0.42 and 1.2 < Rn / Rp < 1.3                                       # Peirce = packing 0.60; alpha_e 3.2 -> 0.38, 1.25 R
mn = dict(R=Rn, ne=12, structure=dict(diameter_model='neckar', packing=mun, tpi=YD.default_tpi(12), R_section=Rp))
assert YD.section_radius(mn) == Rp and YD.section_radius(dict(R=0.2)) == 0.2
assert abs(YD.core_ratio(mn) - (mun / 0.8)**0.5) < 1e-12 and YD.core_ratio(dict(R=0.2)) is None
assert YD.outer_cap(mn, 30)[0] == Rn and abs(YD.free_packing(mn, Rn) - mun) < 1e-9                                                  # soft layer reaches R itself; mu0 = the build's
# soft stiffness from the measured compression modulus (El Messiry & Eltahan 2023): pressure k h = Ec x strain at a light touch
r = 0.164; k = sv.outer_stiffness_modulus(YD.YARN_EC, r); sv.set_outer(r, k, 0.383); d = 2 * r * (1 - 1e-4)
assert abs(k * float(sv.outer_law(np.array(d))[1]) - YD.YARN_EC * 1e-4) < 1e-3 * YD.YARN_EC * 1e-4
sv.set_outer(None, None)
print('ALL OK')
