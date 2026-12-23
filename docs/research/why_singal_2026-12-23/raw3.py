# spacings, free stitches, clamp distance at the force limit, L - l at the limit, for both yarns of the paper (runs 2..n)
import h5py,numpy as np,glob
Lc=dict(cotton=dict(Stockinette=12.28,Garter=16.05,Rib=17.94,Seed=17.32),acrylic=dict(Stockinette=11.28,Garter=10.55,Rib=16.10,Seed=15.67))
Ac=dict(cotton=dict(Stockinette=7.49,Garter=7.00,Rib=8.81,Seed=11.81),acrylic=dict(Stockinette=7.74,Garter=7.98,Rib=8.50,Seed=10.70))
D=dict(cotton='../singal_raw/cotton_%s_%s.h5',acrylic='acr/acrylic_%s_%s.h5')
for y in Lc:
    for p in Lc[y]:
        H={a:h5py.File(D[y]%(p,a),'r') for a in 'XY'}; px={a:float(np.ravel(H[a]['clampSize'])[0]) for a in H}; fb={a:float(np.ravel(H[a]['fabricSize'])[0])/px[a] for a in H}
        c=38.1; W,C=fb['Y']*c/31,fb['X']*c/31; o=[]
        for a,s in (('X',W),('Y',C)):
            V=sorted((v for v in H[a] if v.startswith('video')),key=lambda v:int(v[5:])); L0,L1,Fm,W0=[],[],[],[]
            for v in V:
                T=np.array(H[a][v]['traj'],float)/px[a]*c; L=np.hypot(*(T[-1]-T[-2])); F=np.ravel(np.array(H[a][v]['forces'],float)); n=min(len(F),len(L)); L,F=L[:n],F[:n]; ok=np.isfinite(L)&np.isfinite(F); L,F=L[ok],F[ok]
                L0.append(L[0]); L1.append(L.max()); Fm.append(F.max()); w=np.hypot(*(T[0]-T[1])) if len(T)>=4 else np.array([np.nan]); W0.append(w[0]/fb['X' if a=='X' else 'Y']/c)
            n=np.mean(L0[1:])/s; o.append('%s: spacing %.2f, start %s mm (run 1 first), n free %.1f, end %.0f mm, l_lock %.2f, L-l %.2f, waist0 %.2f, Fmax %.0f'%(a,s,np.round(L0,0).astype(int).tolist(),n,np.mean(L1[1:]),np.mean(L1[1:])/n,Lc[y][p]-np.mean(L1[1:])/n,np.nanmean(W0[1:]),np.mean(Fm)))
        print(y,p,'clamp %.1f px %s'%(c,[round(v) for v in px.values()])); [print('    ',q) for q in o]
print('\nwith ONE clamp of 38.1 mm; relaxed spacing from the waist of the free part (first frame of runs 2..n)')
for y in Lc:
    for p in Lc[y]:
        H={a:h5py.File(D[y]%(p,a),'r') for a in 'XY'}; px={a:float(np.ravel(H[a]['clampSize'])[0]) for a in H}; o={}
        for a in 'XY':
            V=sorted((v for v in H[a] if v.startswith('video')),key=lambda v:int(v[5:]))[1:]; A,B,WW=[],[],[]
            for v in V:
                T=np.array(H[a][v]['traj'],float)/px[a]*38.1; L=np.hypot(*(T[-1]-T[-2])); A.append(L[0]); B.append(np.nanmax(L)); WW.append(np.hypot(*(T[0]-T[1]))[0] if len(T)>=6 or y=='acrylic' or 1 else np.nan)
            o[a]=(np.mean(A),np.mean(B),np.nanmean(WW)/31,float(np.ravel(H[a]['fabricSize'])[0])/px[a]*38.1/31)
        W,C=o['Y'][2],o['X'][2]; Wc,Cc=o['Y'][3],o['X'][3]; L=Lc[y][p]
        print('%-8s %-11s wale %.2f (clamp %.2f), course %.2f (clamp %.2f), area waist %.2f clamp %.2f, paper %.2f | n free X %.1f Y %.1f | end X %.0f Y %.0f mm | l_x lock %.2f, L-l %.2f | l_y lock %.2f, L-2l %.2f'%(y,p,W,Wc,C,Cc,W*C,Wc*Cc,Ac[y][p],o['X'][0]/Wc,o['Y'][0]/Cc,o['X'][1],o['Y'][1],o['X'][1]/25,L-o['X'][1]/25,o['Y'][1]/22,L-2*o['Y'][1]/22))
