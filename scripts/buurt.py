"""Zet de buurpanden (3DBAG lod 2.2, lokaal/buurt_3dbag.json) om naar lokaal/buurt.npz voor de renders. Draaien met de python van FreeCAD (shapely)."""
import json,os,sys,numpy as np,shapely
from shapely.geometry import Polygon
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R+'/lokaal'); from lok import lok
B=json.load(open(R+'/lokaal/buurt_3dbag.json')); D=[];K=[];I=[]
for n,o in enumerate(B):
    _v=np.array(o['v']); _x,_y=lok(_v[:,0],_v[:,1])
    if _x.min()<1<_x.max() and _y.min()<-5 and _y.max()>5 and np.ptp(_y)<26: print('eigen pand weg',o['id'],_x.min(),_x.max(),_y.min(),_y.max()); continue
    v=np.array(o['v']); x,y=lok(v[:,0],v[:,1]); P=np.c_[x,y,v[:,2]-5.6]
    b=o['b']; shells=b if isinstance(b[0][0][0],list) else [b]; vals=o['sem']['values']; vals=vals if isinstance(vals[0],list) else [vals]; sf=[q['type'] for q in o['sem']['surfaces']]
    for sh,va in zip(shells,vals):
        for f,si in zip(sh,va):
            t=sf[si] if si is not None else 'WallSurface'
            if t=='GroundSurface': continue
            a=P[f[0]]; nrm=sum(np.cross(a[i]-a[0],a[(i+1)%len(a)]-a[0]) for i in range(len(a))); L=np.linalg.norm(nrm)
            if L<1e-3: continue
            nrm=nrm/L; u=np.cross([0,0,1],nrm) if abs(nrm[2])<.99 else np.array([1.,0,0]); u=u/np.linalg.norm(u); w=np.cross(nrm,u); pr=lambda q:[((p-a[0])@u,(p-a[0])@w) for p in q]
            G=Polygon(pr(a),[pr(P[h]) for h in f[1:]]); G=G if G.is_valid else G.buffer(0)
            for g in getattr(G,'geoms',[G]):
                if g.geom_type!='Polygon' or g.area<.01: continue
                for d in shapely.constrained_delaunay_triangles(g).geoms:
                    c=np.array(shapely.geometry.polygon.orient(d).exterior.coords)[:3]; D.append([a[0]+q[0]*u+q[1]*w for q in c]); K.append(0 if t=='WallSurface' else 2 if nrm[2]>.96 else 1); I.append(n)
D=np.array(D,np.float32); np.savez_compressed(R+'/lokaal/buurt.npz',t=D,k=np.array(K,np.uint8),i=np.array(I,np.uint16)); print(D.shape,D.reshape(-1,3).min(0),D.reshape(-1,3).max(0))
c=D.mean(1); m=(c[:,0]>-4)&(c[:,0]<10)&(c[:,1]>-9)&(c[:,1]<9); print('binnen terrein',m.sum(),[(B[j]['id'],c[m&(np.array(I)==j)].mean(0).round(1).tolist()) for j in np.unique(np.array(I)[m])])
