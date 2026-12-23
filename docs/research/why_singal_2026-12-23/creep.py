# one frictional contact with the project's own friction_args: vertex 0 pressed on vertex 1 (fixed) with normal force N, pulled sideways by T = f mu N. Repeated solves (rounds) as relax() does. Coulomb: no motion for f < 1.
import sys, types, numpy as np; sys.path[:0]=['scripts/yarn_model','scripts']
import relax_solver as sv
from scipy.optimize import brentq
sv.FRICTION=True; sv.OUTER=None; sv.CORE=1.0; R=.795; mu=.5; kc=10.
for f in (.5,.65,.7,.72,.8,.9,.97):
    y=types.SimpleNamespace(X=np.array([[0,0,0.],[0,0,0.]]),l0=np.array([1.]))
    sim=types.SimpleNamespace(R=R,params=types.SimpleNamespace(mu=mu),fric_anchor=None,fric_frame=None,yarns=[y]); d=2*R*.95; N=kc*(2*R-d); x=0.; tr=[]
    for r in range(400):
        X=np.array([[x,0,d],[0,0,0.]]); A,nrm,muFn,eps=sv.friction_args(sim,X.ravel(),np.array([[0,1]]),np.ones(1),kc)
        nrm=np.array([[0,0,1.]]); a=A[0,0]; g=lambda q:muFn[0]*(q-a)/np.sqrt((q-a)**2+eps**2)-f*mu*N          # equilibrium of the tangential force for this solve
        if x>.3*R: break
        x=brentq(g,a-1,a+50*eps); tr.append(x)
    print('T = %.2f mu N: x/R after 1, 10 solves %s, last %.3f after %d solves -> %s'%(f,np.round(np.array(tr)[[0,min(9,len(tr)-1)]]/R,4),tr[-1]/R,len(tr),'CREEPS AWAY' if x>.3*R else 'holds'))
