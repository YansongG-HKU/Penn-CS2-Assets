"""Eliminate internal sill-end contact caps in three-bar window frames. Keep the same triangle count and swatch UVs."""
from surface import normal,flat,Asset
from replace_mesh import rewrite
from review import save,j
from pathlib import Path
from components import topology
import numpy as np,sys
K='Penn/VanPeltLibrary'
def clean(a):
    t=a.t.copy()
    n=a.n.copy()
    cuts=0;gross=0.;frames=0
    for g in a.groups.values():
        if len(g)!=36:continue
        frames+=1
        q=a.q[g]
        tri=a.tri[g];ns=normal(tri)
        axis=np.argmax(np.ptp(tri[:,:,:2],axis=(0,1)))
        lo,hi=tri[:,:,axis].min(),tri[:,:,axis].max()
        z=np.unique(np.round(tri[:,:,2],4))
        assert len(z)==3
        on=abs(tri[:,:,2]-z[1])<.00006
        remove=g[on.all(1)&(ns[:,2]<-.99)]
        retain=g[on.all(1)&(ns[:,2]>.99)]
        assert len(remove)==4 and len(retain)==2
        caps=a.tri[remove]
        pts=a.p[np.unique(t[remove])]
        levels=np.unique(np.round(pts[:,axis],4))
        assert len(levels)==4
        def part_at(i):
            target=a.p[i].copy()
            target[axis]=levels[1] if abs(target[axis]-lo)<.0001 else levels[2]
            entry=np.unique(a.t[remove])
            idx=entry[np.max(abs(a.p[entry]-target),axis=1)<.00006]
            assert len(idx)>=1
            return idx[0]
        for i in retain:t[i]=[part_at(v) for v in t[i]]
        long=g[(on.sum(1)==2)&(np.ptp(tri[:,:,axis],axis=1)>hi-lo-.0001)&(tri[:,:,2].min(1)<z[1]-.01)]
        assert len(long)==2
        touched=np.r_[long,remove,retain]
        assert np.allclose(a.q[touched],a.q[touched[0]],atol=1.e-10)
        for z0,i in enumerate(long):
            h=t[i]
            start=np.argmin(a.p[h,2]);p,u,v=np.roll(h,-start)
            m,l=part_at(u),part_at(v)
            new_ids=[i,*remove[2*z0:2*z0+2]]
            t[new_ids]=[[p,u,m],[p,m,l],[p,l,v]]
            n[new_ids]=flat(a.p[t[new_ids]])
            assert np.min((n[new_ids]*a.n[i,0]).sum(2))>.999
        cuts+=len(remove)
        gross+=np.linalg.norm(np.cross(caps[:,1]-caps[:,0],caps[:,2]-caps[:,0]),axis=1).sum()/2
    assert frames==722 and len(np.unique(t))==len(a.p)
    print(frames,cuts,gross,topology(a.p,t),flush=True)
    return t,n,dict(three_bar_frames=frames,opposed_contacts=cuts//2,one_side_area_m2=float(gross))
def run(root,out):
    base=j(root/'index.json')[K]['base']
    for l in [0,1]:
        a=Asset(root/'staged',root/'cache',K,base,l)
        t,n,meta=clean(a)
        r=rewrite(a.f,root/'cache'/K/(a.name+'.npz'),out/'edits'/K/a.name,a.p,t,a.q,n)
        assert r['after_topology']['multiple_owners']==4
        save(out/'records'/(K+str(l)+'.json'),dict(summary=meta,model=r))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
