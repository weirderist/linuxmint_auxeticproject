# TRUE quasi-static Coulomb friction in the periodic cell: per LOAD STEP an incremental potential mu Fn (sqrt(|ut|^2+eps^2)-eps), ut = tangential slip since the last CONVERGED step (no re-anchoring inside a step), Fn iterated twice.
import sys, time, numpy as np, glob; from cell import *; import run1
P=run1.P; Q=[.05,.1,.2,.4,.6,.968]
class FCell(Cell):
    def __init__(s,pat,L,r,rc,N=48,eps=.01,**kw):
        super().__init__(pat,L,r,rc,N=N,**kw); fm,fn=F[pat]; l0=L/N; b=2*r-2*rc; k=kw.get('k',.01149); p=kw.get('p',2.94)
        sg=jnp.array([(-1.)**(fm*m+fn*n) for m,n in MN]); M=jnp.array(MN,float); idx=np.arange(N); mask=np.ones((len(MN),N,N))
        for q,(m,n) in enumerate(MN):
            if n==0: mask[q]=(np.abs((idx[:,None])-(idx[None,:]+m*N))*l0>2.1*r)
        mask=jnp.asarray(mask); base=s.parts
        def rel(v,ax,ay):
            X=v.reshape(N,3); Z=X[None]*jnp.stack([jnp.ones_like(sg),jnp.ones_like(sg),sg],1)[:,None,:]+jnp.stack([M[:,0]*ax,M[:,1]*ay,0*sg],1)[:,None,:]; return X[None,:,None]-Z[:,None]
        def normal(v,ax,ay):
            D=rel(v,ax,ay); d=jnp.sqrt((D**2).sum(-1)+1e-20); x=(d-2*rc)/b; h=(jnp.clip(x,.05,1.)**-p-1)/p*b; return mask*(k/b*h+4.*jnp.maximum(0,2*rc-d))*l0*l0, D/d[...,None]
        s.rel=jax.jit(rel); s.normal=jax.jit(normal)
        def E(u,ax,ay,D0,nr,Fn,mu):
            D=rel(u,ax,ay)-D0; t=D-(D*nr).sum(-1,keepdims=True)*nr; return sum(base(u,ax,ay))+.5*mu*(Fn*(jnp.sqrt((t*t).sum(-1)+eps*eps)-eps)).sum()
        fx=lambda w,a,*f:E(w[:-1],a,w[-1],*f); fy=lambda w,a,*f:E(w[:-1],w[-1],a,*f)
        s.ff={q:(jax.jit(f),jax.jit(jax.grad(f)),jax.jit(jax.hessian(f)),jax.jit(jax.grad(f,1))) for q,f in dict(x=fx,y=fy).items()}
    def fsolve(s,mode,w,a,f,it=60,tol=2e-6):
        fu,g,H,ga=s.ff[mode]; h=s.fn[mode]; keep=s.fn; s.fn={mode:(lambda w,a:fu(w,a,*f),lambda w,a:g(w,a,*f),lambda w,a:H(w,a,*f))}
        try: w,e,gr,i=s.solve(mode,w,a,it=it,tol=tol)
        finally: s.fn=keep
        return w,float(ga(w,a,*f)),gr,i
def fpull(c,w0,mode,mu,step=.3,fmax=.968):
    n=len(w0)-2; q0='xy'.index(mode); a0,o0=(w0[-2],w0[-1]) if mode=='x' else (w0[-1],w0[-2]); w=np.r_[w0[:n],o0]; a=a0; R=[(a0,o0,0.)]; ge=lambda w,a:(w[:-1],a,w[-1]) if mode=='x' else (w[:-1],w[-1],a); t=time.time()
    while len(R)<90 and time.time()-t<400:
        D0=c.rel(*ge(w,a)); Fn,nr=c.normal(*ge(w,a)); an=a+step; v=w.copy(); X=v[:n].reshape(-1,3); X[:,q0]*=an/a
        for k in range(2): v,Fo,gr,i=c.fsolve(mode,v,an,(D0,nr,Fn,mu)); Fn=.5*(Fn+c.normal(*ge(v,an))[0]) if k==0 else Fn
        a,w=an,v; R.append((a,w[-1],Fo))
        if Fo>fmax: break
        if Fo>.35*fmax: step=min(step,.1)
    R=np.array(R); e,t2=R[:,0]/a0-1,R[:,1]/o0-1; Fm=np.maximum.accumulate(R[:,2]); f=lambda q,y:round(float(np.interp(q,Fm,y)),2)
    print('   mu %.2f %s: length %s | strain %s | nu line %.3f | L-l %.2f | last F %.2f, steps %d, %.0f s'%(mu,mode,[f(q,R[:,0]) for q in Q],[f(q,e) for q in Q],-np.polyfit(e,t2,1)[0],c.L-f(.968,R[:,0]),R[-1,2],len(R),time.time()-t),flush=True); return R
P['garter']=(13.7,.795,.42)
if __name__=='__main__':
    for pat in sys.argv[1].split(','):
        L,r,_=P[pat]; f=glob.glob('cell_%s_L%.2f*_c0.321_*.npz'%(pat,L)); 
        c=FCell(pat,L,r,.321); 
        if f: w=np.load(f[0])['w']
        else: w=c.solve('free',(lambda z:np.r_[(z[0]-z[0].mean(0)).ravel(),z[1],z[2]])(start(pat,48)))[0]
        print('== %s L %.2f relaxed %.2f x %.2f'%(pat,L,w[-2],w[-1]),flush=True)
        for mode in sys.argv[3]:
            for mu in map(float,sys.argv[2].split(',')): R=fpull(c,w,mode,mu); np.save('fricL_%s_%s_%.2f.npy'%(pat,mode,mu),R)
