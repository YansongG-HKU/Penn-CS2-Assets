"""Recover the seven measured roof regions in the BIN 1385697 local frame.
Never render the interpolated survey skirt as though it were a facade.
"""
import hashlib
from pathlib import Path
import numpy as np
import shapely as sh
from scipy.spatial import HalfspaceIntersection,ConvexHull
from morningside_shell import *
from panelatlas import geometry
from surface import normal
K='Penn/IrvineAuditorium'
REFERENCE=14.40
SHOULDER=12.61
DECK=27.995
# The three outer hips adjoin the decks at near-perpendicular brick returns.
SPAN=8.28
RUN=15.26
D=14.86
DOMAINS={'west':(0,-1),'east':(0,1),'south':(1,-1)}
def site(v,name):
    k,s=DOMAINS[name]
    p=np.asarray(v).copy()
    p[...,0]*=s
    if k:p=p[...,[1,0,2]]
    if (k==0 and s<0) or (k==1 and s>0):p=p[:,::-1]
    return p
def filehash(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def read_controls(source):
    r=Path(source)
    def files(section):return next(r.glob('20261120-irvine-'+section))
    env=files('closed-survey-envelope')
    f=j(env/'irvine-footprint-in-roof-frame.json')
    assert f['source_bin']=='1385697' and f['source_id']==493440
    assert filehash(env/'irvine-philadelphia-bin1385697.json')==f['source_sha256']
    poly=sh.orient_polygons(sh.Polygon(np.asarray(f['local_footprint'])))
    poly=poly.simplify(.0148)
    assert poly.is_valid and abs(poly.area-1941.55144)<.005
    sec=files('secondary-roof-surfaces')
    s=j(sec/'secondary-roof-evidence.json')
    secobj=next(sec.glob('*.obj'));assert filehash(secobj)==s['obj_sha256']
    assert abs(s['reference_zero_navd88_m']-REFERENCE)<1.e-6
    block=files('main-roof-blockout')
    obj=next(block.glob('*.obj'))
    roof=readobj(obj)
    assert len(roof)==64
    return poly,roof,s['surfaces']
def readobj(f):
    lines=f.read_text().splitlines()
    p=np.array([r.split()[1:4]for r in lines if r.startswith('v ')],float)
    t=np.array([r.split()[1:4]for r in lines if r.startswith('f ')],int)-1
    return p[t]
def compact_body(G):
    # Fitted upper half spaces produce actual planar interfaces, not raster draping.
    A=np.asarray(G,float)
    from scipy.optimize import linprog
    guess=linprog([0.,0.,0.,-1.],np.c_[A[:,:3],np.linalg.norm(A[:,:3],axis=1)],-A[:,3],bounds=[(None,None)]*4)
    assert guess.success
    q=HalfspaceIntersection(A,guess.x[:3]).intersections
    q=np.unique(q.round(7),axis=0)
    poly=ConvexHull(q)
    t=q[poly.simplices]
    flip=np.sum(normal(t)*poly.equations[:,:3],axis=1)<0
    t[flip]=t[flip,::-1]
    return t
def plane_functions(secondary):
    rows=[]
    for params in secondary['hip']['plane_fits'].values():
        a,b,c=list(params.values())[0]
        rows.append([-a,-b,1.,17*a-c+REFERENCE])
    return rows
def skirt_outline(name):
    # Continue to an inset brick return at the corresponding surveyed projection.
    # The last 0.4-1.2 m of the apron is an interpretation of the outer band.
    return {'west':[(14.68,-8.345),(20.378,-8.174),(25.672,-2.47),(25.497,4.524),(20.524,9.09),(14.68,9.16)],
            'east':[(14.68,-9.042),(19.584,-8.931),(24.666,-4.11),(24.82,2.44),(20.22,7.799),(14.68,8.02)],
            'south':[(14.68,-9.15),(20.17,-9.31),(24.681,-4.868),(24.875,2.32),(20.05,8.04),(14.68,8.00)]}[name]
def hip_shell(secondary,name,far=False):
    # Extend a short distance to the provisional eave, bounded by the modelled 5 radial planes.
    eave=17.29
    planes=plane_functions(secondary)
    roof=compact_body([*planes,[-1.,0.,0.,D],[0.,0.,-1.,eave]])
    outline=np.unique(roof.reshape(-1,3),axis=0)
    outline=outline[abs(outline[:,2]-eave)<.0001,:2]
    outline=outline[ConvexHull(outline).vertices]
    # Match the six eave edges to the corresponding six spring lines.
    outline=np.roll(outline,-np.argmin(outline[:,0]+.1*outline[:,1]),axis=0)
    start=np.array(skirt_outline(name))
    assert len(outline)==len(start)
    if far:
        # Include the small projecting copper eave in the far silhouette.
        expanded=sh.orient_polygons(sh.buffer(sh.Polygon(start),.149,join_style='mitre'))
        edge=np.array(expanded.exterior.coords)[:-1]
        edge=min((np.roll(edge,i,axis=0)for i in range(len(edge))),key=lambda t:np.linalg.norm(t-start))
    else:edge=start
    nz=17.109
    mantle=link(np.c_[edge,np.full(6,nz)],np.c_[outline,np.full(6,eave)])
    side=prism(start,2,SHOULDER,nz,ends=(True,False))
    if far:
        for i,p in enumerate(start):
            mask=np.linalg.norm(side-np.r_[p,nz],axis=2)<1e-5
            side[mask,:2]=edge[i]
    up=roof[~np.all(abs(roof[:,:,2]-eave)<.0001,axis=1)]
    if far:
        # Coalesce only the very short apex edges, preserving all five pitches.
        peak=(up[:,:,2]>28.)&(up[:,:,0]>16.)
        up[peak]=np.unique(up[peak],axis=0).mean(0)
        up=up[np.linalg.norm(np.cross(up[:,1]-up[:,0],up[:,2]-up[:,0]),axis=1)>1e-7]
    up=np.concatenate([up,mantle])
    # The topological break at the inner edge provides a wall return.
    return site(up,name),site(side,name)
def banded(cx,cy,profile,n):
    a=[band(n,z,r,0.)+[cx,cy,0]for z,r in profile]
    return np.concatenate([fill_ring(a[0],False)]+[link(u,v)for u,v in zip(a,a[1:])]+[fill_ring(a[-1],True)])
def tower_outline():
    S=SPAN;D=RUN
    return [(-S,-D),(S,-D),(S,-S),(D,-S),(D,S),(S,S),(S,D),(-S,D),(-S,S),(-D,S),(-D,-S),(-S,-S)]
def flank(t):
    c=np.sqrt(1-.029**2)
    return t@np.array([[c,-.029,0.],[.029,c,0.],[0,0,1.]])+[-.031,-.013,0.]
def on_axis(v,name):
    # Project the measured plate profiles in their registered frame.
    a,b=DOMAINS[name];r=v[...,a]*b;c=v[...,1-a]
    return r,c
def deck(controls):
    xyz=prism(tower_outline(),2,SHOULDER,DECK)
    # Split at the centre of each arm to retain the shallow axial camber.
    side=xyz[~np.all(abs(xyz[:,:,2]-DECK)<1.e-5,axis=1)]
    top=[];V={}
    S=SPAN
    for d in [0,1]:
        for s in [-1,1]:
            name={(0,-1):'west',(0,1):'east',(1,-1):'south',(1,1):'north'}[d,s]
            pts=np.array([[[s*r,v,DECK] for v in [-S,0.,S]]for r in [S,RUN]])
            if d:pts=pts[..., [1,0,2]]
            for a,b in [(0,1),(1,2)]:
                t=panel([pts[0,a],pts[1,a],pts[1,b],pts[0,b]])
                if normal(t)[0,2]<0:t=t[:,::-1]
                top.append(t)
            if name!='north':
                u,w,z=controls[name]['deck']['model_r_minus11p7_abs_cross_intercept']
                r,c=on_axis(flank(pts),name)
                zlocal=z+u*(r-11.7)+w*abs(c)-REFERENCE
                for i,row in enumerate(pts):
                    for k,q in enumerate(row):V.setdefault(tuple(q),[]).append(zlocal[i,k])
    # Complete central hidden top.
    inner=footprint_ring([(S,0),(S,S),(0,S),(-S,S),(-S,0),(-S,-S),(0,-S),(S,-S)],DECK)
    xyz=np.concatenate([side]+top+[np.array([[q,r,[0.,0.,DECK]] for q,r in zip(inner,np.roll(inner,-1,0))])])
    # Split four end triangles to match the new peak nodes.
    parts=[]
    for t in xyz:
        for a in range(3):
            q,p,r=np.roll(t,-a,axis=0)
            if q[2]==p[2]==DECK and r[2]!=DECK and (np.abs((p+q)*.5)[:2]>RUN-.01).any() and abs(np.linalg.norm(q-p)-2*S)<.001:
                c=(p+q)/2
                parts.extend([[q,c,r],[c,p,r]])
                break
        else:parts.append(t)
    xyz=np.array(parts)
    for q in xyz.reshape(-1,3):
        if tuple(q) in V:q[2]=np.mean(V[tuple(q)])
    return flank(xyz)
def far_deck():
    # Preserve the parapet silhouette with an inward bevel. The central plateau
    # keeps the median height of the gently cambered surfaces.
    def run(x,z):
        a=np.asarray(tower_outline())
        return flank(np.c_[a+x*np.sign(a),np.full(len(a),z)])
    foot=run(.051,SHOULDER)
    rim=run(.137,28.73)
    flat=run(-.297,28.014)
    return np.concatenate([fill_ring(foot,False),link(foot,rim)]),np.concatenate([link(rim,flat),fill_ring(flat)])
def ring8(p):
    # CCW, starting at SW. Middle edges retain their measured Z.
    q=np.unique(p.reshape(-1,3),axis=0)
    assert len(q)==8
    return q[np.argsort((np.arctan2(q[:,1],q[:,0])+2.59)%(2*np.pi))]
def four_to_eight(low,high):
    triangles=[]
    for i in range(4):
        a,b=low[i],low[(i+1)%4]
        u,v,w=high[2*i],high[2*i+1],high[(2*i+2)%8]
        triangles.extend([[a,b,v],[a,v,u],[v,b,w]])
    return np.array(triangles)
def far_lantern(t):
    # Keep all 32 fitted outer triangles exactly. Replace the hidden centre
    # closure under the spire by its perimeter and join it to the collar.
    z=t[:,:,2]
    main=t[(z.min(1)>38.)&(z.min(1)<47.)]
    pts=np.unique(main.reshape(-1,3),axis=0)
    eave=ring8(pts[pts[:,2]<39.])
    spire=ring8(pts[pts[:,2]>47.])
    a=eave[::2].copy();a[:,2]=37.6
    b=spire[::2].copy();b[:,2]=50.125
    r=np.concatenate([fill_ring(a,False),four_to_eight(a,eave),main])
    collar=np.concatenate([four_to_eight(b,spire)[:,::-1],fill_ring(b)])
    return r,collar
def corner(i,k,far=False):
    # Sloping diagonal returns visible in the full-area roof check.
    # Use distinct planes fitted to the collar intervals, with a closed contact.
    a=SPAN;b=15.38+(.118 if far else 0.)
    t=prism([(a,a),(b,a),(a,b)],2,SHOULDER,26.78)
    z=t[:,:,2]
    z[z>20.]=26.78-.964*(t[:,:,:2].sum(2)[z>20.]-2*a)
    t=t*[i,k,1.]
    if i*k<0:t=t[:,::-1]
    return flank(t)
class Hall:
    def __init__(self,source,l):
        self.source=Path(source)
        self.l=l;self.near=l==0;self.far=l==2
        self.poly,self.roof,self.secondary=read_controls(source)
        self.m={};self.panes={}
        self.move=lambda v:v
        self.body()
    def add(self,key,mat,t,detail=False):
        if self.far and detail:return
        assert key not in self.m
        self.m[key]=(mat,self.move(np.asarray(t)).round(7))
    def bx(self,key,mat,*q,detail=False,ends=(True,True)):
        self.add(key,mat,box(*q,ends=ends),detail)
    def data(self):return np.concatenate([t for k,t in self.m.values()])
    def body(self):
        self.bx('site','paving',-28.,28.,-28.,28.,-.05,0.)
        # The original origin is the roof-control origin, measured in metres.
        foot=self.poly
        self.add('podium','brick',prism(list(foot.exterior.coords)[:-1],2,0.,SHOULDER))
        if self.far:
            wall,cap=far_deck()
            self.add('cross','brick',wall)
            self.add('parapet','slate',cap)
        else:self.add('cross','brick',deck(self.secondary))
        for i in [-1,1]:
            for k in [-1,1]:
                part=corner(i,k,self.far)
                self.add(f'skirt{i}_{k}','brick',part[normal(part)[:,2]<.02])
                self.add(f'corner{i}_{k}','slate',part[normal(part)[:,2]>.02])
        # Named main surfaces use the exact 20261120 triangulation.
        self.bx('drum','brick',-8.468,8.406,-8.46,8.46,27.81,37.6)
        if self.far:
            roof,collar=far_lantern(self.roof)
            self.add('slate','slate',roof)
            self.add('collar','stone',collar)
        else:
            self.add('slate','slate',self.roof)
        for name in DOMAINS:
            roof,side=hip_shell(self.secondary[name],name,self.far)
            self.add('hip_'+name,'slate',roof)
            self.add('return_'+name,'brick',side)
        # Northern terrace and two raised tops constrained by the independent full-area reference.
        self.bx('north','brick',-7.76,8.946,D,25.65,SHOULDER,21.53)
        for i,x in enumerate([-3.267,4.506]):
            self.bx('lift'+str(i),'brick',x-1.912,x+1.912,16.86,20.736,21.53,24.06)
        # Stair turret localized to the secondary high cluster immediately north of the centre.
        n=[32,16,6][self.l]
        if self.far:
            a=band(n,27.94,1.452,0.)+[-4.32,8.99,0]
            b=band(n,41.56,1.555,0.)+[-4.32,8.99,0]
            self.add('turret','brick',np.concatenate([fill_ring(a,False),link(a,b)]))
            self.add('turret_roof','slate',finish(b,[-4.32,8.99,43.82]))
        else:
            self.add('turret','brick',cylinder(-4.32,8.99,1.393,27.94,41.56,n))
            ring=band(n,41.56,1.511,0.)+[-4.32,8.99,0]
            self.add('turret_roof','slate',np.concatenate([fill_ring(ring,False),finish(ring,[-4.32,8.99,43.82])]))
        # Spire height is a working interpretation of the upper return and historic section only.
        if not self.far:self.bx('collar','stone',-1.5,1.5,-1.5,1.5,47.46,50.125)
        if self.far:
            ring=band(8,50.125,1.425,0.)
            self.add('shaft','zinc',np.concatenate([fill_ring(ring,False),finish(ring,[0.,0.,62.28])]))
            return
        self.add('shaft','zinc',banded(0.,0.,[(50.125,1.292),(52.89,1.031),(61.86,.087),(62.28,.032)] ,[12,8][self.l]))
def diagnose(h):
    from plate_rays import inspect
    from support_scan import tags
    t=h.data()
    m=geometry(t)
    print(len(t),{k:len(t)for k,(r,t)in h.m.items()})
    print(topology(m.p,m.t),len(np.unique(tags(t,[.001])[0])))
    a,(p,i,k,A,hits)=inspect(m)
    print(a['centers_exposed'],a['area_of_exposed_pairs_m2'])
    tags=np.array([l for l,(r,t)in h.m.items()for v in t])
    for u in np.argsort(-A*(hits>0))[:min(5,int((hits>0).sum()))]:
        print(tags[i[u]],tags[k[u]],p[u].round(3))
if __name__=='__main__':
    h=Hall(sys.argv[1],2)
    diagnose(h)
