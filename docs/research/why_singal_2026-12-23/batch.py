import sweep as S, sys, time, numpy as np
from cell import *
from run1 import P, relax0
JOBS=[l.split() for l in open(sys.argv[1]) if l.strip() and l[0]!='#']
for j in JOBS:
    pat,L,r,rc=j[0],*map(float,j[1:4]); o=dict(x.split('=') for x in j[4:]); N=int(o.pop('N',48)); lab=o.pop('lab',''); kw={k:float(v) for k,v in o.items()}; t=time.time()
    try:
        c=Cell(pat,L,r,rc,N=N,**kw); w,e,g,i=relax0(c,pat,N); es=[float(x) for x in c.parts(w[:-2],w[-2],w[-1])]
        print('== %s %s L %.2f r %.3f core %.3f %s: relaxed %.3f x %.3f mm, area %.2f, E %.3f (bend %.3f contact %.3f) grad %.1e'%(lab,pat,L,r,rc,kw,w[-2],w[-1],w[-2]*w[-1],e,es[1],es[2],g),flush=True)
        R=[S.pull(c,w,m,step=.3) for m in 'xy']; np.savez('cell_%s_L%.2f_r%.3f_c%.3f_%s.npz'%(pat,L,r,rc,lab),w=w,x=R[0],y=R[1]); print('  t %.0f s'%(time.time()-t),flush=True)
    except Exception as x: print('FAILED',j,repr(x)[:200],flush=True)
