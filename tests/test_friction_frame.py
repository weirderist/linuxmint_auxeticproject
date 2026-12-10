"""Contact friction anchors in the fabric frame (relax_solver.friction_args with sim.fric_frame, 2026-12-10). Found that day: with global anchors, two touching
yarns turned TOGETHER rigidly by 0.3 rad were charged the full sliding work mu Fn |v| angle (0.0083 of 0.0086) although nothing slides; so rolling under
friction was resisted by an artefact. Checks: (1) global anchors (no frame) reproduce the artefact; (2) fabric-frame anchors: the same rigid turn costs no
friction work and the anchor stays put; (3) a real slide (one yarn moved along the other by 0.3 R) still slips in the frame version. Needs JAX only for
the import. Run: python tests/test_friction_frame.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import relax_state as rs, relax_solver as sv
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

R, n = 0.1, 21; s = np.linspace(-1, 1, n)
A = np.c_[s, np.zeros(n), np.zeros(n)]; B = np.c_[np.zeros(n), s, np.full(n, 1.9*R)]          # crossing, pressed (axes 1.9 R apart < 2R)
P0 = np.vstack([A, B])
def sim_of(frame):
    ys = [rs.Yarn(k, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None) for k, X in enumerate((A, B))]
    sim = rs.Sim('.', R, ys, rs.Params(mu=0.5, EA=1.0, EI=1.0, GJ=0.0, k_contact=1.0))
    if frame: sim.fric_frame = (P0, sv.corotation_neighbours(P0, np.arange(len(P0)), k=12))
    return sim
def work(f_before, x_after):          # friction energy at x_after with the anchors taken before (what the solver charges within one solve)
    Aold, _, muFn, eps = f_before; X = x_after.reshape(-1, 3); v = X[pairs[:, 0]] - X[pairs[:, 1]]; nrm = v/np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]
    u = v - Aold; ut = u - np.sum(u*nrm, 1)[:, None]*nrm; return float(np.sum(muFn*(np.sqrt(np.sum(ut*ut, 1) + eps*eps) - eps)))
th = 0.3; Q = np.array([[1, 0, 0], [0, np.cos(th), -np.sin(th)], [0, np.sin(th), np.cos(th)]]); x0 = P0.ravel(); x1 = (P0 @ Q.T).ravel()
sim = sim_of(False); pairs, pm, _ = sv.near_pairs(sim, np.r_[0, n, 2*n]); kc = 30.0
f0 = sv.friction_args(sim, x0, pairs, pm, kc); f1 = sv.friction_args(sim, x1, pairs, pm, kc)
full = float(f0[2].sum()*1.9*R*th)
check('global anchors: a rigid 0.3 rad turn is charged as sliding (the artefact)', work(f0, x1) > 0.8*full, '%.4g of %.4g' % (work(f0, x1), full))
simF = sim_of(True); g0 = sv.friction_args(simF, x0, pairs, pm, kc)
Xr = x1.reshape(-1, 3); g1 = sv.friction_args(simF, x1, pairs, pm, kc)          # next solve start after the turn: anchors re-expressed in the turned frame
vr = Xr[pairs[:, 0]] - Xr[pairs[:, 1]]; act = g1[2] > 0
check('fabric frame: after the rigid turn the anchors are exactly the turned pairs (stuck, no slip)', np.abs(g1[0][act] - vr[act]).max() < 1e-12, np.abs(g1[0][act] - vr[act]).max())
check('fabric frame: the turn itself costs no friction at the next solve', work(g1, x1) < 1e-12, work(g1, x1))
# a real slide: yarn B moved along x by 0.3 R (along yarn A), its neighbourhood frame barely turns
X2 = P0.copy(); X2[n:, 0] += 0.3*R; simS = sim_of(True); sv.friction_args(simS, x0, pairs, pm, kc); h1 = sv.friction_args(simS, X2.ravel(), pairs, pm, kc)
v2 = X2[pairs[:, 0]] - X2[pairs[:, 1]]; nr2 = v2/np.maximum(np.linalg.norm(v2, axis=1), 1e-12)[:, None]; u = v2 - h1[0]; ut = u - np.sum(u*nr2, 1)[:, None]*nr2; act = h1[2] > 0
check('fabric frame: a real slide of 0.3 R still slips (anchor dragged to eps behind)', np.allclose(np.linalg.norm(ut[act], axis=1), h1[3], rtol=0.05), (np.linalg.norm(ut[act], axis=1).max(), h1[3]))
# pair order (review 2026-12-10): two layers whose build neighbourhoods have turned DIFFERENTLY (a fold), in contact: the anchors use the mean rotation of
# both vertices' frames, so swapping the pair order gives the same friction energy
th2 = 0.8; Q2 = np.array([[np.cos(th2), 0, np.sin(th2)], [0, 1, 0], [-np.sin(th2), 0, np.cos(th2)]])
Pa = np.c_[s, np.zeros(n), np.zeros(n)]; Pb = np.c_[np.zeros(n), s, np.full(n, 5.0)]          # built far apart (separate neighbourhoods)
P0f = np.vstack([Pa, Pb]); Xb = (Pb - Pb.mean(0)) @ Q2.T + np.r_[0, 0, 1.9*R]; Xf = np.vstack([Pa, Xb])          # layer B turned by 0.8 rad and laid on A
def fsim(order):
    ys = [rs.Yarn(k, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None) for k, X in enumerate((Pa, Xb))]
    sm = rs.Sim('.', R, ys, rs.Params(mu=0.5, EA=1.0, EI=1.0, GJ=0.0, k_contact=1.0)); sm.fric_frame = (P0f, sv.corotation_neighbours(P0f, np.arange(len(P0f)), k=12)); return sm
smA = fsim(0); prs, pmk, _ = sv.near_pairs(smA, np.r_[0, n, 2*n]); act = pmk > 0
prsw = prs.copy(); prsw[act] = prs[act][:, ::-1]
xf = Xf.ravel(); Xs = Xf + np.r_[0.2*R, 0, 0]*np.r_[np.zeros(n), np.ones(n)][:, None]          # then B slides 0.2 R along x
def efric(pp, sm):
    fa = sv.friction_args(sm, xf, pp, pmk, kc); X2 = Xs; v = X2[pp[:, 0]] - X2[pp[:, 1]]; nr = v/np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]
    u = v - fa[0]; ut = u - np.sum(u*nr, 1)[:, None]*nr; return float(np.sum(fa[2]*(np.sqrt(np.sum(ut*ut, 1) + fa[3]**2) - fa[3])))
e1, e2 = efric(prs, fsim(0)), efric(prsw, fsim(1))
check('fabric frame: swapping the pair order gives the same friction (layers turned differently)', act.any() and abs(e1 - e2) < 1e-12*max(1.0, abs(e1)) and e1 > 0, (int(act.sum()), e1, e2))
print('ALL OK' if ok else 'FAILURES')
