import sys,time,json; from run1 import *
Q=[.05,.1,.2,.4,.6,.968]
def pull(c,w0,mode,step=.15,fmax=.968,lab=''):
    n=len(w0)-2; ax0,ay0=w0[-2],w0[-1]; a0=ax0 if mode=='x' else ay0; o0=ay0 if mode=='x' else ax0; w=np.r_[w0[:n],o0]; a=a0; R=[(a0,o0,0.)]; st=step
    while len(R)<150:
        a+=st; v=w.copy(); X=v[:n].reshape(-1,3); X[:,0 if mode=='x' else 1]*=a/(a-st)
        v,e,g,i=c.solve(mode,v,a,it=150); u=(v[:-1],a,v[-1]) if mode=='x' else (v[:-1],v[-1],a); F=float((c.gx if mode=='x' else c.gy)(*u)); R.append((a,v[-1],F)); w=v
        if F>fmax: break
        if F>.3*fmax: st=min(st,.08)
        if F>.6*fmax: st=.04
    R=np.array(R); e,t=R[:,0]/a0-1,R[:,1]/o0-1; F=np.maximum.accumulate(R[:,2]); m=R[:,2]<=fmax*1.05
    f=lambda q,y:float(np.interp(q,F,y)); nu=-float((e[m]*t[m]).sum()/(e[m]**2).sum()); nf=-np.polyfit(e[m],t[m],1)[0]
    # d_min: closest distance between yarns at the end
    print('  %s pull %s: length mm at F/row %s = %s'%(lab,mode,Q,[round(f(q,R[:,0]),2) for q in Q]),flush=True); print('     strain %s | nu fit %.3f (free line %.3f) | L-l %.2f'%([round(f(q,e),2) for q in Q],nu,nf,c.L-f(.968,R[:,0])),flush=True)
    return R
if __name__=='__main__':
    pats=sys.argv[1].split(','); cores=sys.argv[2].split(','); N=int(sys.argv[3]) if len(sys.argv)>3 else 64
    for pat in pats:
        L,r,rf=P[pat]
        for q in cores:
            rc=rf if q=='fit' else float(q); t=time.time(); c=Cell(pat,L,r,rc,N=N); w,e,g,i=relax0(c,pat,N); es=[float(x) for x in c.parts(w[:-2],w[-2],w[-1])]
            print('== %s core %.3f relaxed %.3f x %.3f mm, area %.2f, E %.3f (bend %.3f contact %.3f) grad %.1e'%(pat,rc,w[-2],w[-1],w[-2]*w[-1],e,es[1],es[2],g),flush=True)
            R=[pull(c,w,m) for m in 'xy']; np.savez('cell_%s_%.3f_%d.npz'%(pat,rc,N),w=w,x=R[0],y=R[1]); print('  t %.0f s'%(time.time()-t),flush=True)
