"""Independent replay of the north grid, the prior section line and the bridge opening using Blender coordinates."""
from geo import *
from seat_report import body
from hill_identity import K
from full_layers import evidence,row
from proper_cuts import compare
from scipy.spatial import cKDTree

def profile(t,z=.0751):
    out=[]
    h=t[:,:,2]
    ii,jj=np.where((h<z)!=(np.roll(h,-1,1)<z));a=t[ii,jj];b=t[ii,(jj+1)%3]
    p=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    edges=p.reshape(-1,2,3)
    for i,n,off in [(0,935,.321752),(1,563,.64196)]:
        x0=.086*(off-n/2)
        lo=np.full(n,np.inf);hi=np.full(n,-np.inf)
        for a,b in edges:
            if a[i]>b[i]:a,b=b,a
            if b[i]-a[i]<1.e-10:continue
            k=np.arange(max(0,int(np.ceil((a[i]-x0)/.086))),min(n,int(np.floor((b[i]-x0)/.086))+1))
            y=a[1-i]+(b[1-i]-a[1-i])*(x0+k*.086-a[i])/(b[i]-a[i])
            lo[k]=np.minimum(lo[k],y);hi[k]=np.maximum(hi[k],y)
        out.extend([lo,hi])
    return np.concatenate(out)
def match(a,b):
    u,v=np.isfinite(a),np.isfinite(b);r=u&v
    d=abs(a[r]-b[r])
    return dict(paired=int(r.sum()),absent=int((u&~v).sum()),extra=int((v&~u).sum()),over_5cm=int((d>.05).sum()),peak_m=round(float(d.max()),7))

def pad(ms):
    x,y=np.meshgrid(np.arange(-38.+.027,38.,.055),np.arange(19.799999237060547+.027,23.5,.055))
    p=np.c_[x.ravel(),y.ravel(),np.full(x.size,.117)]
    inside=(abs(p[:,0])<=37.7000008)&(p[:,1]>=20.1000004)&(p[:,1]<=23.2000008)
    assert inside.sum()==78147 and (~inside).sum()==14447
    out=[];old=None
    for m in ms:
        f,h,b=m.cast(p,np.broadcast_to([0.,0.,-1.],p.shape))
        assert (f>=0).all() and (m.n[f,2]>.99999).all()
        z=.117-h
        miss=float(abs(z-np.where(inside,.08,.06)).max())
        assert miss<.000015
        out.append(dict(inner_samples=int(inside.sum()),rim_samples=int((~inside).sum()),inner_m=np.percentile(z[inside],[0,50,100]).round(7).tolist(),
                  rim_m=np.percentile(z[~inside],[0,50,100]).round(7).tolist(),delta_vs_near_max_mm=round(float(abs(z-old).max())*1000,6) if old is not None else 0.))
        if old is None:old=z
    return out
def plan(ms):
    P0,step,origin=project([(m.p,m.t)for m in ms],0,90,1652)
    layers=[]
    for m,p in zip(ms,P0):
        high,ii=raster(p,m.t,1652);low,g=raster(p*[1.,1.,-1.],m.t,1652)
        layers.append([high,low])
    out=[]
    for q,z in zip(*layers):
        common=np.isfinite(q)&np.isfinite(z)
        delta=np.abs(q[common]-z[common])
        out.append(dict(common=int(common.sum()),changed=int((delta>.00004).sum()),lost=int((np.isfinite(q)&~common).sum()),added=int((np.isfinite(z)&~common).sum()),
            max_mm=round(float(delta.max()*1000.),5)))
    return out
def verify(start,end):
    out={};fars=[]
    for name,d in [('before',start),('after',end)]:
        ms=[readmesh(d,K,l)for l in range(3)];fars.append(ms[2])
        p=match(profile(ms[1].tri),profile(ms[2].tri))
        assert p['paired']==2682 and p['over_5cm']==p['absent']==p['extra']==0,p
        print(name,p,flush=True)
        r=dict(pad=pad(ms),section_0_0751_m=p,bands=[dict(height_m=z,**match(profile(ms[1].tri,z),profile(ms[2].tri,z))) for z in (.0157,.2503,1.2001)])
        out[name]=r
        for l in range(3):
            a=body(d,K,l)
            print(name,l,a['off_grade_islands'],a['sides']['backs'],a['window']['edges']['interior_over_1mm'],flush=True)
            r[str(l)]=a
            if name=='after':
                assert not a['off_grade_islands'] and not a['window']['edges']['interior_over_1mm']
                w=readmesh(d,K,l,'_Win');u=readmesh(start,K,l,'_Win')
                assert np.array_equal(w.tri,u.tri)and np.array_equal(w.uv,u.uv)
                c=compare(readmesh(start,K,l),ms[l],u)
                assert not c['nonplanar']and not c['new_length_m']
                a['section']=c
        r['transition']=row(evidence(d,K,N=512,top_N=1536,street=(1.,7.,23.),naz=12))
    h,index=cKDTree(fars[0].tri.reshape(-1,9)).query(fars[1].tri.reshape(-1,9))
    removed=sorted(set(range(len(fars[0].t)))-set(map(int,index)))
    assert removed==list(range(200,206))and h.max()<.00004
    out['far']={'only_faces_removed':removed,'max_corner_um':round(float(np.linalg.norm(fars[0].tri[index]-fars[1].tri,axis=2).max()*1e6),6),
                'top_and_bottom':plan(fars)}
    print(out['far'],flush=True)
    return out
if __name__=='__main__':savej(sys.argv[3],verify(P(sys.argv[1]),P(sys.argv[2])))
