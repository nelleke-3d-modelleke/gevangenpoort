"""Gevangenpoort / Lievevrouwepoort, Bergen op Zoom (ca. 1335, stadszijde ca. 1497) - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. mm; x = oost (stadszijde), y = noord, z = 0 straat (NAP + 5,6 m); oorsprong = midden tussen de torens, 5 graden gedraaid t.o.v. RD.
[L] laserhoogtemeting AHN + BAG-omtrek, [K] plattegrond DBNL (schaalstok 10 m), [P] foto's (+-0,3 m), [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Gevangenpoort'
exec(compile(open(ROOT+'/scripts/gereedschap.py').read(),'gereedschap.py','exec'))
S_,N_,O_,W_=(0,-1,0),(0,1,0),(1,0,0),(-1,0,0)
TOR={'zuid':(0,-6350),'noord':(-250,6400)}      # hart torens [L]
R0,R1,ZT=4080,3820,14200                        # straal voet en top, muurhoogte [L][K]
XE,YS,YN,ZW=10900,-3200,3300,13600              # stadszijde: gevel, zijmuren, goot [L][K]
rich=lambda a:(math.cos(math.radians(a)),math.sin(math.radians(a)),0)   # 0 = oost, 90 = noord, 180 = west
straal=lambda z:R0+(R1-R0)*z/ZT
def achtspits(lagen_):
    """veelvlak uit achthoeken [(halve breedte, z)], met vlakke zijden"""
    o=[[(p.x,p.y,p.z) for p in oct_pts(h,h*(math.sqrt(2)-1),z)] for h,z in lagen_]
    return veelvlak([o[0],o[-1]]+[(a[i],a[(i+1)%8],b[(i+1)%8],b[i]) for a,b in zip(o,o[1:]) for i in range(8)])
# ---------------------------------------------------------------- torens
# openingen per toren: (hoek, z onder, z boven, halve breedte, soort) [P]
OPEN={'noord':[(a,12950,13900,270,'raam') for a in(180-60,180-6,180+51)]+[(a,12500,13800,45,'spleet') for a in(180-33,180+24)]+[(180+40,7350,8800,200,'tralie'),(180-20,7450,9050,45,'spleet'),(180-26,1200,2500,45,'spleet'),(75,12950,13900,270,'raam'),(70,7450,9050,45,'spleet')],
      'zuid':[(a,12950,13900,270,'raam') for a in(180-57,180,180+50)]+[(a,12500,13800,45,'spleet') for a in(180-28,180+25)]+[(180-50,7850,8650,190,'tralie'),(180+5,7450,9050,45,'spleet'),(180+15,1000,2400,45,'spleet'),(180+63,7450,8900,45,'spleet'),(285,12950,13900,270,'raam')]}
def pp(P,y0,y1):
    """shapely-vlak(ken) in x,z als prisma van y0 tot y1"""
    r=[]
    for g in getattr(P,'geoms',[P]):
        if g.geom_type!='Polygon' or g.area<50: continue
        w=[Part.makePolygon([V(x,y0,z) for x,z in q.coords]) for q in[g.exterior]+list(g.interiors)]; r.append(Part.Face(w).extrude(V(0,y1-y0,0)))
    return comp(r)
def bpv(w,ztop,h,zb,rond=False): return Polygon([(p.x,p.z) for p in boog(w,ztop,h,zb,rond=rond).discretize(90)])
def ringen(P,maten):
    """geleed profiel rond opening P: maten = [(van, tot, y voor, y achter)]"""
    return [pp(P.buffer(b).difference(P.buffer(a) if a else P.buffer(-4)).intersection(sbox(-9e4,0,9e4,9e4)),y0,y1) for a,b,y0,y1 in maten]

GT='1 Torens/'; TS={}
for nm,(cx,cy) in TOR.items():
    c=V(cx,cy,0); s=Part.makeCone(R0,R1,ZT,c).fuse([Part.makeCone(R0+190,R0+170,560,c),Part.makeCone(R0+170,R0-5,160,c+V(0,0,560))])
    cut=[]; dic={'raam':[],'tralie':[],'spleet':[]}
    for a,z0,z1,w,so in OPEN[nm]:
        r=straal(z0); m=plaats(rich(a),cx+r*rich(a)[0],cy+r*rich(a)[1]); dic[so].append((m,z0,z1,w)); cut.append(_tr(box(-w,w,-300,420,z0,z1),m))
        if so=='spleet': cut.append(_tr(box(-130,130,-300,420,(z0+z1)/2-45,(z0+z1)/2+45),m))
    TS[nm]=(s.cut(cut),cut,dic)
def kegelstenen(nm,cx,cy,a0,a1,z1,openg,groep):
    """natuursteenlagen op een kegelvormige toren, van hoek a0 tot a1 (graden)"""
    st=[[] for _ in range(5)]; rad=math.pi/180; Rm=R0; r=random.Random(int(cy)); gaten=shapely.union_all([sbox((a*rad)*Rm-w-25,z0-25,(a*rad)*Rm+w+25,z_+25) for a,z0,z_,w,_ in openg]+[sbox((a*rad)*Rm-150,(z0+z_)/2-65,(a*rad)*Rm+150,(z0+z_)/2+65) for a,z0,z_,w,so in openg if so=='spleet'])
    for za,zb in zip(lagen,lagen[1:]):
        if za<740 or zb>z1: continue
        x=a0*rad*Rm-r.uniform(0,400)
        while x<a1*rad*Rm:
            L=r.uniform(180,470); p=sbox(max(x,a0*rad*Rm)+6,za+6,min(x+L,a1*rad*Rm)-6,zb-6) if x+L>a0*rad*Rm+40 and x<a1*rad*Rm-40 else None; x+=L
            if p is None: continue
            ps=[p]
            if p.intersects(gaten): q=p.difference(gaten); ps=[g for g in getattr(q,'geoms',[q]) if g.geom_type=='Polygon' and g.area>1500]
            h=17+r.uniform(-9,9); t=min(4,int(r.triangular(0,5,1.7)))
            for g in ps:
                co=np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]
                def f(k,d): an=k[:,0]/Rm; rr=R0+(R1-R0)*k[:,1]/ZT+d; return np.c_[cx+rr*np.cos(an),cy+rr*np.sin(an),k[:,1]]
                a_,b_=f(co,-3),f(co,h); m=len(co)
                if g.convex_hull.area-g.area<1: st[t]+=[(b_[0],b_[i],b_[i+1]) for i in range(1,m-1)]
                else:
                    for d in shapely.constrained_delaunay_triangles(g).geoms: st[t].append(tuple(f(np.array(shapely.geometry.polygon.orient(d).exterior.coords)[:3],h)))
                for i in range(m): j=(i+1)%m; st[t]+=[(a_[i],a_[j],b_[j]),(a_[i],b_[j],b_[i])]
    for i,t in enumerate(st): mesh('Toren %s - natuursteen %d'%(nm,i+1),t,groep,'steen%d'%i)
kegelstenen('noord',*TOR['noord'],-25,275,ZT-120,OPEN['noord'],GT+'Metselwerk'); kegelstenen('zuid',*TOR['zuid'],85,375,ZT-120,OPEN['zuid'],GT+'Metselwerk')
rg=random.Random(9)                             # plintblokken en kraagstenen onder de goot [P]
for nm,(cx,cy) in TOR.items():
    q=[]; w0,w1=(85,375) if nm=='zuid' else (-25,275)
    for z0,z1,R_ in((0,190,R0+196),(190,375,R0+190),(375,560,R0+182)):
        a_=w0
        while a_<w1: d=rg.uniform(4,8.5); q.append((a_+.12,a_+d-.12,z0+6,z1-6,R_+rg.uniform(0,12))); a_+=d
    t=[]
    for a0,a1,z0,z1,R_ in q:
        P_=lambda a,z,r_=R_:(cx+r_*math.cos(math.radians(a)),cy+r_*math.sin(math.radians(a)),z); am=(a0+a1)/2
        t+=[(P_(x0,z0),P_(x1,z0),P_(x1,z1)) for x0,x1 in((a0,am),(am,a1))]+[(P_(x0,z0),P_(x1,z1),P_(x0,z1)) for x0,x1 in((a0,am),(am,a1))]
    mesh('Toren %s - plintblokken'%nm,t,GT+'Metselwerk','steen2')
    zet('Toren %s - kraagstenen'%nm,comp([_tr(box(-95,95,-75,60,ZT-230,ZT-20),plaats(rich(a),cx+straal(ZT)*rich(a)[0],cy+straal(ZT)*rich(a)[1])) for a in np.arange(w0+3,w1-2,5.8)]),GT+'Metselwerk','steen2')
log('torens')

# ---------------------------------------------------------------- middendeel en stadszijde
GW='2 Westzijde (veldzijde)/'; GO='3 Stadszijde/'
ZL,ZM=10650,14900                                # lijst onderste muur en bovenmuur [L][P]
binnen=fuse([TS[k][0] for k in TS])
gang=pr(boog(1850,5650,2350,-50),-20000,20000).copy(); 
def door(s0,x0,x1): q=pr(s0,0,x1-x0); return _tr(q,plaats(W_,x0,0)) if True else q     # naar oost
g1=door(boog(1650,5050,2050,-50),-300,700); g2=door(boog(1850,5650,2350,-50),700,11200)
mid=prisma([(-100,-4300),(4500,-4300),(4500,3300),(3000,3300),(3000,4300),(-100,4300)],0,ZL).fuse([box(900,1500,-5200,4800,ZL-10,ZM),prisma([(900,-5200),(4200,-5200),(4200,3300),(3000,3300),(3000,4800),(900,4800)],ZL-10,14250)]); zuidm=prisma([(900,-6500),(3300,-7900),(5250,-3100),(900,-3100)],0,14300)
WM=plaats(W_,-100,0); WB=plaats(W_,900,0)
rw=[(WM,e*1080,7200,8050,240) for e in(-1,1)]+[(WB,e*1480,11950,12800,260) for e in(-1,1)]
niw=_tr(pr(boog(290,7350,420,5950),-50,380),WM)
kern=mid.fuse(zuidm).cut([g1,g2,niw]+[_tr(box(u-w,u+w,-50,380,z0,z1),m) for m,u,z0,z1,w in rw])
kern=kern.cut([Part.makeCone(R0-60,R1-60,ZT,V(*TOR[k],0)) for k in TOR]); zet('Middendeel - muren',kern,GW+'Metselwerk','voeg')
for k in TOR: zet('Toren %s - romp'%k,TS[k][0].cut([g1,g2]),GT+'Metselwerk','voeg')
vlw=Part.Face(Part.makePolygon([V(x,0,z) for x,z in((-3300,0),(3300,0),(3300,ZL-260),(-3300,ZL-260),(-3300,0))])).cut([Part.Face(boog(1950,5350,2200,-50)),Part.Face(boog(480,7560,560,5800))]+[Part.Face(Part.makePolygon([V(x,0,z) for x,z in((u-w-130,z0-130),(u+w+130,z0-130),(u+w+130,z1+130),(u-w-130,z1+130),(u-w-130,z0-130))])) for m,u,z0,z1,w in rw[:2]])
vlb=Part.Face(Part.makePolygon([V(x,0,z) for x,z in((-3300,ZL+500),(3300,ZL+500),(3300,ZM),(-3300,ZM),(-3300,ZL+500))])).cut([Part.Face(Part.makePolygon([V(x,0,z) for x,z in((u-w,z0),(u+w,z0),(u+w,z1),(u-w,z1),(u-w,z0))])) for m,u,z0,z1,w in rw[2:]])
def naar(sh,m): return [(_f if _f.normalAt(0,0).y<0 else _f.reversed()) for _f in sh.Faces],m
def bekleed(nm,sh,m,g,soort): stenen_k(nm,[_tr(f,m) for f in naar(sh,m)[0]],g,soort=soort)
bekleed('Westmuur',vlw,WM,GW+'Metselwerk','steen'); bekleed('Westmuur boven',vlb,WB,GW+'Metselwerk','steen')
stenen_k('Aansluiting zuidtoren',[f for f in zuidm.Faces if f.normalAt(0,0).x>.3 and abs(f.normalAt(0,0).z)<.1],GO+'Metselwerk')
# booglijst poort (natuursteenblokken), kozijnen, baksteen fries [P]
blk=[]; 
for w,zt,h,m in((1650,5050,2050,WM),):
    ringv=pr(boog(w+330,zt+400,h+230,-10),-45,60).cut(pr(boog(w,zt,h,-60),-60,80)); blk.append(_tr(ringv,m))
for m,u,z0,z1,w in rw: blk.append(_tr(box(u-w-130,u+w+130,-28,60,z0-130,z1+130).cut(box(u-w,u+w,-60,80,z0,z1)),m))
blk.append(_tr(pr(boog(470,7550,560,5830),-60,60).cut(pr(boog(290,7350,420,5950),-80,80)).fuse(box(-520,520,-170,60,5690,5830)),WM))
zet('Westzijde - omlijstingen',comp(blk),GW+'Lijstwerk','lijst')
zet('Westzijde - bakstenen tandfries',_tr(comp([box(-2600+i*330,-2470+i*330,-60,30,ZL-430,ZL-150) for i in range(16)]),WM),GW+'Lijstwerk','bak1'); zet('Westzijde - druiplijst',box(-190,900,-2650,2700,ZL-150,ZL),GW+'Lijstwerk','lijst')
# ramen
def raampje(w,z0,z1,kx,kz): return comp([box(-w,w,150,200,z0,z1).cut(box(-w+45,w-45,140,210,z0+45,z1-45))]+[box(-w+2*w*i/kx-12,-w+2*w*i/kx+12,155,195,z0,z1) for i in range(1,kx)]+[box(-w,w,155,195,z0+(z1-z0)*i/kz-12,z0+(z1-z0)*i/kz+12) for i in range(1,kz)])
def traliewerk(w,z0,z1,n,k): return comp([box(-w+2*w*(i+.5)/n-11,-w+2*w*(i+.5)/n+11,60,82,z0,z1) for i in range(n)]+[box(-w,w,56,86,z0+(z1-z0)*(i+.5)/k-9,z0+(z1-z0)*(i+.5)/k+9) for i in range(k)])
rm=[m for d in TS.values() for m,z0,z1,w in d[2]['raam']]; reeks('Torenraam - kozijn',raampje(270,12950,13900,3,4),rm,GT+'Ramen','wit'); reeks('Torenraam - glas',box(-270,270,175,180,12950,13900),rm,GT+'Ramen','glas'); 
for nm,d in TS.items():
    for i,(m,z0,z1,w) in enumerate(d[2]['tralie']): zet('Toren %s - tralieraam'%nm,_tr(comp([traliewerk(w,z0,z1,4,5)]),m),GT+'Ramen','ijzer'); zet('Toren %s - tralieraam glas'%nm,_tr(box(-w,w,300,310,z0,z1),m),GT+'Ramen','glas')
rl=[m*schuif(u,0,z0) for m,u,z0,z1,w in rw]; reeks('Westzijde - raam kozijn',raampje(240,0,850,3,3),rl,GW+'Ramen','wit'); reeks('Westzijde - raam glas',box(-240,240,175,180,0,850),rl,GW+'Ramen','glas')

reeks('Westzijde - raam tralies',traliewerk(240,0,850,4,4),rl,GW+'Ramen','ijzer'); zet('Westzijde - uitstekende steen',_tr(comp([box(-170,170,-110,40,9250,9420),box(-30,110,-90,40,8990,9250)]),WM),GW+'Lijstwerk','steen2')
# stadszijde: bakstenen vleugel met trapgevel [L][K][P]
GE=plaats(O_,XE,(YS+YN)/2); hb=(YN-YS)/2
tr=[(1850,17600),(1420,18300),(1000,19000),(620,19700),(400,20400)]      # trappen: halve breedte, hoogte
re_=[(hb,0),(hb,ZW),(1850,ZW+2300)]                                       # rechterhelft silhouet
for (w,z),nx in zip(tr,tr[1:]+[None]): re_+=[(w,z)]+([(nx[0],z)] if nx else [])
sil=re_+[(-x,z) for x,z in re_[::-1]]
gev=Part.Face(Part.makePolygon([V(x,0,z) for x,z in sil+sil[:1]]))
KR=[(e*1620,7550,10000,640) for e in(-1,1)]; GR=(0,12950,15200,640); HS=(0,16650,17850,390)
rh=lambda u,z0,z1,w,d=0:Part.Face(Part.makePolygon([V(a,0,b) for a,b in((u-w-d,z0-d),(u+w+d,z0-d),(u+w+d,z1+d),(u-w-d,z1+d),(u-w-d,z0-d))]))
op_=[pr(boog(1850,5650,2350,-60),-50,900),pr(boog(330,7750,520,6350),-50,420)]+[box(u-w,u+w,-50,420,z0,z1) for u,z0,z1,w in KR+[GR,HS]]
gw=gev.extrude(V(0,650,0)).cut(op_)
vl=box(4300,XE-640,YS,YN,0,ZW).cut(g2)
zet('Stadsgevel - muur',_tr(gw,GE),GO+'Metselwerk','bakvoeg'); zet('Vleugel - zijmuren',vl,GO+'Metselwerk','bakvoeg')
gz=gev.cut([Part.Face(boog(2200,6080,2560,-60)),Part.Face(boog(540,8000,690,6200))]+[rh(u,z0,z1,w,120) for u,z0,z1,w in KR+[GR]]+[rh(*HS)])
# speklagen: natuursteenbanden boven 13,2 m
zb_=[14500.,14950.]; rs=random.Random(14)
while zb_[-1]<20150: zb_.append(zb_[-1]+rs.choice((225,225,300,300,375)))
def strook(x0,x1,z,d0):                          # rij Ledestenen, hier en daar met baksteen gelapt
    q=([],[]); x=x0
    while x<x1-40: L=min(rs.uniform(190,430),x1-x); q[1 if rs.random()<.16 else 0].append(box(x+5,x+L-5,-d0-rs.uniform(0,6),20,z+4,z+82)); x+=L
    return q
zak=gz.extrude(V(0,60,0)); zak.translate(V(0,-30,0)); S1=[];S2=[]
for z in zb_: a_,b_=strook(-hb,hb,z,14); S1+=a_; S2+=b_
zet('Stadsgevel - speklagen',_tr(comp(S1).common(zak),GE),GO+'Natuursteen','steen2'); zet('Stadsgevel - baksteen in speklagen',_tr(comp(S2).common(zak),GE),GO+'Natuursteen','kbak0')
bz=gz.cut([rh(0,z,z+86,hb+10) for z in zb_]); bekleed('Stadsgevel',bz,GE,GO+'Metselwerk','bak')
stenen_k('Vleugel zuidmuur',[rechthoek(S_,(0,YS,0),5100,XE-360,0,ZW)],GO+'Metselwerk',soort='bak'); stenen_k('Vleugel noordmuur',[rechthoek(N_,(0,YN,0),-XE+360,-3300,4000,ZW)],GO+'Metselwerk',soort='bak')
# natuurstenen hoekblokken, blokken rond ramen en boog
hk=[]; r=random.Random(5)
for e in(-1,1):
    z=300; k=0
    while z<10700:
        a=360 if k%2 else 210; hk.append(_tr(box(min(e*hb,e*(hb-a)),max(e*hb,e*(hb-a)),-22,20,z,z+230),GE)); y=YN if e>0 else YS; q=570-a; hk.append(box(XE-q,XE+20,min(y,y+e*22),max(y,y+e*22),z,z+230)); z+=r.choice((300,300,520)); k+=1
def blokrand(u,z0,z1,w):
    q=[box(u-w-120,u+w+120,-24,30,z1,z1+190),box(u-w-170,u+w+170,-90,30,z0-130,z0)]
    for e in(-1,1):
        z=z0; k=0
        while z<z1-60: a=260 if k%2 else 130; zz=min(z+245,z1); q.append(box(min(u+e*w,u+e*(w+a)),max(u+e*w,u+e*(w+a)),-20,30,z,zz-8)); z=zz; k+=1
    return q
hk+=[_tr(b,GE) for t in KR+[GR] for b in blokrand(*t)]
Rb=(1850**2+2350**2)/(2*1850); a_=math.atan2(2350,Rb-1850)          # radiale blokken poortboog
bkb=[]
for e in(-1,1):
    for i in range(26):
        t=a_*(i+.5)/26; q=box(-72,72,-24,30,0,(400 if i%3 else 330)); q.rotate(V(0,0,0),V(0,1,0),90-math.degrees(t) if e>0 else -(90-math.degrees(t))); q.translate(V(e*(1850-Rb+Rb*math.cos(t)),0,3300+Rb*math.sin(t))); (hk if i%3==0 or i>23 else bkb).append(_tr(q,GE))
    for i in range(14): hk.append(_tr(box(min(e*1850,e*(2080+110*(i%2))),max(e*1850,e*(2080+110*(i%2))),-24,30,60+i*230,60+i*230+(218 if i%4 else 200)),GE))
zet('Stadsgevel - poortboog baksteen',comp(bkb),GO+'Metselwerk','kbak1')
nis_=bpv(330,7750,520,6230); hk+=[_tr(k_.common(box(-900,900,-300,400,6231,9000)),GE) for k_ in ringen(nis_,[(0,45,70,300),(45,85,-20,300),(85,130,40,300)])]+[_tr(box(e*375-45,e*375+45,-70,60,6230,6420),GE) for e in(-1,1)]
hk.append(_tr(pr(boog(530,7990,690,6230),-50,60).cut(pr(boog(330,7750,520,6350),-80,80)).fuse(box(-580,580,-190,60,6090,6230)),GE))
for (w,z),nx in zip(tr,tr[1:]+[(0,0)]): hk+=[_tr(box(min(e*w,e*nx[0])-(40 if e<0 else 0),max(e*w,e*nx[0])+(40 if e>0 else 0),-45,695,z,z+90),GE) for e in(-1,1)]
zet('Stadsgevel - natuursteen blokken en lijsten',comp(hk),GO+'Natuursteen','steen2')
# kruisvensters, traliewerk, hijsluik
kv=[box(-55,55,90,230,0,2450),box(-640,640,90,230,1500,1610)]; KM=[GE*schuif(u,0,z0) for u,z0,z1,w in KR]; reeks('Kruisvenster - natuursteen kruis',comp(kv),KM,GO+'Vensters','lijst')
rr=[]; gl=[box(-640,640,200,206,0,2450)]
for e in(-1,1):
    for z0,z1,k in((0,1500,5),(1610,2450,3)):
        q=raampje(290,z0,z1,3,k); q.translate(V(e*347,0,0)); rr.append(q)
reeks('Kruisvenster - ramen',comp(rr),KM,GO+'Vensters','wit'); reeks('Kruisvenster - glas',comp(gl),KM,GO+'Vensters','glas')
q=traliewerk(GR[3],GR[1],GR[2],9,8); zet('Groot venster - tralies',_tr(q,GE),GO+'Vensters','ijzer'); zet('Groot venster - glas',_tr(box(-640,640,300,310,GR[1],GR[2]),GE),GO+'Vensters','glas')
u,z0,z1,w=HS; q=[box(-w-60,-w+20,-420,60,z0-60,z1+40),box(w-20,w+60,-420,60,z0-60,z1+40),box(-w-60,w+60,-420,60,z0-120,z0-40)]; q=[b.cut(box(-w-70,w+70,-380,-60,z0+150,z1-150)) for b in q]
q+=[Part.Face(Part.makePolygon([V(a,-520,b) for a,b in((-w-150,z1+20),(0,z1+360),(w+150,z1+20),(-w-150,z1+20))])).extrude(V(0,600,0)),box(-40,40,-900,100,z1-140,z1-60)]
zet('Hijsluik - houten kap',_tr(comp(q),GE),GO+'Vensters','hout'); zet('Hijsluik - opening',_tr(box(-w,w,340,350,z0,z1),GE),GO+'Vensters','zwart')
# arkeltorens op de hoeken [K][P]
GA=GO+'Arkeltorens'; a=930; b=a*.4142; ZA,ZB=11350,17700; AK=[schuif(10250,y,0) for y in((YS+YN)/2-2520,(YS+YN)/2+2520)]
ar=octp(a,b,ZA,ZB); reeks('Arkeltoren - romp',ar,AK,GA,'bakvoeg')
co=[octp(280+i*110,(280+i*110)*.4142,10650+i*115,10650+(i+1)*115+2,340+i*110,(340+i*110)*.4142) for i in range(6)]+[octp(a+60,b+25,ZA-20,ZA+90)]; reeks('Arkeltoren - kraagsteen',comp(co),AK,GA,'lijst')
rk=random.Random(4); ring8=[]; z=ZA+120; k=0
while z<ZB-150:
    h_=rk.choice((75,75,150)); hoekc=fuse([Part.makeCylinder(rk.uniform(130,300),h_,V(p.x,p.y,z)) for p in oct_pts(a,b,0) if rk.random()<.78]); ring8.append(octp(a+17,b+7,z,z+h_).cut(octp(a-30,b-12,z-5,z+h_+5)).common(hoekc)); z+=h_+rk.choice((150,225,225,300)); k+=1
reeks('Arkeltoren - hoekblokken',comp(ring8),AK,GA,'steen2')
bf=[f for f in ar.Faces if abs(f.normalAt(0,0).z)<.1]
stenen_k('Arkeltoren',bf,GA,AK,'bak')
sp=octp(a+140,b+58,ZB,ZB+110); reeks('Arkeltoren - gootlijst',sp,AK,GA,'wit'); sp=achtspits([(a+150,ZB+110),(45,19650)]); reeks('Arkeltoren - leien spits',sp,AK,GA,'leidonker')
stenen_k('Arkeltoren - spits',[f for f in sp.Faces if .1<f.normalAt(0,0).z<.98],GA,AK,'lei'); reeks('Arkeltoren - piron',comp([buis((0,0,19600),(0,0,20250),16),Part.makeSphere(70,V(0,0,19900))]),AK,GA,'lood')
# luiken met zwart-wit zigzagmotief (sinds de restauratie 2014-15) [P]
def luik(w,h):
    pl_=box(-w,w,-45,-8,0,h); ban=[]
    for i in range(-1,int(h/(w*.5))+1):
        z=i*w*.62; ban.append(Part.Face(Part.makePolygon([V(x,-52,zz) for x,zz in((-w,z),(0,z+w*.55),(w,z),(w,z+w*.31),(0,z+w*.86),(-w,z+w*.31),(-w,z))])).extrude(V(0,10,0)))
    return pl_,comp(ban).common(box(-w,w,-60,-30,0,h))
wit,zw=luik(270,850); ps=[]
for i,y in enumerate((-2520,2520)):
    e=-1 if i==0 else 1
    for ang,z in((0,13900),(e*45,13900),(e*90,13900),(e*45,16500),(0,16500)): n=rich(ang); d=a if ang%90==0 else (a+b)/math.sqrt(2); ps.append(plaats(n,10250+n[0]*(d+14),(YS+YN)/2+y+n[1]*(d+14),z))
reeks('Luik - wit',wit,ps,GA,'wit'); reeks('Luik - zigzag',zw,ps,GA,'zwart')
log('stadszijde')

# ---------------------------------------------------------------- aanbouw noordzijde (trap) [L][K]
G='4 Aanbouw trap'; pa=[(3000,3300),(10350,3300),(10100,5550),(3000,6100)]
sch=lambda x:4050+(10250-x)*.925
vv=[(x,y,0) for x,y in pa]; vt=[(x,y,sch(x)) for x,y in pa]
an=veelvlak([vv,vt]+[(vv[i],vv[(i+1)%4],vt[(i+1)%4],vt[i]) for i in range(4)]) if False else None
bas=prisma(pa,0,12000); wig=profiel([(3300,-10),(6200,-10),(6200,20000),(3300,20000)],3000,10400)
sn=Part.Face(Part.makePolygon([V(2000,0,sch(2000)),V(11000,0,sch(11000)),V(11000,0,20000),V(2000,0,20000),V(2000,0,sch(2000))])).extrude(V(0,9000,0))
an=bas.cut(sn).cut([Part.makeCone(R0-60,R1-60,ZT,V(*TOR['noord'],0))]); n1=V(10100-10350,5550-3300,0); 
DP=App.Matrix(); dn=V(5550-3300,10350-10100,0); dn.normalize(); DP=plaats((dn.x,dn.y,0),10225,4425)
an=an.cut([_tr(box(-500,500,-100,250,0,2150),DP)]); zet('Aanbouw - muren',an,G,'bakvoeg')
stenen_k('Aanbouw',[f for f in an.Faces if f.Surface.TypeId=='Part::GeomPlane' and abs(f.normalAt(0,0).z)<.05 and (f.normalAt(0,0).x>.9 or f.normalAt(0,0).y>.9) and f.CenterOfMass.y>3400 and f.Area>5e5],G,soort='bak')
dk=bas.cut(sn.copy()) if False else Part.Face(Part.makePolygon([V(x,y,sch(x)+20) for x,y in((3000,3300),(10520,3300),(10250,5750),(3000,6300),(3000,3300))])).extrude(V(0,0,90)).cut(Part.makeCone(R0+10,R1+10,ZT,V(*TOR['noord'],0)))
zet('Aanbouw - leien dak',dk,G,'leidonker'); stenen_k('Aanbouw - dak',[f for f in dk.Faces if .3<f.normalAt(0,0).z<.98],G,soort='lei')
zet('Aanbouw - loodslabbe',comp([staaf((10560,3420,sch(10560)+130),(4300,3420,sch(4300)+130),180,60),staaf((10330,5700,sch(10330)+130),(4300,6080,sch(4300)+130),150,60)]).common(box(3000,12000,3300,7000,0,20000)).cut(Part.makeCone(R0+10,R1+10,ZT,V(*TOR['noord'],0))),G,'lood'); zet('Aanbouw - deur',_tr(comp([box(-500,500,120,170,0,2150)]+[box(-500+i*200-8,-500+i*200+8,105,125,0,2150) for i in range(6)]),DP),G,'deurgroen'); zet('Aanbouw - latei',_tr(box(-620,620,-25,60,2150,2350),DP),G,'lijst')

# ---------------------------------------------------------------- daken
G='5 Daken/'; TOP=20300; HT=3950
def spits(cx,cy):
    q=achtspits([(HT-60,ZT-10),(HT,ZT+110),(HT-600,ZT+900),(40,TOP)]); q.translate(V(cx,cy,0)); return q
zad=profiel([(-3300,0),(0,0),(0,1),(-3300,1)],0,1) if False else veelvlak([[(650,-5400,14900),(2000,-5400,16900),(4900,-5400,14250)],[(650,5000,14900),(2000,5000,16900),(4900,5000,14250)],[(650,-5400,14900),(2000,-5400,16900),(2000,5000,16900),(650,5000,14900)],[(4900,-5400,14250),(2000,-5400,16900),(2000,5000,16900),(4900,5000,14250)],[(650,-5400,14900),(4900,-5400,14250),(4900,5000,14250),(650,5000,14900)]])
ym=(YS+YN)/2; a1,b1=(YS-170,ZW),(YN+170,ZW); zr=18800; xr=3900; xf=xr-(zr-ZW)/1.55; xe=XE-600
vlg=veelvlak([[(xf,*a1),(xe,*a1),(xe,ym,zr),(xr,ym,zr)],[(xf,*b1),(xe,*b1),(xe,ym,zr),(xr,ym,zr)],[(xf,*a1),(xf,*b1),(xr,ym,zr)],[(xe,*a1),(xe,*b1),(xe,ym,zr)],[(xf,*a1),(xe,*a1),(xe,*b1),(xf,*b1)]]).common(box(1500,20000,-9000,9000,0,30000))
vlg=vlg.cut([prisma([(10250+(a+5)*math.cos(math.radians(22.5+45*i))/math.cos(math.pi/8),y+ym+(a+5)*math.sin(math.radians(22.5+45*i))/math.cos(math.pi/8)) for i in range(8)],10000,ZB) for y in(-2520,2520)])
zad=zad.cut(box(3150,6000,3450,6000,0,30000)); dak=spits(*TOR['zuid']).fuse([spits(*TOR['noord']),zad,vlg]); zet('Leien daken',dak,G+'Leien','leidonker')
lz=lambda s:[f for f in s.Faces if f.Surface.TypeId=='Part::GeomPlane' and .1<f.normalAt(0,0).z<.985]
stenen_k('Leien daken',lz(dak),G+'Leien',soort='lei')
ls=profiel([(0,0),(1,0),(1,1)],0,1) if False else _tr(profiel([(-130,ZL),(1000,ZL),(1000,ZL+620),(-130,ZL+60)],-2750,2700),plaats(W_,-60,0)); zet('Westzijde - lessenaarsdakje',ls,G+'Leien','leidonker'); stenen_k('Westzijde - lessenaarsdakje',lz(ls),G+'Leien',soort='lei')
kp=[]
for k,(cx,cy) in TOR.items():
    o=[[p+V(cx,cy,0) for p in oct_pts(h,h*.4142,z)] for h,z in((HT,ZT+110),(HT-600,ZT+900),(40,TOP))]
    for i in range(8): kp+=[buis(o[0][i],o[1][i],45),buis(o[1][i],o[2][i],45)]
    kp+=[Part.makeCone(150,30,500,V(cx,cy,TOP-150)),buis((cx,cy,TOP),(cx,cy,TOP+900),22),Part.makeSphere(95,V(cx,cy,TOP+560))]
kp+=[buis((2000,-3600,16900),(2000,3600,16900),60),buis((xr,ym,zr),(xe,ym,zr),60)]
zet('Hoekkepers, nokken en pirons (lood)',comp(kp),G+'Lood','lood')
gl=[buis((4900,y,ZW-60),(XE-700,y,ZW-60),75) for y in(YS-200,YN+200)]+[buis((5300,YS-90,300),(5300,YS-90,ZW-100),50)]; zet('Goten en regenpijp',comp(gl),G+'Lood','lood')
# dakkapellen op de torens met zigzagluik [P]
pk=[]
for k,ang in(('noord',188),('zuid',225)):
    n=rich(ang); cx,cy=TOR[k]; z=15650; d=HT-600-(z-ZT-900)/(TOP-ZT-900)*(HT-640); pk.append(plaats(n,cx+n[0]*d,cy+n[1]*d,z))
q=box(-330,330,-80,900,-60,900); f=Part.Face(Part.makePolygon([V(x,-190,z) for x,z in((-430,900),(430,900),(0,1330),(-430,900))])).extrude(V(0,1300,0))
reeks('Torendakkapel - kast',q,pk,G+'Dakkapellen','wit'); reeks('Torendakkapel - kapje',f.fuse(Part.makeCone(35,8,420,V(0,-120,1290))),pk,G+'Dakkapellen','lood'); lk=[m*schuif(0,-80,10) for m in pk]; reeks('Torendakkapel - luik wit',wit,lk,G+'Dakkapellen','wit'); reeks('Torendakkapel - luik zigzag',zw,lk,G+'Dakkapellen','zwart')
zet('Stadsgevel - windvaan',comp([buis((XE-300,ym,20450),(XE-300,ym,21500),16),box(XE-300,XE+80,ym-8,ym+8,21180,21400)]),G+'Lood','goud')

# ---------------------------------------------------------------- beelden, valhek, straat
exec(compile(open(ROOT+'/scripts/beelden.py').read(),'beelden.py','exec'))
mesh('Beeld stadszijde - zittende Maria met kind',maria_zittend(),'6 Beelden','lijst',[GE*schuif(0,170,6232)]); mesh('Beeld veldzijde - Maria met kind',maria_staand(1080),'6 Beelden','lijst',[WM*schuif(0,150,5960)])
vh=[box(1500,1580,y-45,y+45,3450,6200) for y in range(-1750,1800,350)]+[box(1480,1600,-1900,1900,z-45,z+45) for z in(3800,4250,4700,5150)]; vh=comp(vh).common(door(boog(1840,5640,2340,-50),1300,1800))
zet('Valhek',vh,'7 Doorgang','hout'); zet('Valhek - punten',comp([Part.makeCone(45,4,200,V(1540,y,3450),V(0,0,-1)) for y in range(-1400,1500,350)]),'7 Doorgang','ijzer')
zet('Bestrating',box(-9000,17000,-14000,14000,-120,25),'8 Omgeving','bestrating'); zet('Klinkers in de doorgang',box(-6000,15000,-1300,1300,0,45),'8 Omgeving','klinker')
log('%d driehoeken in stenen/leien'%tot); opslaan()
