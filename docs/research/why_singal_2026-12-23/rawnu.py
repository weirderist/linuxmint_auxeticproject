import h5py,numpy as np
PN=dict(cotton=dict(Stockinette=(.420,.412),Garter=(.561,.177),Rib=(.205,.289),Seed=(.435,.165)),acrylic=dict(Stockinette=(.444,.430),Garter=(.481,.150),Rib=(.208,.294),Seed=(.471,.138)))
D=dict(cotton='../singal_raw/cotton_%s_%s.h5',acrylic='acr/acrylic_%s_%s.h5')
err={}
for y in PN:
    for p in PN[y]:
        for q,a in enumerate('XY'):
            H=h5py.File(D[y]%(p,a),'r'); Es,Ts=[],[]
            for v in sorted((v for v in H if v.startswith('video')),key=lambda v:int(v[5:]))[1:]:
                T=np.array(H[v]['traj'],float); L=np.hypot(*(T[-1]-T[-2])); W=np.hypot(*(T[0]-T[1])); F=np.ravel(np.array(H[v]['forces'],float)); n=min(len(F),len(L)); 
                ok=np.isfinite(L[:n])&np.isfinite(W[:n]); L,W=L[:n][ok],W[:n][ok]; Es.append(L/L[0]-1); Ts.append(W/W[0]-1)
            e,t=np.concatenate(Es),np.concatenate(Ts); o=-(e*t).sum()/(e*e).sum(); f,ic=np.polyfit(e,t,1); 
            # equal weight in strain
            g=np.linspace(0,min(x.max() for x in Es),80); u=np.mean([np.interp(g,*(lambda i:(x[i],s[i]))(np.argsort(x))) for x,s in zip(Es,Ts)],0); oo=-(g*u).sum()/(g*g).sum(); ff=np.polyfit(g,u,1)[0]
            r=PN[y][p][q]; Z=dict(origin_frames=o,free_frames=-f,origin_grid=oo,free_grid=-ff); [err.setdefault((y,k),[]).append(v-r) for k,v in Z.items()]
            print('%-8s %-11s %s paper %.3f | '%(y,p,a,r)+', '.join('%s %.3f'%kv for kv in Z.items())+' | intercept %.3f'%ic)
for k,v in err.items(): print(k,'RMS deviation from the printed table %.3f'%np.sqrt(np.mean(np.square(v))))
