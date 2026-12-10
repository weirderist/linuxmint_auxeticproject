"""scripts/tools/measure_curl.py (2026-12-09): the edge curl value does not change when the piece is turned rigidly.
Run: python tests/test_measure_curl.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
from measure_curl import curl_values


def rot(axis, deg):
    a = np.asarray(axis, float); a /= np.linalg.norm(a); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); r = np.radians(deg)
    return np.eye(3) + np.sin(r)*K + (1 - np.cos(r))*K @ K


W, R, nr, nc = 1.0, 0.2, 14, 14
rows = [[c, (j + f)*W, c*W*0.8, 0.0] for c in range(nr) for j in range(nc) for f in (0.0, 0.9)]
B = np.array(rows); A = B.copy(); A[A[:, 0] == nr - 1, 3] += 0.4          # top course lifted by 0.4 mm = 2 R toward +z
old, _, new, _, turn = curl_values(B, A, W, R)
assert abs(new[0] - 2.0) < 1e-6 and abs(new[1]) < 1e-6 and abs(new[2]) < 1e-6 and turn < 1e-3, (new, turn)
A2 = A.copy(); A2[:, 1:4] = A[:, 1:4] @ rot([1, 1, 0.3], 60).T + [4.0, -2.0, 1.0]          # the same piece turned by 60 deg and moved
old2, _, new2, _, turn2 = curl_values(B, A2, W, R)
assert np.allclose(new2, new, atol=1e-6) and abs(turn2 - 60) < 3, (new2, turn2)           # new value equals the unrotated lift
assert abs(old2[0] - 2.0) > 0.5 or abs(old2[1]) > 0.5                                       # the old value is spoilt by the turn
A3 = B.copy(); A3[:, 1:4] = B[:, 1:4] @ rot([0, 1, 0], 30).T          # a flat piece merely tilted reads no curl
_, _, new3, _, _ = curl_values(B, A3, W, R); assert np.allclose(new3, 0, atol=1e-6), new3
print('ALL OK')
