# crossing law check: force between two straight crossed yarns at distance d, our law, by core; and resolution of the clasp
import numpy as np
def Fx(d,r,rc,k=.01149,p=2.94,ds=.01):
    s=np.arange(-2*r,2*r,ds); S,T=np.meshgrid(s,s); D=np.sqrt(d*d+S*S+T*T); b=2*r-2*rc; x=np.clip((D-2*rc)/b,.05,1); h=k/p*(x**-p-1); return (h*d/D).sum()*ds*ds
for nm,r,rc in (('jersey',.655,.321),('garter',.795,.321),('garter fit',.795,.42),('seed',.745,.321),('seed fit',.745,.43)):
    g=np.linspace(2*rc+.06*(2*r-2*rc),2*r,60); F=np.array([Fx(d,r,rc) for d in g]); print(nm,'axis distance mm at 0.1, 0.3, 1, 2 N:',[round(float(np.interp(-q,-F,g)),3) for q in (.1,.3,1,2)],'solid 2rc',2*rc)
