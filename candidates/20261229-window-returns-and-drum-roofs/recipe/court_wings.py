"""Retain stepped fronts, stair silhouettes and far window stations while resolving shared wings."""
from geo import *
from building_parts import soup,planar,oriented
from planeaudit import test
from grade_witness import face_check
from full_layers import delta
from edge_class import classify
from collections import OrderedDict
import shapely as sh
S='Penn/SteinbergDietrich';M='Penn/PennMuseum';V='Penn/VanPeltLibrary'
def wall(a,b,z,H):
    x,y=a;X,Y=b
    return np.array([[x,y,z],[X,Y,z],[X,Y,H],[x,y,H]])[[[0,1,2],[0,2,3]]]
def horizontal(x,y,X,Y,z):
    return np.array([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]])[[[0,1,2],[0,2,3]]]
def wide(a):
    old=a.tri
    assert a.k==S and len(old)==500
    # A single 22-corner plan from seven original volumes.
    base=sh.union_all([sh.MultiPoint(old[a.groups[m],:,:2].reshape(-1,2).round(4)).convex_hull for m in (6,12,18,24,30,476,482)])
    p=sh.orient_polygons(base.simplify(.00002));orig=np.array(p.exterior.coords)[:-1]
    assert len(orig)==22
    stacks=[]
    for x,y in orig:
        out=0.;u=x;h=17.30
        if y in (-20.,32.):out=np.sign(y)*.04
        if y==-36.:
            out=-.1;u=x+np.sign(x)*.2;h=17.40
        if abs(x)==58. and y==32.:u+=np.sign(x)*.04
        r=[[x,y,0.]]
        if out or u!=x:r.append([x,y,h])
        r.append([u,y+out,18.])
        stacks.append(r)
    sides=[]
    for i,b in enumerate(stacks):
        q=stacks[i-1]
        sides.extend([[q[0],b[0],b[1]],[b[1],q[1],q[0]]])
        if len(b)==3:sides.append([q[1],b[1],b[2]])
        if len(q)==3:sides.append([b[-1],q[2],q[1]])
    xy=np.array([x[-1][:2]for x in stacks])
    cap=sh.constrained_delaunay_triangles(sh.Polygon(xy))
    top=planar(sh.get_coordinates(cap).reshape(-1,4,2)[:,:3],18)
    face=np.asarray(sides)
    other=old[72:476].round(4)
    # Lower rear of the entrance meets the tread exactly. Recess the
    # transom bar tail in front of its window, which stays on y=-36.018.
    other[:,:,2][abs(other[:,:,2]-.9996)<.00002]=1.
    mark=np.isin(a.t[72:476],[135,136,140,141])&np.isin(np.arange(72,476),np.arange(403,409))[:,None]
    assert np.max(abs(other[:,:,1][mark]+35.9996))<.00005
    other[:,:,1][mark]=-36.0195
    return OrderedDict(foot=old[a.groups[0]].round(4),wall=face,cap=top,lantern=other[:78],stair=other[78:148],entry=other[148:])
def band(base,cap):
    def order(x):
        q=np.mod(np.arctan2(x[:,1]-25.,x[:,0])+2.e-10,2*np.pi)
        i=np.argsort(q);q=q[i]
        ends=(q+np.r_[q[1:],q[0]+2*np.pi])*.5
        ix=np.argsort(ends%(2*np.pi))
        return x[i[ix]],np.sort(ends%(2*np.pi))
    a,A=order(base);b,B=order(cap);f=[]
    i=0;j=0
    for k in np.argsort(np.r_[A,B],kind='stable'):
        if k<len(A):
            f.append([a[i],a[(i+1)%len(a)],b[j]])
            i=(i+1)%len(a)
        else:
            f.append([a[i],b[(j+1)%len(b)],b[j]])
            j=(j+1)%len(b)
    return np.asarray(f)
def shelves(m):
    group(m);result=[]
    for i,s in m.groups.items():
        t=m.tri[s]
        if abs(np.ptp(t[:,:,0])-3.7)>.0001 or abs(t[:,:,2].max()-7.)>.0001:continue
        lo,hi=bounds(t.round(4));assert np.allclose([lo[1],lo[2],hi[1],hi[2]],[-40.4,6.75,-40.,7.])
        u,v=lo[0],hi[0];h=6.998
        a,b=[np.array([[x,-40.4,h],[x,-40.,h],[x,-40.,6.75]])for x in [u,v]]
        part=oriented(np.array([a,b,[a[0],a[1],b[0]],[a[1],b[1],b[0]],[a[0],b[0],a[2]],[a[2],b[0],b[2]]]),(a+b).mean(0)*.5)
        result.append(part)
    assert len(result)==16
    return np.vstack(result)
