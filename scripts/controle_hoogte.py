"""Vergelijkt de bovenkant van het model met de laserhoogtemeting. Gebruik: controle_hoogte.py map_met_lok.py"""
import sys,os,json; import numpy as np; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.abspath(sys.argv[1]))
from lok import H
Z=np.load(R+'/renders/scene.npz'); x0,y0,st=-5,-11,.25; nx,ny=68,88; z=np.full((ny,nx),-1.)
for i,(k,kl) in enumerate(json.loads(str(Z['meta']))):
    if kl.startswith(('steen','lei0','lei1','lei2','rbak','kbak')): continue
    for m in Z['m%d'%i]:
        T=(((Z['v%d'%i]@m[:3,:3].T)+m[:3,3])/1000)[Z['f%d'%i]]
        for t in T:
            a,b=int((t[:,0].min()-x0)//st),int((t[:,0].max()-x0)//st)+2; c,d=int((t[:,1].min()-y0)//st),int((t[:,1].max()-y0)//st)+2
            X,Y=np.meshgrid(np.arange(max(a,0),min(b,nx)),np.arange(max(c,0),min(d,ny)))
            if not X.size: continue
            px,py=x0+X*st,y0+Y*st; (x1,y1,z1),(x2,y2,z2),(x3,y3,z3)=t; D=(y2-y3)*(x1-x3)+(x3-x2)*(y1-y3)
            if abs(D)<1e-6: continue
            l=((y2-y3)*(px-x3)+(x3-x2)*(py-y3))/D; q=((y3-y1)*(px-x3)+(x1-x3)*(py-y3))/D; w=1-l-q; ok=(l>=0)&(q>=0)&(w>=0); z[Y[ok],X[ok]]=np.maximum(z[Y[ok],X[ok]],(l*z1+q*z2+w*z3)[ok])
gx,gy=np.meshgrid(x0+np.arange(nx)*st,y0+np.arange(ny)*st); L=H(gx,gy)-5.6; e=z-L; m=(L>3)&(z>3)
for nm,s in(('toren zuid',np.hypot(gx,gy+6.35)<3.3),('toren noord',np.hypot(gx+.25,gy-6.4)<3.3),('dwarskap',(gx>1.3)&(gx<4)&(abs(gy)<2.5)),('vleugel',(gx>4.5)&(gx<9.2)&(gy>-2.8)&(gy<2.9)),('aanbouw',(gx>4.5)&(gx<9.5)&(gy>3.8)&(gy<5.2))):
    q=e[m&s]; print('%-12s mediaan %+.2f m, 80%% binnen %.2f m, n=%d'%(nm,np.median(q),np.percentile(abs(q),80),len(q)))
