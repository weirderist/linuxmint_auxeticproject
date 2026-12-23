import csv,json,numpy as np
src=open('nur.py').read(); i=src.index('sets='); j=src.index('for n,D in sets'); R='D:/auxetic_project/webui/results/'; exec(src[i:j]); PN=dict(jersey=(.420,.412),garter=(.561,.177),rib=(.205,.289),seed=(.435,.165))
for n,D in sets.items():
    A,B=[],[]
    for (p,q),f in D.items():
        g=[r for r in csv.DictReader(l for l in open(R+f+'/nu_protocols.csv',encoding='utf8') if l[0]!='#')]; S=[r for r in csv.DictReader(open(R+f+'/graphs_vs_force.csv',encoding='utf8')) if r['kind']=='step']; m=min(len(g),len(S)); e=np.array([float(r['eps_grip']) for r in g[:m]]); w=np.array([float(r['eps_trans_waist']) for r in g[:m]]); F=np.array([float(r['force_tared_N']) for r in S[:m]]); s=json.load(open(R+f+'/report_summary.json'))['singal_preconditioned']; k=next((x for x in range(m) if F[x]>11.613),m-1)+1; a=int(np.argmin(abs(e-s['first_load_grip_strain']))); r=PN[p][q=='wale']; o=[]
        for thr in (None,.01,.02,.05):
            x=0 if thr is None else next(y for y in range(m) if F[y]>thr*11.613); E=(1+e[x:k])/(1+e[x])-1; T=(1+w[x:k])/(1+w[x])-1; o.append(-np.polyfit(E,T,1)[0])
        A.append([v-r for v in o]); print('%-17s %-6s %-6s zero at step 0 %.3f | at 1 %% of the cap (in use) %.3f | 2 %% %.3f | 5 %% %.3f | paper %.3f | slack dropped %.2f'%(n,p,q,*o,r,e[a]))
    A=np.array(A); print('   inside / RMS for the four zeros:',[(int((abs(A[:,c])<=.15).sum()),round(float((A[:,c]**2).mean()**.5),3)) for c in range(4)])
