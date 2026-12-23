import csv,json,numpy as np
R='D:/auxetic_project/webui/results/'
S=dict(jersey=(.587,.219),garter=(.606,.836),rib=(1.92,.538),seed=(.615,.629)); PN=dict(jersey=(.420,.412),garter=(.561,.177),rib=(.205,.289),seed=(.435,.165))
sets={'his fabric 12x12':{(p,q):'pb-%s-12-%s-sf'%(p,q) for p in ('garter','rib','seed') for q in ('course','wale')},
'Ne 10 final':{('jersey','course'):'pb-jersey-12-course-bc-m5',('jersey','wale'):'pb-jersey-12-wale-m5',('garter','course'):'pb-garter-12-course-m5',('garter','wale'):'pb-garter-12-wale-bw-m5-r300',('rib','course'):'pb-rib-12-course-m5',('rib','wale'):'pb-rib-12-wale-m5-r300',('seed','course'):'pb-seed-12-course-m5',('seed','wale'):'pb-seed-12-wale-m5-r300'}}
for n,D in sets.items():
    A,B=[],[]
    for (p,q),f in D.items():
        g=[r for r in csv.DictReader(l for l in open(R+f+'/nu_protocols.csv',encoding='utf8') if l[0]!='#')]; e=np.array([float(r['eps_grip']) for r in g]); w=np.array([float(r['eps_trans_waist']) for r in g])
        s=json.load(open(R+f+'/report_summary.json'))['singal_preconditioned']; i=int(np.argmin(abs(e-s['first_load_grip_strain']))); E=(1+e[i:])/(1+e[i])-1; T=(1+w[i:])/(1+w[i])-1; k=S[p][q=='wale']; m=E<=s['strain_range'][1]+1e-6
        nu=lambda m:-np.polyfit(E[m],T[m],1)[0]; a,b=nu(m),nu(m&(E<=k)); r=PN[p][q=='wale']; A.append(a-r); B.append(b-r); print('%-17s %-6s %-6s reported %.3f, my fit same range %.3f (to %.2f) | to the paper strain %.2f: %.3f (%d steps) | paper %.3f'%(n,p,q,s['nu'],a,s['strain_range'][1],k,b,(m&(E<=k)).sum(),r))
    for t,x in (('full range',A),('paper strain range',B)): x=np.array(x); print('   ',t,'inside %d of %d, RMS %.3f, mean %+.3f'%((abs(x)<=.15).sum(),len(x),np.sqrt((x**2).mean()),x.mean()))
