import numpy as np
PN=dict(jersey=(.420,.412),garter=(.561,.177),rib=(.205,.289),seed=(.435,.165)); D=[]
for p in PN:
    for q,d in enumerate('xy'):
        R=np.load('ne10_%s_%s.npz'%(p,d))['R']; e,t=R[:,0]/R[0,0]-1,R[:,1]/R[0,1]-1; g=np.linspace(0,e[-1],60); D.append(-np.polyfit(g,np.interp(g,e,t),1)[0]-PN[p][q])
D=np.array(D); print('Ne 10 infinite frictionless cell to 0.968 N per row: errors',np.round(D,2),'inside',(abs(D)<=.15).sum(),'RMS %.3f'%(D**2).mean()**.5)
