"""Franklin Field. Follow the exported oval, seating breaks and west pavilions in real metres."""
from shell_parts import *
from window_match import data,support
from rays import Mesh
from review import j,save
from mesh_choice import mesh
from profile_fit import exterior,impacts
import sys,shapely
from pathlib import Path
K='Penn/FranklinField'
def arc(q,count,grow=0.):
    q=q[:45]
    a,b,c=q[14],q[22],q[30]
    ts=np.linspace(-np.pi/2,np.pi/2,count+1)
    dx=b[0]-a[0];dy=(c[1]-a[1])/2
    u=np.cos(ts);v=np.sin(ts)
    r=np.stack([a[0]+dx*u,(a[1]+c[1])/2+dy*v,np.full_like(ts,a[2])],1)
    if count==16:assert np.max(abs(q[14:31]-r))<.0001
    nor=np.stack([u/dx,v/dy],1);nor/=np.linalg.norm(nor,axis=1,keepdims=True)
    r[1:-1,:2]+=nor[1:-1]*grow
    r[count//2,0]=b[0]
    return np.vstack([q[0],r,q[44]]).round(5)
def rail(q,count,mid_count):
    # Match the polygonal ring between the middle tier and its analytic ellipse.
    points=arc(q,count,0.)
    centre=np.array([q[14,0],(q[14,1]+q[30,1])/2.])
    theta=np.pi/count
    lean=.089*theta**2-.082*(np.pi/mid_count)**2
    points[2:-2,:2]+=(points[2:-2,:2]-centre)*lean
    return points
def strip(a,b):
    n,m=len(a)-1,len(b)-1
    row=[]
    ia=ib=0
    bands=[(-1,0),(2,0),(-1,1),(2,1)]+[((i+.5)/(n-2),0) for i in range(n-2)]+[((i+.5)/(m-2),1) for i in range(m-2)]
    for u,side in sorted(bands):
        if side==0:row.append([a[ia],a[ia+1],b[ib]]);ia+=1
        else:row.append([a[ia],b[ib+1],b[ib]]);ib+=1
    return np.array(row)
def sweep(a,ends=True,closed=True):
    faces=[strip(v,w)for v,w in zip(a,a[1:])]
    if closed:faces.append(strip(a[-1],a[0]))
    if ends:
        for i in (0,-1):
            q=np.array([p[i] for p in a])
            poly=shapely.Polygon(q[:,1:])
            assert poly.is_valid
            for item in shapely.get_parts(shapely.constrained_delaunay_triangles(poly)):
                ids=np.argmin(np.linalg.norm(np.asarray(item.exterior.coords)[:3,None]-q[None,:,1:],axis=-1),axis=1)
                panel=q[ids]
                if normal(panel[None])[0,0]>0:panel=panel[::-1]
                faces.append(panel[None])
    g=tris(faces)
    return g
def principal(m,mid,upper,lower,lip,hi=16,md=10,lo=10,outer_mm=110,inside_mm=160):
    p,t=m
    def z(h,i=0):return p[abs(p[:,2]-h)<.00005].reshape(-1,45,3)[i]
    # Preserve the horizontal seating break elevations and outer wall extent.
    A=arc(z(-.53),hi,outer_mm/1000);B=arc(z(25.12),hi,outer_mm/1000)
    C=arc(z(16.35),upper,.16);D=arc(z(14.7),hi,inside_mm/1000)
    E=rail(z(7.,2),md,28);F=arc(z(2.4),lo,.135);G=arc(z(.65,1),lo,.135)
    # Close the top bowl along its true undercut, not a false line across the field.
    # Lower rake terminates at the original 0.65 m inner lip. Keep the inner
    # fascia independent at the shared rim to avoid a nonmanifold three-owner edge.
    from franklin_refine import follow
    A,D=follow(A,D,mid)
    B[:,:2]=A[:,:2]
    upper=sweep([A,B,C,D])
    # The wall below the battlements and the outside face of the crenellation
    # share one plane. Extend the wall to the crest, and keep a distinct seat
    # below the alpha openings. No opacity cut is made below z=25.12.
    v0,t0=upper
    take=np.all((abs(v0[t0][:,:,2]-25.12)<.001)|(abs(v0[t0][:,:,2]+.53)<.001),axis=1)
    assert sum(take)==2*(len(B)-1)
    upper=subset(v0,t0,~take)
    lower_part=sweep([arc(z(14.7),lower,.16),E,F,G],False,False)
    v,t=lower_part
    v=v.copy()
    eps=abs(v[:,2]-14.7)<.001
    # This is the actual 15 cm return of the fascia, taken from its second ring.
    edge=arc(z(14.7,2),lower,.16)
    ix=np.linalg.norm(v[eps,None]-edge[None],axis=2).argmin(1)
    v[eps]=edge[ix]

    # Return the lip along its horizontal underside where the bowl continues
    # outside the field footprint. Keep both ends at the source 0.65 m datum.
    H=rail(z(.65),lip,44)

    g=combine([upper,prepare(*combine([(v,t),tris([strip(G,H)])]))])
    return g,B
def crest(b):
    # The mid-tier 128 cap positions will be read separately for the alpha mask.
    direction=(b[2:,:2]-b[:-2,:2])
    direction[0]=[1.,0.];direction[-1]=[-1.,0.]
    direction=np.concatenate([[[1.,0.]],direction,[[-1.,0.]]])
    inward=np.stack([-direction[:,1],direction[:,0]],1)
    inward/=np.linalg.norm(inward,axis=1,keepdims=True)
    a=b.copy();a[:,2]=-.53
    top=a.copy();top[:,2]=26.12
    inner=top.copy();inner[:,:2]+=inward*.82
    end=inner.copy();end[:,2]=24.99
    return sweep([a,top,inner,end],False,False)
from apron_joint import floor as pitch
def reshape(root,out,phase,lower,lip,upper,topn,hi=16,md=10,lo=10,sides=18,outer_mm=110,inside_mm=160):
    row=j(root/'index.json')[K]
    b,w=data(root/'cache',K,row['base'],2)
    mid,_=data(root/'cache',K,row['base'],1)
    d=pieces((b.p,b.t));stands,outer=principal(d[1260],(mid.p,mid.t),upper,lower,lip,hi,md,lo,outer_mm,inside_mm)
    line=crest(outer);mid,_=data(root/'cache',K,row['base'],1);from franklin_fit import choose;stands=choose(stands,(mid.p,mid.t));from seat_surface import tune;stands=tune(*stands,(mid.p,mid.t));floor=pitch(pieces((mid.p,mid.t))[6305],sides,topn,phase*.01)
    assert topology(*stands)["wrong_pair"]==0
    extra=[3654,3666,3678,*range(3690,3751,12),3906,3918,3930,3958,3986]
    # Replace the old three oversized steps by the envelope of the actual seven
    # mid-tier treads. Retain both end heights, the top landing and the entire base.
    middle=pieces((mid.p,mid.t))
    for k,id in ((3930,8884),(3958,8944)):
        x=middle[id][0];lo,hi=x.min(0),x.max(0)
        r=x[abs(x[:,1]-lo[1])<.001][:,[0,2]]
        r=r[np.lexsort((r[:,1],r[:,0]))]
        assert len(r)==16
        outline=r[[0,14,15,13,1]]
        v,f=prism(outline,-hi[1],-lo[1])
        d[k]=(v[:,[0,2,1]]*[1.,-1.,1.],f)
    west=combine([d[k] for k in extra]);parts=[stands,line,floor,west]
    g=combine(parts)
    print([len(u[1])for u in parts],len(g[1]),support(w,Mesh(*g)),flush=True)
    a,edge,c,e=exterior(g,768)
    offset=0
    for p,t in parts:
        sl=slice(offset,offset+len(t));offset+=len(t)
        print('unseen',int((a[sl]+c[sl]+e[sl]<.001).sum()),int((a[sl]+c[sl]<.001).sum()),flush=True)
    start=len(stands[1])+len(line[1])
    v,t=g;n=normal(v[t]);ii=np.arange(len(t))
    buried=np.zeros(len(t),bool)
    hidden=((a+c+e)<1.e-10)&(ii<len(stands[1])) | (((a+c)<1.e-10)&(ii>=start+len(floor[1])))
    hidden&=~((n[:,2]<-.99)&(v[t][:,:,2].max(1)<-.01)&(ii>=start+len(floor[1])))
    # Leave outside faces as authored. Discard the buried slabs first, and
    # then only the redundant pieces of the pavilion that have no exterior samples.
    area=np.linalg.norm(np.cross(v[t][:,1]-v[t][:,0],v[t][:,2]-v[t][:,0]),axis=1)
    elig=np.flatnonzero(hidden&~buried)
    count=max(0,len(t)-500-int(buried.sum()))
    remove=buried.copy();remove[elig[np.argsort(area[elig])[:count]]]=True
    ids=np.setdiff1d(ii,ii[remove])
    g=subset(v,t,ids)
    print('final',len(g[1]),topology(*g),flush=True)
    write_geo(g,out/(K+'.npz'));save(out/(K+'.json'),dict(ends=np.cumsum([len(u[1])for u in parts]).tolist(),profile=outer.tolist(),keep=ids.tolist(),before=len(t),body=len(g[1])))
if __name__=='__main__':reshape(*map(Path,sys.argv[1:3]),*map(int,sys.argv[3:]))
