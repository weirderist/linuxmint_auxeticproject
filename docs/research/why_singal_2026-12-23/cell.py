"""Periodic stitch cell, frictionless, same energy as relax_solver (stretch + bend + measured contact law + core), Newton. mm, N.
   images: (m,n) -> mirror z if f(m,n) odd, + (m ax, n ay). jersey f=0, garter f=n, rib f=m, seed f=m+n."""
import sys, json, numpy as np, jax, jax.numpy as jnp
jax.config.update('jax_enable_x64', True)
F={'jersey':(0,0),'garter':(0,1),'rib':(1,0),'seed':(1,1)}
MN=[(m,n) for m in range(-2,3) for n in range(-3,4)]
class Cell:
    def __init__(s,pat,L,r,rc,B=.0708,k=.01149,p=2.94,EA=819.,N=64,own=1.0,mult=1.0,rho0=False):
        fm,fn=F[pat]; s.N=N; l0=L/N; s.L=L; b=2*r-2*rc; kk=k*(b if rho0 else 1.)*mult; sg=jnp.array([(-1.)**(fm*m+fn*n) for m,n in MN]); M=jnp.array(MN,float)
        idx=np.arange(N); off=np.abs(idx[:,None]-idx[None,:])*l0; ex=2.1*r
        mask=np.ones((len(MN),N,N))
        for q,(m,n) in enumerate(MN):
            if n==0: mask[q]=(np.abs((idx[:,None])-(idx[None,:]+m*N))*l0>ex)
        mask=jnp.asarray(mask)
        def ext(X,ax):
            zf=-1. if fm else 1.; sh=jnp.array([ax,0,0]); f=lambda Y,d:Y*jnp.array([1,1,zf])+d*sh
            return jnp.vstack([f(X[-1:],-1),X,f(X[:2],1)])
        def parts(v,ax,ay):
            X=v.reshape(N,3); Y=ext(X,ax); e=Y[1:]-Y[:-1]; l=jnp.sqrt((e*e).sum(1)); Es=.5*EA*((l[1:-1]-l0)**2/l0).sum()
            Es=Es+.5*EA*(l[-1]-l0)**2/l0*0
            e1,e2=e[:-1],e[1:]; kb=2*jnp.cross(e1,e2)/((l[:-1]*l[1:]+(e1*e2).sum(1))[:,None]); Eb=.5*B*(kb*kb).sum(1)[:N].sum()/l0
            Z=X[None]*jnp.stack([jnp.ones_like(sg),jnp.ones_like(sg),sg],1)[:,None,:]+jnp.stack([M[:,0]*ax,M[:,1]*ay,0*sg],1)[:,None,:]
            d=jnp.sqrt(((X[None,:,None]-Z[:,None])**2).sum(-1)+1e-20); x=(d-2*rc)/b; xc=jnp.clip(x,.05,1.); h=(xc**-p-1)/p
            Phi=b*b/p*((xc**(1-p)-1)/(p-1)-(1-xc))+h*b*b*(xc-jnp.minimum(x,xc)); core=jnp.maximum(0,2*rc-d)**2
            Ec=.5*(mask*(kk/b*Phi+2.*core)).sum()*l0*l0          # 1/2: every pair is seen from both stitches; 2 N/mm^4 stands for the stiff core
            return Es,Eb,Ec
        s.parts=jax.jit(parts); E=lambda u,ax,ay:sum(parts(u,ax,ay)); s.E=E
        s.gx=jax.jit(jax.grad(E,1)); s.gy=jax.jit(jax.grad(E,2))
        fx=lambda w,a:E(w[:-1],a,w[-1]); fy=lambda w,a:E(w[:-1],w[-1],a); f0=lambda w,a:E(w[:-2],w[-2],w[-1])
        s.fn={q:(jax.jit(f),jax.jit(jax.grad(f)),jax.jit(jax.hessian(f))) for q,f in dict(x=fx,y=fy,free=f0).items()}
    def solve(s,mode,w,a=0.,it=400,tol=1e-7):
        f,g,H=s.fn[mode]; w=np.array(w); e=float(f(w,a)); lam=1e-3
        for i in range(it):
            G=np.asarray(g(w,a)); 
            if np.abs(G).max()<tol: break
            W,V=np.linalg.eigh(np.asarray(H(w,a))); c=V.T@G; ok=False
            while lam<1e8:
                d=-V@(c/(np.abs(W)+lam)); m=np.abs(d).max(); d*=min(1,.15/m); e1=float(f(w+d,a))
                if np.isfinite(e1) and e1<e: ok=True; break
                lam=max(lam*8,1e-6)
            if not ok: break
            w=w+d; lam=max(lam/6,1e-9); de=e-e1; e=e1
            if de<1e-13*max(1,abs(e)): break
        return w,e,float(np.abs(np.asarray(g(w,a))).max()),i
def start(pat,N,c0=6,j0=6):
    d='D:/auxetic_project/webui/results/t-%s-12-sf/'%pat; A=np.loadtxt(d+'fab_axis.csv',delimiter=',',skiprows=1); m=json.load(open(d+'meta.json')); W,C=m['W'],m['C']
    X=A[A[:,0]==c0][:,1:4]; q=(len(X)-1)/12 if (len(X)-1)%12==0 else len(X)/12; a=int(round(j0*q)); b=int(round((j0+1)*q)); Y=X[a:b+1]
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))]; u=(np.arange(N))/N*t[-1]; Z=np.c_[[np.interp(u,t,Y[:,k]) for k in range(3)]].T
    return Z-[0,0,0],W,C,t[-1],(Y[0],Y[-1])