def museum(a,d):
    assert a.k==M and len(a.t)==500
    seen=[]
    def side(u,v,z,H):seen.extend(wall(u,v,z,H))
    # Only the perimeter of the joined south wing, high entrance and low rear gallery.
    side((-14,-48),(14,-48),0,16)
    side((14,-48),(14,-40),0,16);side((-14,-40),(-14,-48),0,16)
    side((14,-40),(14,-10),12,16);side((-14,-10),(-14,-40),12,16)
    side((14,-10),(-14,-10),14,16)
    side((-70,-40),(-14,-40),0,12);side((14,-40),(70,-40),0,12)
    side((-70,-10),(-70,-40),0,12);side((70,-40),(70,-10),0,12)
    side((70,-10),(40,-10),0,12);side((-40,-10),(-70,-10),0,12)
    side((-40,-10),(-14,-10),12,14);side((14,-10),(40,-10),12,14)
    side((40,-10),(40,25),0,14);side((40,25),(-40,25),0,14);side((-40,25),(-40,-10),0,14)
    tops=np.vstack([horizontal(-70,-40,-14,-10,12),horizontal(14,-40,70,-10,12),horizontal(-40,-10,40,25,14)])
    # Replace the internal discs with a single taper to the actual cone rim.
    t=a.tri.copy().round(4)
    drum=t[a.groups[24]]
    drum=drum[(drum[:,:,2].min(1)<1.)&(drum[:,:,2].max(1)>17.)]
    ring=np.unique(drum[drum[:,:,2]>17.],axis=0)
    cone=t[a.groups[402]]
    cone=cone[cone[:,:,2].max(1)>19.]
    rim=np.unique(cone[cone[:,:,2]<19.],axis=0)
    assert len(drum)==48 and len(ring)==24 and len(rim)==32
    # The free-standing half has 16 actual bays. Only the first four
    # metres above the rear gallery are seen on the sheltered half.
    mid=readmesh(d,M,1);group(mid)
    ref=[mid.tri[s]for s in mid.groups.values()if len(s)==124 and np.max(abs(np.r_[bounds(mid.tri[s])]-[-28.,-3.,0.,28.,53.,18.]))<.0001]
    assert len(ref)==1
    p=ref[0]
    exact=np.unique(p[(abs(p[:,:,2]-18.)<.0001)&(p[:,:,1]>=24.9999)].round(4),axis=0)
    circle=np.vstack([exact,ring[ring[:,1]<24.9999]])
    assert len(circle)==28
    r=circle[np.argsort(np.arctan2(circle[:,1]-25.,circle[:,0]))]
    low=r.copy();low[:,2]=0.
    drum=np.stack([low,np.roll(low,-1,axis=0),np.roll(r,-1,axis=0),r],1)[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
    drum=np.vstack([drum,band(r,rim)])
    ledges=shelves(readmesh(d,M,1))
    top=t[386:402]
    top[:,:,2][abs(top[:,:,2]-16.)<.001]=16.
    top[:,:,1][abs(top[:,:,1]+45.50)<.001]=-45.50
    # The drum shares the FBX index range with part of the portal.
    used=set(a.groups[0])|set(a.groups[6])|set(a.groups[12])|set(a.groups[18])|set(a.groups[24])|set(a.groups[386])|set(a.groups[394])|set(a.groups[402])
    gate=t[[i for i in range(len(t))if i not in used]]
    stair=gate[gate[:,:,2].max(1)<1.9]
    port=gate[gate[:,:,2].max(1)>=1.9]
    return OrderedDict(foot=t[a.groups[0]],wall=np.asarray(seen),cap=tops,drum=drum,cone=cone,lantern=top,stair=stair,entry=port,sills=ledges)
def diagnose(d,k,parts):
    T=np.vstack(list(parts.values()));m=soup(T);r=test(m)
    w=readmesh(d,k,2,'_Win');a=readmesh(d,k,1);b=readmesh(d,k,2)
    L=tags(T,(.001,))[0]
    print(k,'triangles',len(T),'same',r['same']['count'],'opposed',r['opposed']['count'],'free',set(L)-set(L[T[:,:,2].min(1)<.001]),'cross',classify(m,w)['interior'],flush=True)
    for v,i,j in r['same']['pairs'][:5]:print(i,j,v,desc(T[i]),desc(T[j]))
    for az,el,N in [(0,90,1896),(0,7,728),(90,7,728),(180,7,728),(270,7,728)]:
        ps,step,o=project([(x.p,x.t)for x in (a,b,m)],az,el,N)
        dep=[raster(p,x.t,N)[0]for p,x in zip(ps,[a,b,m])]
        x,y=[delta(dep[0],other,step)for other in dep[1:]]
        print(az,el,[(s['iou'],s['over_1m_m2'],s['jump_integral'])for s in [x,y]],flush=True)
    print(str(face_check(m,472,16,(1.,13.,27.,55.,79.)))[:301],flush=True)
if __name__=='__main__':
 d=P(sys.argv[1])
 for k,fn in [(S,wide),(M,museum)]:
    a=asset(d,k,2);diagnose(d,k,fn(a) if k==S else fn(a,d))
