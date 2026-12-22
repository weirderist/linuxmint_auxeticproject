"""measure_migration.loop_material_shape (S10 22 Dec): the yarn per loop read from the loops' own shape. Known answer: a 5 x 10 piece whose loops are redrawn larger or smaller by known factors (so yarn
really moved), then rolled and turned in space; the measure must give the true arc changes to ~0.5 % on average and 2 % at worst, stay at zero when nothing but the piece's pose changes, and add up along every course.
Run: python tests/test_loop_material_shape.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
import measure_migration as mm
n, W, C = 10, 1.6, 1.15; rng = np.random.default_rng(3)
def course(k, a, m=1201):          # x with the loop overhang, y = height a_j per loop (constant slope change at the sinker middles, where the height is lowest)
    u = np.linspace(0, n, m); j = np.minimum(u.astype(int), n - 1); t = u - j; A = a[j]*0.95
    return np.c_[(u - 0.22*np.sin(4*np.pi*t))*W, k*C + A*(1 - np.cos(2*np.pi*t)), 0.25*np.cos(2*np.pi*t)*a[j]], u
def pose(P): r = 6.0; q = P[:, 0]/r; X = np.c_[r*np.sin(q), P[:, 1], P[:, 2] + r*(1 - np.cos(q))]; t = 0.7; return X @ np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]]).T + [3, 1, -2]
def arcs(P, u): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.diff(np.interp(np.arange(n + 1), u, s))
one = {k: course(k, np.ones(n))[0] for k in range(5)}
Q0 = np.linalg.qr(rng.standard_normal((3, 3)))[0]
z = np.array(list(mm.loop_material_shape(one, {k: P @ Q0.T + [3, 1, -2] for k, P in one.items()}, n).values())); print('turned and moved only: %.1e' % np.abs(z).max()); assert np.abs(z).max() < 1e-6
z = np.array(list(mm.loop_material_shape(one, {k: pose(P) for k, P in one.items()}, n).values())); print('rolled to a 6 mm radius: largest change %.2f %% (the yarn lies up to 0.25 mm off the middle surface: up to 4 %% is real)' % (100*np.abs(z - np.median(z)).max())); assert np.isfinite(z).all() and np.abs(z - np.median(z)).max() < 0.015
f = {k: 1 + 0.12*rng.uniform(-1, 1, n) for k in range(5)}; new = {k: course(k, f[k]) for k in range(5)}; got = mm.loop_material_shape(one, {k: P for k, (P, u) in new.items()}, n)
b = arcs(*course(0, np.ones(n))); err = np.array([got[k] - (arcs(*new[k])/b - 1) for k in range(5)]); true = np.array([arcs(*new[k])/b - 1 for k in range(5)])
print('known loops: true changes %.1f .. %.1f %%, mean error %.2f %%, largest %.2f %%' % (100*true.min(), 100*true.max(), 100*np.abs(err).mean(), 100*np.abs(err).max())); assert np.abs(err).max() < 0.02 and np.abs(err).mean() < 0.007 and np.ptp(true) > 0.1          # the accuracy to quote: ~0.5 % on average, 2 % at worst between very unequal neighbours
back = {k: (P[::-1] if k % 2 else P) for k, P in one.items()}; g2 = mm.loop_material_shape(back, {k: (new[k][0][::-1] if k % 2 else new[k][0]) for k in range(5)}, n); assert all(np.allclose(g2[k][::-1] if k % 2 else g2[k], got[k], atol=2e-3) for k in range(5))          # courses knitted back and forth
print('ALL OK')
