"""wale_height.py - mean height of each wale column of a relaxed piece after the rigid turn (Kabsch onto the built frame) and the best-fit plane are removed (S6, H-TM per-wale fold test). Usage: python scripts/tools/wale_height.py <relaxed folder>"""
import sys, numpy as np, json
sys.path.insert(0,'scripts/yarn_model')
from stretch_test import align_rotation
from stretch_report import material_coords
f=sys.argv[1]; meta=json.load(open(f+'/meta.json')); W=meta.get('structure',{}).get('W') or meta['W']
A=np.loadtxt(f+'/relaxed_axis.csv',delimiter=',',skiprows=1); F=np.loadtxt(f+'/fab_axis.csv',delimiter=',',skiprows=1)
B=material_coords(A,F); X=A[:,1:4]; Q=align_rotation(X,B); Y=(X-X.mean(0))@Q.T
# remove best-fit plane (z = a x + b y + c) and a quadratic bowl in x only along courses? keep simple: plane
M=np.c_[Y[:,0],Y[:,1],np.ones(len(Y))]; c=np.linalg.lstsq(M,Y[:,2],rcond=None)[0]; z=Y[:,2]-M@c
col=np.floor((B[:,0]-B[:,0].min())/W).astype(int)
h=[z[col==k].mean() for k in range(col.max()+1)]
print('mean height per wale column (mm, plane removed, + = face side of the build):'); print(' '.join('%d:%+.2f'%(k,v) for k,v in enumerate(h)))
