# python scripts/tools/interior_ratio.py <pull folder> [...]          (after stretch_report.py; REPORT_NOTES S12 23 Dec 20:18)
# ratio read INSIDE the piece at strain 0.1 / 0.2 / 0.4: plan distance between the stitch rows at 1/4 and 3/4 of the width (free of the side edges), middle third of the gauge
import sys,json,csv,os,re,glob,numpy as np
sys.path[:0]=['scripts/yarn_model','scripts']; import stretch_report as SR
R='webui/results/'
def load(p): return np.loadtxt(p,delimiter=',',skiprows=1)
def go(f):
    d=R+f; rec=json.load(open(d+'/stretch_summary.json')); q=json.load(open(d+'/report_summary.json')).get('singal_preconditioned') or {}
    ax=rec['axis']; tr=1-ax; rows=rec['rows']; A0=load(d+'/axis_grip0.000.csv'); mc=d+'/material_coords.csv'; Pb=load(mc)[:,1:4] if os.path.exists(mc) else SR.material_coords(A0,load(d+'/fab_axis.csv'))
    near,far=SR.grip_sets(Pb,ax,rec.get('grip_rows',1.0),rec['pitch_long']); free=~(near|far)&np.isfinite(Pb).all(1); s,t=Pb[:,ax],Pb[:,tr]; slo,shi=np.nanmin(s[free]),np.nanmax(s[free]); tlo,thi=np.percentile(t[free],[2,98]); w=thi-tlo; p=rec['pitch_trans']
    mid=free&(s>slo+(shi-slo)/3)&(s<shi-(shi-slo)/3); a,b=(mid&(abs(t-(tlo+x*w))<.5*p) for x in (.25,.75)); g=[r for r in csv.DictReader(l for l in open(d+'/nu_protocols.csv',encoding='utf8') if l[0]!='#')]; m=min(len(g),len(rows)); e=np.array([float(r['eps_grip']) for r in g[:m]]); c=np.array([bool(r['converged']) for r in rows[:m]]); i0=int(np.argmin(abs(e-q['first_load_grip_strain']))) if q.get('first_load_grip_strain') is not None else 0          # no loaded step before the first break: both columns count from rest
    fs={round(float(re.search(r'axis_grip(\d+\.\d+)',x).group(1)),3):x for x in glob.glob(d+'/axis_grip*.csv')}; W=np.full(m,np.nan)
    for i in range(m):
        x=fs.get(round(rows[i]['eps_grip'],3)); 
        if x is None or (1+e[i])/(1+e[i0])-1>.62: continue
        P=load(x)[:,1:4]; W[i]=abs(P[b][:,tr].mean()-P[a][:,tr].mean())
    o=[]; v=[]
    for z in (0,i0):
        E=(1+e[z:])/(1+e[z])-1; T=W[z:]/W[z]-1; k=np.isfinite(T); at=[float(-np.interp(x,E[k],T[k])/x) if x<=E[k][-1] else float('nan') for x in (.1,.2,.4)]; n=np.zeros(len(E),bool); n[1:]=(T[1:]>0)&c[z+1:]; i=int(np.argmin(abs(E-.1))); l=h=i
        if n[i]:
            while n[l-1]: l-=1
            while h+1<len(n) and n[h+1]: h+=1
        r=(h-l+1) if n[i] else 0; v.append(r>=3 and at[0]<0); o.append('%+.2f %+.2f %+.2f run%2d %s'%(*at,r,'NPR' if v[-1] else 'ppr'))
    print('%-29s rest: %s | first load: %s | width inside at rest %.2f of %.2f mm in the flat fabric'%(f,o[0],o[1],W[0],w/2),flush=True)
for f in sys.argv[1:]: go(f)
