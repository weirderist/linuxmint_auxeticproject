import numpy as np,glob
S=dict(jersey=(.587,.219),garter=(.606,.836),rib=(1.92,.538),seed=(.615,.629)); PN=dict(jersey=(.420,.412),garter=(.561,.177),rib=(.205,.289),seed=(.435,.165))
for f in sorted(glob.glob('cell_*_L*.npz')):
    z=np.load(f); p=f.split('_')[1]; o=[]
    for k,q in (('x',0),('y',1)):
        R=z[k]; e,t=R[:,0]/R[0,0]-1,R[:,1]/R[0,1]-1; g=np.linspace(0,min(S[p][q],e[-1]),60); u=np.interp(g,e,t); F=np.interp(S[p][q],e,R[:,2])
        o.append('%s: nu to the paper strain %.2f: %.3f (paper %.3f); force/row there %.2f N (0.97); local nu %s'%(k,S[p][q],-(g*u).sum()/(g*g).sum(),PN[p][q],F,np.round(-np.gradient(u,g)[[2,20,40,57]],2)))
    print(f[5:-4],*o,sep='\n    ')
