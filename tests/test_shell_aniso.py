"""shell_sim orthotropic plate option (claude2 sandbox 2026-12-13, REPORT_NOTES 6.32): (1) aniso with the isotropic ratios (d11 = d22 = 1, d12 = nu,
d66 = (1 - nu)/2) gives the default plate energy; (2) a cylinder bent along x costs d11, along y costs d22 (bending part, zero rest curvature);
(3) the exact sparse Hessian with aniso matches the JAX Hessian-vector product of the same energy; (4) aniso is refused with hinge bending.
Run: python tests/test_shell_aniso.py"""
import os, sys
import numpy as np, jax, jax.numpy as jnp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'shell_model'))
import shell_sim as ss

M = [[1, 1, 2, 2]]*2 + [[2, 2, 1, 1]]*2; W, C, h, nu = 1.4, 1.2, 0.5, 0.4
X0, tri, hin, sg, _ = ss.build(M, W, C, sub=2, ntile=(2, 2)); A0, a0, ell = ss.rest_data(X0, tri, hin, sg)
th0 = ss.rest_tensor(tri, sg, -0.8, 0.8)
rng = np.random.default_rng(3); x = (X0 + np.c_[0.02*rng.standard_normal((len(X0), 2)), 0.3*rng.standard_normal(len(X0))]).ravel()
iso = dict(d11=1.0, d22=1.0, d12=nu, d66=(1 - nu)/2)

# (1) isotropic ratios = default
_, U0 = ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate')
_, U1 = ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate', aniso=iso)
e0, e1 = float(U0(x, th0)), float(U1(x, th0)); assert abs(e0 - e1) <= 1e-12*abs(e0), (e0, e1)

# (2) cylinders: bending part scales with d11 (curvature along x) and d22 (along y)
def bend(Xc, an):
    _, _, parts = ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate', return_parts=True, aniso=an)
    return float(parts(Xc.ravel(), np.zeros_like(th0))[1])
c = 0.05; cx = X0.copy(); cx[:, 2] = 0.5*c*(X0[:, 0] - X0[:, 0].mean())**2; cy = X0.copy(); cy[:, 2] = 0.5*c*(X0[:, 1] - X0[:, 1].mean())**2
ex = dict(iso, d11=2.0); ey = dict(iso, d22=3.0)
rx = bend(cx, ex)/bend(cx, iso); ry = bend(cy, ey)/bend(cy, iso); rxy = bend(cx, ey)/bend(cx, iso)
assert abs(rx - 2.0) < 0.02 and abs(ry - 3.0) < 0.03 and abs(rxy - 1.0) < 0.02, (rx, ry, rxy)          # small-slope cylinders: ~exact

# (3) sparse Hessian vs JAX Hessian-vector product, orthotropic
an = dict(d11=1.0, d22=0.5, d12=0.25, d66=0.2)
vg, U = ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate', aniso=an)
hess = ss.make_hessian(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate', aniso=an)
v = rng.standard_normal(len(x)); g = jax.grad(lambda z: U(z, th0))
hv_jax = np.asarray(jax.jvp(g, (jnp.asarray(x),), (jnp.asarray(v),))[1]); hv_sp = hess(x, th0) @ v
assert np.allclose(hv_sp, hv_jax, rtol=1e-8, atol=1e-10*np.abs(hv_jax).max()), np.abs(hv_sp - hv_jax).max()

# (4) hinge + aniso refused
try: ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'hinge', aniso=an); raise AssertionError('hinge + aniso accepted')
except ValueError: pass
print('test_shell_aniso: ALL OK (iso ratios = default to %.1e; cylinder x d11 2 -> %.3f, y d22 3 -> %.3f, x under d22 -> %.3f; Hessian = JAX HVP)' % (abs(e0 - e1)/abs(e0), rx, ry, rxy))
