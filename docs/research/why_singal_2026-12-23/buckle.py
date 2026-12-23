import re,csv,json,numpy as np
src=open('nur.py').read(); i=src.index('sets='); j=src.index('for n,D in sets'); R='D:/auxetic_project/webui/results/'; exec(src[i:j])
PN=dict(jersey=(.420,.412),garter=(.561,.177),rib=(.205,.289),seed=(.435,.165))
for n,D in sets.items():
    A,B=[],[]
    for (p,q),f in D.items():
        g=[r for r in csv.DictReader(l for l in open(R+f+'/nu_protocols.csv',encoding='utf8') if l[0]!='#')]; S=[r for r in csv.DictReader(open(R+f+'/graphs_vs_force.csv',encoding='utf8')) if r['kind']=='step']; m=min(len(g),len(S)); g,S=g[:m],S[:m]
        e=np.array([float(r['eps_grip']) for r in g]); w=np.array([float(r['eps_trans_waist']) for r in g]); h=np.array([float(r['eps_trans_midwidth']) for r in g]); F=np.array([float(r['force_tared_N']) for r in S]); s=json.load(open(R+f+'/report_summary.json'))['singal_preconditioned']; a=int(np.argmin(abs(e-s['first_load_grip_strain']))); k=next((x for x in range(a,m) if F[x]>11.613),m-1)+1
        E=(1+e[a:k])/(1+e[a])-1; T=(1+w[a:k])/(1+w[a])-1; H=(1+h[a:k])/(1+h[a])-1; nw,nh=-np.polyfit(E,T,1)[0],-np.polyfit(E,H,1)[0]; d=np.diff(w[a:k]); x=int(np.argmax(abs(d))); r=PN[p][q=='wale']; A.append(nw-r); B.append(nh-r)
        z=np.array([float(r['z_range']) for r in S])[a:k]
        print('%-17s %-6s %-6s nu waist %.3f, mid-width %.3f, paper %.3f | largest waist jump %.3f at grip %.2f; unsettled %d of %d; force drops %d; height start %.1f min %.1f end %.1f'%(n,p,q,nw,nh,r,d[x],e[a+x+1],sum(q_['converged']!='True' for q_ in S[a:k]),k-a,(np.diff(F[a:k])<-.05*F[a:k].max()).sum(),z[0],z.min(),z[-1]))
    for t,x in (('waist',A),('mid-width',B)): x=np.array(x); print('   ',t,'inside %d of %d RMS %.3f'%((abs(x)<=.15).sum(),len(x),(x**2).mean()**.5))
