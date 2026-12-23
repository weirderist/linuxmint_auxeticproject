import numpy as np,glob
S=dict(jersey=(.587,.219),garter=(.606,.836),rib=(1.92,.538),seed=(.615,.629)); PN=dict(jersey=(.420,.412),garter=(.561,.177),rib=(.205,.289),seed=(.435,.165)); D=[];Df=[]
for p in S:
    for q,k in enumerate('xy'):
        f=glob.glob('fric*_%s_%s_0.50.npy'%(p,k))
        if not f: continue
        R=np.load(f[-1]); e,t=R[:,0]/R[0,0]-1,R[:,1]/R[0,1]-1; fit=lambda K:-np.polyfit(*(lambda g:(g,np.interp(g,e,t)))(np.linspace(0,min(K,e[-1]),60)),1)[0]; a,b=fit(9),fit(S[p][q]); D.append(b-PN[p][q]); Df.append(a-PN[p][q])
        print('%-7s %s mu 0.5 cell: nu to force limit (strain %.2f) %.3f, to the paper strain %.2f: %.3f, paper %.3f'%(p,k,e[-1],a,S[p][q],b,PN[p][q]))
for n,x in (('to the force limit',Df),('to the paper strain',D)): x=np.array(x); print(n,'inside %d of %d, RMS %.3f'%((abs(x)<=.15).sum(),len(x),(x**2).mean()**.5))
