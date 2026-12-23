# Ne 10 cell: same Newton cell, contact law = Neckar as in relax_solver.outer_law (mu0 0.373), k_out = YARN_EC / (2 r)
import sys, numpy as np, cell, time; from cell import *; import run1, sweep as S
GLx,GLw=np.polynomial.legendre.leggauss(8)
class NeCell(Cell):
    def __init__(s,pat,L,N=48,r=.18205,mu0=.3731,B=9.97e-3,EA=122.8,Ec=.78):
        rc=r*(mu0/.8)**.5; super().__init__(pat,L,r,rc,B=B,EA=EA,N=N); fm,fn=F[pat]; l0=L/N; c=2*r; kout=Ec/c; mm=.8
        g=lambda m:m**3/(1-(m/mm)**3)**3; u0=1-(mu0/mm)**3; Nn=(3*mu0**2/u0**3+9*mu0**5/(mm**3*u0**4))*mu0/c; dlo=c*mu0/(.97*mm); hs=lambda q:(g(mu0*c/q)-g(mu0))/Nn
        sg=jnp.array([(-1.)**(fm*m+fn*n) for m,n in MN]); M=jnp.array(MN,float); idx=np.arange(N); mask=np.ones((len(MN),N,N))
        for q,(m,n) in enumerate(MN):
            if n==0: mask[q]=(np.abs((idx[:,None])-(idx[None,:]+m*N))*l0>2.1*r)
        mask=jnp.asarray(mask); old=s.parts
        def Ec_(X,ax,ay):
            Z=X[None]*jnp.stack([jnp.ones_like(sg),jnp.ones_like(sg),sg],1)[:,None,:]+jnp.stack([M[:,0]*ax,M[:,1]*ay,0*sg],1)[:,None,:]
            d=jnp.sqrt(((X[None,:,None]-Z[:,None])**2).sum(-1)+1e-20); dc=jnp.clip(d,dlo,c); hf=.5*(c-dc); Phi=hf*sum(w*hs(dc+hf*(x+1)) for x,w in zip(GLx,GLw))+hs(dlo)*jnp.maximum(0,dlo-d)
            return .5*(mask*(kout*Phi+200.*jnp.maximum(0,2*rc-d)**2)).sum()*l0*l0
        def parts(v,ax,ay): a,b,_=old(v,ax,ay); return a,b,Ec_(v.reshape(N,3),ax,ay)
        s.parts=jax.jit(parts); E=lambda u,ax,ay:sum(parts(u,ax,ay)); s.gx=jax.jit(jax.grad(E,1)); s.gy=jax.jit(jax.grad(E,2))
        fx=lambda w,a:E(w[:-1],a,w[-1]); fy=lambda w,a:E(w[:-1],w[-1],a); f0=lambda w,a:E(w[:-2],w[-2],w[-1])
        s.fn={q:(jax.jit(f),jax.jit(jax.grad(f)),jax.jit(jax.hessian(f))) for q,f in dict(x=fx,y=fy,free=f0).items()}
PN=dict(jersey=(.420,.412),garter=(.561,.177),rib=(.205,.289),seed=(.435,.165)); PE=dict(jersey=(.587,.219),garter=(.606,.836),rib=(1.92,.538),seed=(.615,.629))
for pat,L in dict(jersey=6.07,garter=5.96,seed=7.39,rib=6.86).items():
    if len(sys.argv)>1 and pat not in sys.argv[1].split(','): continue
    t=time.time(); N=48; c=NeCell(pat,L); Z,W,C,l,_=start(pat,N); q=L/l; Z=(Z-Z.mean(0))*q; w,e,g,i=c.solve('free',np.r_[Z.ravel(),W*q,C*q]); print('== Ne10 %s L %.2f relaxed %.3f x %.3f area/L2 %.4f grad %.0e'%(pat,L,w[-2],w[-1],w[-2]*w[-1]/L/L,g),flush=True)
    for q,m in enumerate('xy'):
        n=len(w)-2; a0=w[-2] if m=='x' else w[-1]; o0=w[-1] if m=='x' else w[-2]; v=np.r_[w[:n],o0]; a=a0; R=[(a0,o0,0.)]; st=.04*a0
        while len(R)<120:
            a+=st; u=v.copy(); X=u[:n].reshape(-1,3); X[:,q]*=a/(a-st); u,e,g,i=c.solve(m,u,a,it=150); z=(u[:-1],a,u[-1]) if m=='x' else (u[:-1],u[-1],a); Fo=float((c.gx if m=='x' else c.gy)(*z)); R.append((a,u[-1],Fo)); v=u
            if Fo>.968: break
            if Fo>.15: st=.02*a0
        R=np.array(R); e,t2=R[:,0]/R[0,0]-1,R[:,1]/R[0,1]-1; Fm=np.maximum.accumulate(R[:,2]); fit=lambda k:-np.polyfit(*(lambda g:(g,np.interp(g,e,t2)))(np.linspace(0,k,60)),1)[0]
        ek=lambda f:float(np.interp(f,Fm,e)); np.savez('ne10_%s_%s.npz'%(pat,m),R=R,w=w)
        print('   %s: strain at 0.145 / 0.968 N per row %.2f / %.2f (paper %.2f), L-l %.2f; nu to 0.968 N %.3f, to 0.145 N %.3f, to paper strain %.3f | paper %.3f'%(m,ek(.145),ek(.968),PE[pat][q],L-R[-1,0],fit(ek(.968)),fit(ek(.145)),fit(min(e[-1],PE[pat][q])),PN[pat][q]),flush=True)
    print('   t %.0f'%(time.time()-t),flush=True)
