"""shell_sim boundary_soft option (session 2, REPORT_NOTES 6.36): (1) dmul of ones gives the default plate energy; (2) boundary_soft_factor puts
`factor` in the band along a knit/purl boundary and 1 far from it; (3) the sparse Hessian with dmul matches the JAX Hessian-vector product;
(4) dmul is refused with hinge bending; (5) fold(soft=None) equals the default call. Run: python tests/test_shell_soft.py"""
import os, sys
import numpy as np, jax, jax.numpy as jnp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'shell_model'))
import shell_sim as ss

M = [[1, 1, 2, 2]]*2 + [[2, 2, 1, 1]]*2; W, C, h, nu = 1.4, 1.2, 0.5, 0.4
X0, tri, hin, sg, _ = ss.build(M, W, C, sub=2, ntile=(2, 2)); A0, a0, ell = ss.rest_data(X0, tri, hin, sg)
th0 = ss.rest_tensor(tri, sg, -0.8, 0.8)
rng = np.random.default_rng(3); x = (X0 + np.c_[0.02*rng.standard_normal((len(X0), 2)), 0.3*rng.standard_normal(len(X0))]).ravel()

_, U0 = ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate')
_, U1 = ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate', dmul=np.ones(len(tri)))
assert abs(float(U0(x, th0)) - float(U1(x, th0))) <= 1e-12*abs(float(U0(x, th0)))

Mv = [[1]*4 + [2]*4 for _ in range(8)]; Xv, tv, _, _, _ = ss.build(Mv, W, C, 1, (1, 1)); cv = Xv[tv].mean(1)
f = ss.boundary_soft_factor(Mv, W, C, (1, 1), Xv, tv, factor=0.3, sigma=1.0, thresh=0.15)
assert np.all(f[np.abs(cv[:, 0] - 4*W) < 0.6*W] == 0.3) and np.all(f[(cv[:, 0] < W) | (cv[:, 0] > 7*W)] == 1.0), f

dm = ss.boundary_soft_factor(M, W, C, (2, 2), X0, tri, factor=0.3)
vg, U = ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate', dmul=dm)
hess = ss.make_hessian(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'plate', dmul=dm)
v = rng.standard_normal(len(x)); g = jax.grad(lambda z: U(z, th0))
hv_jax = np.asarray(jax.jvp(g, (jnp.asarray(x),), (jnp.asarray(v),))[1]); hv_sp = hess(x, th0) @ v
assert np.allclose(hv_sp, hv_jax, rtol=1e-8, atol=1e-10*np.abs(hv_jax).max()), np.abs(hv_sp - hv_jax).max()

try: ss.make_energy(X0, tri, hin, A0, a0, ell, h, 1.0, nu, 0.0, None, 'hinge', dmul=dm); raise AssertionError('hinge + dmul accepted')
except ValueError: pass

kw = dict(kappa=0.3, steps=2, maxiter=10, bending='plate', verbose=False, seed=0)
a = ss.fold([[1, 2], [2, 1]], W, C, **kw)[1]; b = ss.fold([[1, 2], [2, 1]], W, C, soft=None, **kw)[1]
assert np.array_equal(np.asarray(a), np.asarray(b))
print('ALL OK')
