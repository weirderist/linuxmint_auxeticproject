import sys,time; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] if '/' in sys.argv[0] else '.')
from cell import *
P=dict(jersey=(12.28,.655,.310),garter=(16.05,.795,.420),rib=(17.94,.69,.405),seed=(17.32,.745,.430))
RC=.321
def relax0(c,pat,N,jj=6):
    Z,W,C,l,(a,b)=start(pat,N,j0=jj); 
    print(pat,'closure',np.round(b-a,3),'W,C',round(W,3),round(C,3),'len',round(l,2),flush=True)
    Z=Z.copy(); Z[:,0]-=Z[:,0].mean(); Z[:,1]-=Z[:,1].mean(); w=np.r_[Z.ravel(),W,C]
    return c.solve('free',w)
if __name__=='__main__':
    for pat in sys.argv[1:]:
        L,r,rf=P[pat]; t=time.time(); c=Cell(pat,L,r,RC); w,e,g,i=relax0(c,pat,64); es=[float(x) for x in c.parts(w[:-2],w[-2],w[-1])]
        print(pat,'rc',RC,'relaxed ax %.3f ay %.3f area %.2f E %.4f'%(w[-2],w[-1],w[-2]*w[-1],e),'parts',np.round(es,4),'grad',g,'it',i,'t',round(time.time()-t,1),flush=True)
