import h5py,numpy as np
D=dict(cotton='../singal_raw/cotton_%s_%s.h5',acrylic='acr/acrylic_%s_%s.h5'); q=[.05,.2,.9]; dn=[];ds=[]
for y in D:
  for p in ('Stockinette','Garter','Rib','Seed'):
    for a in 'XY':
        H=h5py.File(D[y]%(p,a),'r'); px=float(np.ravel(H['clampSize'])[0]); O=[]
        for v in sorted((v for v in H if v.startswith('video')),key=lambda v:int(v[5:])):
            T=np.array(H[v]['traj'],float); L=np.hypot(*(T[-1]-T[-2])); W=np.hypot(*(T[0]-T[1])); F=np.ravel(np.array(H[v]['forces'],float)); n=min(len(F),len(L)); L,W,F=L[:n],W[:n],F[:n]; ok=np.isfinite(L)&np.isfinite(W)&np.isfinite(F); L,W,F=L[ok],W[ok],F[ok]
            e,t=L/L[0]-1,W/W[0]-1; O.append([L[0]/px,W[0]/px,e.max(),-np.polyfit(e,t,1)[0]]+[np.interp(x,np.maximum.accumulate(F/31),e) for x in q])
        O=np.array(O); m=O[1:].mean(0); dn.append(O[0,3]-m[3]); ds.append(O[0,2]/m[2]-1); print('%-8s %-11s %s run 1 / mean of the others: start length %.2f / %.2f, waist %.2f / %.2f, strain at 30 N %.2f / %.2f, nu %.3f / %.3f, strain at .05 .2 .9 N %s / %s; spread of nu among the others %.3f'%(y,p,a,O[0,0],m[0],O[0,1],m[1],O[0,2],m[2],O[0,3],m[3],np.round(O[0,4:],2),np.round(m[4:],2),O[1:,3].std()))
print('run 1 against the others: nu RMS %.3f, strain at 30 N RMS %.0f %%'%(np.sqrt(np.mean(np.square(dn))),100*np.sqrt(np.mean(np.square(ds)))))
