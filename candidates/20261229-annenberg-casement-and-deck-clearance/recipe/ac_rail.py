"""Reinstate the nine missing heads on the far entrance, from the same uprights as the middle layer."""
from ac_lights import *
from PIL import Image
def jambs(m,d):
    mid=raw(d,1)
    caps=[118,124,130,136,142,148,444,445,482,483]
    assert (normal(m.tri[caps])[:,2]<-.999).all()
    for i,ids in zip((78,90,102,0,0),np.reshape(caps,(-1,2))):
        lo,hi=m.tri[m.groups[i]].reshape((-1,3)).min(0),m.tri[m.groups[i]].reshape((-1,3)).max(0)
        t=m.tri[ids]
        assert (t[:,:,:2]>=lo[:2]+.001).all() and (t[:,:,:2]<=hi[:2]-.001).all()
        assert t[:,:,2].min()>lo[2]+.0001 and t[:,:,2].max()<=hi[2]+.00001
    safe=np.ones((1024,1024),bool)
    for f in m.f.parent.glob('*LOD2_*.png'):
        tex=np.asarray(Image.open(f),int)
        safe&=(abs(tex-tex[40,722])<=3).all(2)
    for q in m.q*1024:
        (x,y),(w,z)=np.floor(q.min(0)).astype(int),np.ceil(q.max(0)).astype(int)
        safe[1024-z:1024-y,x:w]=False
    sites=[(47,799),(47,1004),(63,251),(63,270),(203,530),(203,587),(46,855),(55,978),(62,194)]
    xyz=[];uv=[];keys=[];reference={}
    for i,(y,x) in enumerate(sites):
        k=304+8*i
        t=m.tri[m.groups[k]]
        lo,hi=t.min((0,1)),t.max((0,1))
        assert len(t)==8
        rect=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
        span=np.r_[hi-lo][:2]
        xyz4=np.column_stack([lo[:2]+rect*span,[hi[2]]*4])
        a=mid.tri
        fits=np.flatnonzero((abs(a[:,:,2]-hi[2]).max(1)<.00001)&((a[:,:,:2]-lo[:2])>=-.00001).all((1,2))
              &((a[:,:,:2]-hi[:2])<=.00001).all((1,2))&(normal(a)[:,2]>.999))
        assert len(fits)==2 and np.max(abs(a[fits].min((0,1))-xyz4.min(0)))<.00001 and np.max(abs(a[fits].max((0,1))-xyz4.max(0)))<.00001
        reference[k]=fits.tolist()
        assert safe[y-4:y+5,x-4:x+5].all()
        safe[y-4:y+5,x-4:x+5]=False
        uv4=(np.array([x,1024-y])+(rect-.5)*(np.array([4,2])if i<4 else np.array([2,3])))/1024.
        for it in [[0,1,2],[0,2,3]]:
            xyz.append(xyz4[it]);uv.append(uv4[it]);keys.append(k)
    return caps,xyz,uv,[np.array([[0.,0.,1.]]*3) for _ in keys],keys,reference
