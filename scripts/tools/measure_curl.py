"""Edge curl with the rigid tilt removed: fit z = a + b x + c y to the interior (excluding the outer 2 courses / outer stitch width) of the RELAXED axes, then report the mean
deviation of the top course, bottom course and side strips from that plane, x R (negative = toward the technical face, -z), minus the same for the built geometry."""
import sys, json, numpy as np
def dev(A, W):
    c = A[:, 0]; x, y, z = A[:, 1], A[:, 2], A[:, 3]; lo, hi = np.percentile(x, 1), np.percentile(x, 99)
    top, bot = c == c.max(), c == c.min(); side = ((x < lo + W) | (x > hi - W)) & ~top & ~bot
    inner = ~top & ~bot & ~side & (c > c.min() + 1) & (c < c.max() - 1)
    M = np.c_[np.ones(inner.sum()), x[inner], y[inner]]; p = np.linalg.lstsq(M, z[inner], rcond=None)[0]; r = z - (p[0] + p[1]*x + p[2]*y)
    return np.array([r[top].mean(), r[bot].mean(), r[side].mean()]), np.degrees(np.arctan(np.hypot(p[1], p[2])))
for d in sys.argv[1:]:
    m = json.load(open(d + '/meta.json')); R = m['R']; W = m['W']
    b, _ = dev(np.loadtxt(d + '/fab_axis.csv', delimiter=',', skiprows=1), W); a, tilt = dev(np.loadtxt(d + '/relaxed_axis.csv', delimiter=',', skiprows=1), W)
    t, bo, s = (a - b) / R
    print('%-14s curl vs interior plane (x R, - = face): top %+.2f  bottom %+.2f  sides %+.2f   (interior tilt %.1f deg)' % (d.split('/')[-1], t, bo, s, tilt))
