"""The small mesh of the viewer (main.py _small_mesh, KMQ1) unpacks to the same triangles and to positions within half a step, with the reading rule of unpackMesh in index.html."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'webui')); os.environ['AUX_AUTORESUME'] = '0'
import main
rng = np.random.default_rng(1); V = np.cumsum(rng.normal(0, 0.05, (5000, 3)), 0).astype('<f4'); F = rng.integers(0, 5000, (9000, 3)).astype('<u4')
b = main._small_mesh(b'KMSH' + np.array([1, 5000, 9000], '<u4').tobytes() + V.tobytes() + F.tobytes()); nv, nf = np.frombuffer(b, '<u4', 2, 4)
assert b[:4] == b'KMQ1' and (nv, nf) == (5000, 9000) and len(b) == 32 + 6 * nv + 12 * nf
lo, step = np.frombuffer(b, '<f4', 3, 16), np.frombuffer(b, '<f4', 1, 28)[0]; B = np.frombuffer(b, 'u1', 6 * nv, 32).reshape(3, 2, nv).astype(np.int64)
P = lo + step * (np.cumsum(B[:, 0] + 256 * B[:, 1], axis=1) % 65536).T; G = np.cumsum(np.frombuffer(b, '<u4', 3 * nf, 32 + 6 * nv).reshape(-1, 3).astype(np.int64), 0) % 2**32
assert np.abs(P - V).max() < 0.51 * step + 1e-5 and (G == F).all()
print('ALL OK')
