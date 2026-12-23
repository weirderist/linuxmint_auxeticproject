import sys,json,re,glob,csv,os,numpy as np
sys.path[:0]=['scripts/yarn_model','scripts']; from stretch_test import material_coords
def go(f,ax,paper):
    d='webui/results/'+f; s=json.load(open(d+'/stretch_summary.json')); G=[r for r in s['rows']]; F=np.array([r['force_N'] for r in G]); F=F-F[0]; e=np.array([r['eps_grip'] for r in G]); m=json.load(open(d+'/meta.json')); B0=np.loadtxt('webui/results/t-%s-12-sf/fab_axis.csv'%('garter' if 'garter' in f else 'seed'),delimiter=',',skiprows=1); per=m['W' if ax==0 else 'C']
    w=[];L=[];q=[]
    for x in e:
        A=np.loadtxt('%s/axis_grip%.3f.csv'%(d,x),delimiter=',',skiprows=1); A=A[A[:,0]>=0]; B=material_coords(A[:,:4],B0); P=A[:,1:4]; u=B[:,ax]/per; g=lambda a:P[abs(u-a)<.5].mean(0)[ax]; L.append(abs(g(8)-g(4))/4)
        k=abs(P[:,ax]-(P[:,ax].min()+P[:,ax].max())/2)<.06*np.ptp(P[:,ax]); w.append(np.ptp(P[k][:,1-ax]))
    w,L=np.array(w),np.array(L); i=int(np.argmax(F>.116)); E=(1+e)/(1+e[i])-1; T=w/w[i]-1; k=int(np.argmax(F>11.6)) if F.max()>11.6 else len(F)-1; fq=lambda q,y:round(float(np.interp(q,np.maximum.accumulate(F[i:k+1]/12),y[i:k+1])),2)
    print('%-28s strain at .05 .1 .2 .4 .9 N per row %s, at the limit %.2f (paper %s) | middle mm per stitch at 0.1, 0.9 N %s %s | mid-width nu %.3f to limit, not settled %d of %d'%(f,[fq(x,E) for x in (.05,.1,.2,.4,.9)],E[k],paper,fq(.1,L),fq(.9,L),-np.polyfit(E[i:k+1],T[i:k+1],1)[0],sum(not r['converged'] for r in G),len(G)))
for f,a,p in (('pb-garter-12-course-sf',0,.61),('x-why-garter-course-mu0',0,.61),('x-why-garter-course-core42',0,.61),('pb-seed-12-course-sf',0,.61),('x-why-seed-course-core43',0,.61),('pb-seed-12-wale-sf',1,.63),('x-why-seed-wale-mu0',1,.63)):
    if os.path.exists('webui/results/%s/stretch_summary.json'%f): (f.startswith('x-why-seed-wale') and go(f,a,p))
