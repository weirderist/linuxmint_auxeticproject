"""The simulated yarn mesh from SIX angles (K 24 Dec 2026: "everytime i want multiple angles of the simulated mesh"): front, back, left side, top and two oblique views, all to one scale.
  python scripts/tools/mesh_views.py <result folder> [--axis relaxed_axis.csv | axis_grip0.500.csv | fab_axis.csv] [--out file.png] [--title text]
Yarn drawn at its free thickness; colour = stitch type of the chart (red knit, green purl, grey edge yarns), darker = farther away. The piece is turned as a whole so that courses run left to right and wales upwards; its shape is not changed."""
import csv, json, sys
from pathlib import Path
import numpy as np

RED, GREEN, GREY = (0.80, 0.27, 0.22), (0.25, 0.60, 0.35), (0.62, 0.62, 0.62)
VIEWS = (('front (technical face)', 180, 0), ('back', 0, 0), ('left side', 90, 0), ('from above', 180, 90), ('oblique, from the front', 145, 25), ('oblique, from the back', -35, 25))          # turn about the wales, then tilt towards the viewer, degrees. The builder draws knit loops with their legs towards -z (checked on five builds, 24 Dec 2026), so the technical face is seen from -z


def read(path):
    """{course: (n, 3) points}; negative or extra courses are edge yarns"""
    out = {}
    for r in csv.reader(open(path, encoding='utf-8')):
        try: c, p = int(float(r[0])), [float(v) for v in r[1:4]]
        except (ValueError, IndexError): continue
        out.setdefault(c, []).append(p)
    return {c: np.array(p) for c, p in out.items()}


def even(X, step):
    """(points at even spacing, share of the length at each point)"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(int(s[-1] / step), 2)); return np.stack([np.interp(t, s, X[:, k]) for k in range(3)], 1), t / s[-1]


def upright(cur, flat):
    """rotation (rows) that lays the piece best over its flat build (Kabsch); identity without the build"""
    k = [c for c in cur if c in flat]
    if not k: return np.eye(3)
    A = np.vstack([even(cur[c], 1e9)[0] if len(cur[c]) < 3 else np.array([np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(cur[c])), cur[c][:, j]) for j in range(3)]).T for c in k]); B = np.vstack([np.array([np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(flat[c])), flat[c][:, j]) for j in range(3)]).T for c in k])
    U, _, Vt = np.linalg.svd((A - A.mean(0)).T @ (B - B.mean(0))); return Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T


def turn(az, el):
    a, e = np.radians(az), np.radians(el); return np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]) @ np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


def draw(folder, out, axis='relaxed_axis.csv', title=None):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import LineCollection
    d = Path(folder); m = json.loads((d / 'meta.json').read_text(encoding='utf-8')); M = m['matrix']; nw = m['stitches_per_course']; R = m['R']; cur = read(d / axis); flat = read(d / 'fab_axis.csv') if (d / 'fab_axis.csv').exists() else {}; Q = upright(cur, flat); S, C = [], []
    edge = read(d / 'relaxed_turns.csv') if axis == 'relaxed_axis.csv' and (d / 'relaxed_turns.csv').exists() else {}
    for part, isedge in ((cur, False), (edge, True)):
        for c, X in part.items():
            if len(X) < 2: continue
            for piece in np.split(X, np.flatnonzero(np.linalg.norm(np.diff(X, axis=0), axis=1) > 6 * R) + 1):          # a broken yarn is not joined again
                if len(piece) < 2: continue
                P, t = even(piece, 0.6 * R); s = np.stack([P[:-1], P[1:]], 1) @ Q.T; S.append(s)
                body = not isedge and 0 <= c < m['courses'] and len(piece) == len(X); C.append(np.array([(RED if M[c % len(M)][min(int(u * nw), nw - 1) % len(M[0])] == 1 else GREEN) if body else GREY for u in t[:-1]]))
    S, C = np.concatenate(S), np.concatenate(C); mid = (S.reshape(-1, 3).min(0) + S.reshape(-1, 3).max(0)) / 2; S = S - mid; T = [S @ turn(a, e).T for _, a, e in VIEWS]; half = 1.04 * max(np.abs(v[:, :, :2]).max() for v in T) + R
    fig, ax = plt.subplots(2, 3, figsize=(15, 10.6), dpi=130); fig.subplots_adjust(left=0.01, right=0.99, top=0.91, bottom=0.03, wspace=0.03, hspace=0.09)
    for a, v, (name, _, _) in zip(ax.flat, T, VIEWS):
        z = v[:, :, 2].mean(1); o = np.argsort(z); z, k, seg = z[o], C[o], v[o][:, :, :2]; f = 0.45 + 0.55 * (z - z.min()) / max(np.ptp(z), 1e-9)
        a.set_xlim(-half, half); a.set_ylim(-half, half); a.set_aspect('equal'); a.axis('off'); a.set_title(name, fontsize=12); lw = 2 * R * a.get_window_extent().width / (2 * half) * 72 / fig.dpi          # the yarn at its real thickness
        n = len(seg); two = np.repeat(seg, 2, 0); mid_ = two[1::2].mean(1, keepdims=True); two[1::2] = mid_ + 1.5 * (two[1::2] - mid_); col = np.repeat(k * f[:, None], 2, 0); col[0::2] *= 0.25; w = np.tile([lw, 0.78 * lw], n); a.add_collection(LineCollection(two, colors=col, linewidths=w, capstyle='butt'))          # dark rim, then the yarn (a little longer, so that no rim shows between two pieces), back to front
    b = next(x for x in (1, 2, 5, 10, 20) if x >= half / 4); a = ax[0, 0]; a.plot([-0.95 * half, -0.95 * half + b], [-0.95 * half] * 2, 'k', lw=2.5); a.text(-0.95 * half + b / 2, -0.93 * half, '%d mm' % b, ha='center', va='bottom', fontsize=10)
    fig.suptitle(title or '%s: %d wales x %d courses, Ne %g, CPI %g, WPI %g   (red knit, green purl, grey edge yarn; all views to one scale)' % (d.name, nw, m['courses'], m['ne'], m['cpi'], m['wpi']), fontsize=13); fig.savefig(out); plt.close(fig)
    from PIL import Image; Image.open(out).convert('RGB').quantize(128).save(out, optimize=True); return out          # 128 colours: a quarter of the size, no visible difference


def self_check():
    X = np.random.default_rng(0).normal(size=(50, 3)); r = turn(40, 20) @ turn(-70, 5); assert abs(np.linalg.det(r) - 1) < 1e-9
    Q = upright({0: X @ r.T, 1: (X + 2) @ r.T}, {0: X, 1: X + 2}); assert np.allclose(Q @ r, np.eye(3), atol=1e-6)          # a piece that only tumbled is turned back exactly
    P, t = even(np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0.0]]), 0.1); assert np.allclose(np.linalg.norm(np.diff(P, axis=0), axis=1)[:5], P[1, 0]) and t[-1] == 1; print('mesh_views: ok')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--self-check']: self_check(); sys.exit()
    opt = lambda k, v: a[a.index(k) + 1] if k in a else v; ax_ = opt('--axis', 'relaxed_axis.csv'); print(draw(a[0], opt('--out', str(Path(a[0]) / ('views_%s.png' % Path(ax_).stem))), ax_, opt('--title', None)))
