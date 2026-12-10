"""Edge curl with the rigid tilt removed: fit z = a + b x + c y to the interior (excluding the outer 2 courses / outer stitch width) of the RELAXED axes, then report the mean
deviation of the top course, bottom course and side strips from that plane, x R (negative = toward the technical face, -z), minus the same for the built geometry.
The "old" value does not remove the piece's rigid turn. The "rot-robust" value first moves the whole relaxed axis by the rigid fit (Kabsch, interior loop grid onto the built one,
measure_curvature.rigid_fit; Kabsch 1976 Acta Cryst. A32:922-923, cited from memory, page unchecked) and only then classifies top / bottom / sides and fits the interior plane.
    python scripts/tools/measure_curl.py <run folder> ...      (folders with fab_axis.csv, relaxed_axis.csv, meta.json)"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure_curvature import loop_grid_from, rigid_fit, apply_rigid


def dev(A, W):
    c = A[:, 0]; x, y, z = A[:, 1], A[:, 2], A[:, 3]; lo, hi = np.percentile(x, 1), np.percentile(x, 99)
    top, bot = c == c.max(), c == c.min(); side = ((x < lo + W) | (x > hi - W)) & ~top & ~bot
    inner = ~top & ~bot & ~side & (c > c.min() + 1) & (c < c.max() - 1)
    M = np.c_[np.ones(inner.sum()), x[inner], y[inner]]; p = np.linalg.lstsq(M, z[inner], rcond=None)[0]; r = z - (p[0] + p[1]*x + p[2]*y)
    return np.array([r[top].mean(), r[bot].mean(), r[side].mean()]), np.degrees(np.arctan(np.hypot(p[1], p[2])))


def curl_values(B, A, W, R):
    """(old (top, bottom, sides) in R, old tilt deg, new (top, bottom, sides), new tilt deg, rigid turn deg); B built axis, A relaxed axis (arrays course,x,y,z)."""
    b, _ = dev(B, W); a, tilt = dev(A, W); old = (a - b)/R
    Rm, mp, mq, turn = rigid_fit(loop_grid_from(B, A, W), loop_grid_from(B, B, W))
    A2 = A.copy(); A2[:, 1:4] = apply_rigid(A[:, 1:4], Rm, mp, mq)
    a2, tilt2 = dev(A2, W); new = (a2 - b)/R
    return old, tilt, new, tilt2, turn


if __name__ == '__main__':
    for d in sys.argv[1:]:
        m = json.load(open(d + '/meta.json')); R = m['R']; W = m['W']
        B = np.loadtxt(d + '/fab_axis.csv', delimiter=',', skiprows=1); A = np.loadtxt(d + '/relaxed_axis.csv', delimiter=',', skiprows=1)
        (t, bo, s), tilt, (t2, b2, s2), tilt2, turn = curl_values(B, A, W, R); nm = d.replace('\\', '/').rstrip('/').split('/')[-1]
        print('%-14s curl vs interior plane (x R, - = face): top %+.2f  bottom %+.2f  sides %+.2f   (interior tilt %.1f deg)   [old]' % (nm, t, bo, s, tilt))
        print('%-14s rot-robust (rigid turn %.0f deg removed first): top %+.2f  bottom %+.2f  sides %+.2f   (interior tilt %.1f deg)' % (nm, turn, t2, b2, s2, tilt2))
