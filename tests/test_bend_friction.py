"""Bending friction (relax_solver.set_bend_friction, 2026-12-10, opt-in): the fibres' frictional couple M_c (Grosberg) holds a yarn's curvature until the
elastic moment beats it. One free arc of radius 1 (quarter circle) with a STRAIGHT rest shape (kb0 = 0), so the elastic moment EI kappa = EI pulls it straight.
Checks: (1) M_c = 0: it straightens; (2) M_c >> EI kappa: it keeps its shape; (3) M_c = EI kappa / 2: it stops where EI kappa ~ M_c (Coulomb), i.e. at about
half the curvature; (4) anchors in the fabric frame (sim.bf_frame): a rigid turn of the whole arc is NOT taken as bending change (the anchors turn with it),
while global anchors would be. Needs JAX. Run: python tests/test_bend_friction.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import relax_state as rs, relax_solver as sv
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

R, E, n, rho = 0.1, 100.0, 41, 1.0
EA = E*np.pi*R**2; EI = E*np.pi*R**4/4; kc = 30*EA/R; M_el = EI/rho          # elastic moment of the arc against a straight rest shape
th = np.linspace(0, np.pi/2, n); ARC = np.c_[rho*np.sin(th), rho*(1 - np.cos(th)), np.zeros(n)]

def make():
    y = rs.Yarn(0, ARC.copy(), np.linalg.norm(np.diff(ARC, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None)
    sim = rs.Sim('.', R, [y], rs.Params(mu=0.0, EA=EA, EI=EI, GJ=0.0, k_contact=kc)); sim.kb0 = np.zeros((n - 2, 3)); return sim

def mean_kappa(sim):
    X = sim.yarns[0].X; tri = np.c_[np.arange(n - 2), np.arange(1, n - 1), np.arange(2, n)]; lb = 0.5*(sim.yarns[0].l0[:-1] + sim.yarns[0].l0[1:])
    return float(np.median(np.linalg.norm(sv.turning_vectors(X, tri), axis=1)/lb))          # median: the free ends straighten first

def relax_with(Mc, calls=6):
    sim = make(); sv.set_bend_friction(Mc); sim.bf_frame = (ARC.copy(), sv.corotation_neighbours(ARC, np.arange(1, n - 1), k=8))
    for _ in range(calls): sv.relax(sim, E, kc, maxiter=400, rounds=8)
    sv.set_bend_friction(0); return mean_kappa(sim)

sv.BEND_SCALE = 1.0
k0 = relax_with(0.0); check('no bending friction: the arc straightens (median curvature << 1)', k0 < 0.2, k0)
k_hi = relax_with(20*M_el); check('M_c = 20 x the elastic moment: the arc keeps its curvature (within 2 %)', abs(k_hi - 1/rho) < 0.02, k_hi)
k_half = relax_with(0.5*M_el, calls=10); check('M_c = half the elastic moment: it stops near EI kappa = M_c (curvature 0.5, accepted 0.35-0.75)', 0.35 < k_half < 0.75, k_half)

# (4) rigid turn: anchors in the fabric frame follow it
sim = make(); sv.set_bend_friction(1.0); P0 = ARC.copy(); nb = sv.corotation_neighbours(P0, np.arange(1, n - 1), k=8); tri = np.c_[np.arange(n - 2), np.arange(1, n - 1), np.arange(2, n)]
c, s_ = np.cos(1.0), np.sin(1.0); Q = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.0]]) @ np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
sim.bf_frame = (P0, nb); sv.bend_friction_args(sim, P0.ravel(), tri)          # anchors at the start
Xr = P0 @ Q.T; KA = sv.bend_friction_args(sim, Xr.ravel(), tri)[0]
check('fabric-frame anchors: a rigid turn of 1 rad gives no bending change', np.abs(KA - sv.turning_vectors(Xr, tri)).max() < 1e-9, np.abs(KA - sv.turning_vectors(Xr, tri)).max())
sim2 = make(); sv.bend_friction_args(sim2, P0.ravel(), tri); KA2 = sv.bend_friction_args(sim2, Xr.ravel(), tri)[0]          # no frame: global anchors
g2 = np.linalg.norm(KA2 - sv.turning_vectors(Xr, tri), axis=1).max(); check('global anchors (no frame) take the turn as bending: the anchors slip (dragged to eps = 1e-3 behind)', 0.5e-3 < g2 <= 1.0001e-3, g2)
sv.set_bend_friction(0)
check('off by default', sv.BEND_FRICTION is None and sv.bend_friction_args(sim, P0.ravel(), tri) is None)
print('ALL OK' if ok else 'FAILURES')
