"""Retain the measured middle-tier ridges, dormers, openings, grade, portal and stairs.
The window layer uses its original room atlas. Supporting walls stay behind glass."""
from pathlib import Path
import sys,re,traceback
import numpy as np,shapely as sh
from quad_panels import asset,seats,box as extent
from quad_special import WARD,MCC,info,rectangle_slots
from morningside_shell import record
from stpaul_shell import box,prism
from blaine_plan import polygon
from loft import panel
from review import j
from surface import normal
from rays import Mesh
def wall(axis,d,a,b,z,Z,s=1):
    pts=np.array([[a,z,d],[b,z,d],[b,Z,d],[a,Z,d]],float)
    pts=np.roll(pts,axis-2,axis=1)
    if axis==1:
        pts[:,[0,2]]=pts[:,[2,0]]
        pts=pts[::-1]
    return panel(list(pts if s>0 else pts[::-1]))
def front(y):
    # Keep three jamb faces, the recessed door, soffit and lintel.
    return np.concatenate([wall(1,-y-.08,-1,1,.6,3.2,-1),
        wall(1,-y-.30,-1.5,-1,.6,3.2,-1),wall(1,-y-.30,1,1.5,.6,3.2,-1),
        wall(1,-y-.30,-1.5,1.5,3.2,3.9,-1),
        wall(0,1.5,-y-.30,-y,.6,3.9),wall(0,-1.5,-y-.30,-y,.6,3.9,-1),
        wall(0,-1.,-y-.30,-y-.08,.6,3.2),wall(0,1.,-y-.30,-y-.08,.6,3.2,-1),
        wall(2,3.2,-1.,1.,-y-.30,-y-.08,-1),
        box(-1.9,1.9,-y-.6,-y,3.9,4.2)])
def build(root,k):
    m=asset(root,k,1);u=asset(root,k,1,'_Win')
    W=rectangle_slots(u)
    ward=k==WARD
    assert k in (WARD,MCC)
    E=14.3 if ward else 10.9
    D=0. if ward else 3.4
    chunks=[]
    for i,g in m.groups.items():
        if len(g)<6:continue
        t=m.tri[g].round(4);b=extent(t)
        chunks.append((i,t,b))
    def one(spec):
        (p,)= [v for _,v,b in chunks if spec(len(v),b)]
        return p
    main=one(lambda n,b:n==(16 if ward else 18) and b[2]==0 and b[5]==E)
    X,Y=extent(main)[3:5]
    lot=one(lambda n,b:n==12 and b[2]==-.05 and b[5]==0)
    L,M=extent(lot)[3:5]
    assert L>X+.35 and M>Y+2.58
    hip=one(lambda n,b:n==8 and b[2]==E)
    R=extent(hip)[5]
    assert abs(extent(hip)[3]-X-.30)<.0001
    gables=[t for i,t,b in chunks if len(t) in (18,20) and b[2]==E]
    assert len(gables)==2
    pent=[];hood=[]
    for w in W:
        if w['low']<E+.1:continue
        x=(w['x']+w['X'])/2
        d=w['d'];sign=w['sign']
        assert w['ax']==1 and abs(d-Y+.14)<.0002
        bodies=[t for _,t,b in chunks if abs((b[0]+b[3])*.5-x)<.001 and b[1]*sign>0 and
              ((len(t)==10 and b[2]==round(E-.4,1) and b[5]==round(E+2.6,1))or(len(t)in (8,10)and b[2]==round(E+2.6,1) and b[5]in (round(18.4-D,1),round(18.8-D,1))))]
        assert sorted(map(len,bodies))==[8,10,10]
        pent.extend(bodies)
        # Continue the keystone up the tympanum of the dormer.
        # Seat the lower edge inside the actual roof.
        h=wall(1,sign*(d+.078),x-1.25,x+1.25,14.5-D,17.26-D,sign)
        hood.append(h)
    shaft=[]
    for i,t,b in chunks:
        if len(t)!=12 or b[5]<18.99-D:continue
        if b[2]<E-.3:
            assert abs(b[2]+1.-E)<.001 and abs(max(abs(b[1]),abs(b[4]))-.6)<.001
            assert abs(b[5]-R-2.6)<.001
            t[t[:,:,2]<E-.3,2]=R-.60
            t=t[abs(normal(t)[:,2])<.01]
        else:assert abs(b[2]-R-2.6)<.001 and abs(b[5]-R-2.9)<.001
        shaft.append(t)
    assert len(shaft)in (2,4,6)
    # Clip the undersides of the treads at the previous landing.
    steps=[]
    for i,t,b in chunks:
        if len(t)in (8,10)and b[2]==0 and b[5]in (.2,.4,.6):
            p=t[normal(t)[:,2]>-.99].copy()
            p[p[:,:,2]==0,2]=round(b[5]-.2,1)
            steps.append(p)
    assert len(steps)==3
    if not ward:steps.append(wall(2,0.,-2.6,2.6,-Y-2.7,-M,-1))
    band=np.concatenate([box(-X-.25,X+.25,-Y-.25,Y+.25,round(E-.4,1),E,(False,False)),
          polygon(sh.box(-X-.25,-Y-.25,X+.25,Y+.25).difference(sh.box(-X,-Y,X,Y)),round(E-.4,1),False)])
    screens=[wall(ax,s*(d+.086),-a,a,0.,round(E-.4,1),s)for s in (-1,1)for ax,d,a in [(0,X,Y),(1,Y,X)]]
    model=dict(ground=lot,main=box(-X,X,-Y,Y,0.,round(E-.4,1),(False,False)),course=band,roof=hip,rake=np.concatenate(gables),
               dormer=np.concatenate(pent),chimney=np.concatenate(shaft),portal=front(Y),step=np.concatenate(steps),
               sash=np.concatenate(screens),hood=np.concatenate(hood))
    if ward:
        tower=one(lambda n,b:n==22 and b[5]==16.3 and b[2]==0)
        dome=one(lambda n,b:n==44 and b[5]==21.7)
        model['tower']=np.concatenate([tower,dome])
    else:
        bases=[t[normal(t)[:,1]<.9999]for i,t,b in chunks if len(t)==12 and abs(b[1]+9.8)<.0002 and b[2]==.8 and b[5]==1.05]
        assert len(bases)==12 and all(len(g)==10 for g in bases)
        model['arcade']=np.concatenate(bases)
    tri=np.concatenate(list(model.values()))
    assert len(tri)<=500,(k,len(tri))
    assert np.max(abs(extent(tri)-extent(m.tri)))<.00007
    mesh=Mesh(tri.reshape(-1,3),np.arange(len(tri)*3).reshape(-1,3))
    r=info(mesh,Mesh(u.p,u.t))
    assert not (r['detached'] or r['pairs'] or r['crossings']),r
    assert np.max(np.abs(np.asarray(r['samples']['backing_distance_m_p0_p50_p100'])-.018))<.00006 and r['samples']['missed_back']==0
    return model
if __name__=='__main__':
    root,out,rx=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
    for k in j(root/'index.json'):
        if k in (WARD,MCC) and re.search(rx,k):
            try:record(root,k,out,build(root,k),win=1)
            except Exception as e:
                print('ERROR',k,str(e)[:245],flush=True);traceback.print_exc()
