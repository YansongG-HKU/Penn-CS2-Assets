"""Bring the archived south entry to the walkway, using Penn's documented eight risers and the two model endpoints."""
from pathlib import Path
import numpy as np,sys
from surface import Asset,normal,flat,area2
from contact_caps import trim
from shell_parts import *
from review import j,save
from mesh_choice import mesh
from van_frames import K
def steps():
    x=2.1
    low=-22.70;front=-18.50
    stop=-19.058  # footprint of the overhead trim. Reserve the remainder before the door.
    # All dimensions are model anchors or interpolation. Only the count is surveyed by Penn.
    ends=np.linspace(low,stop,9)
    levels=np.linspace(.06,.80,9)
    path=[[low,levels[0]],[front,levels[0]],[front,levels[-1]]]
    for i in range(7,-1,-1):
        path.append([ends[i],levels[i+1]])
        if i:path.append([ends[i],levels[i]])
    v,t=prism(path,-x,x)
    return v[:,[2,0,1]],t
def stair_chart(v,t,a,stone):
    # Reuse the light, already authored top-trim material. Avoid the perimeter
    # and use a nonzero, FP16-stable subset of the source stone triangle.
    ids=a.groups[stone];idx=ids[normal(a.tri[ids])[:,2]>.99]
    assert len(idx)==2
    q=a.q[idx[0]]
    use=np.array([[.75,.125,.125],[.125,.75,.125],[.125,.125,.75]])@q
    assert abs(area2(use[None].astype('f2').astype('f8'))[0])>1e-10
    return np.broadcast_to(use,(len(t),3,2)).copy()
def fix_half(q,src):
    # A clipped cap can land on the same two half precision texels. Interpolate
    # toward the corresponding old parent corner until it survives, inside it.
    def test(x):return abs(area2(x.astype('f2').astype('f8')))>1.e-10
    before=q.copy()
    for i in np.flatnonzero(~test(q)):
        area0=np.sign(area2(q[i:i+1])[0])
        opts=[]
        for c in range(3):
            for f in range(3):
                for w in (.025,.05,.10,.15,.2,.25,.33,.5):
                    h=q[i].copy();h[c]=(1-w)*h[c]+w*src[i,f]
                    if test(h[None])[0] and area0*area2(h[None])[0]>0:
                        opts.append((np.linalg.norm(q[i]-h),h))
                        break
        q[i]=min(opts,key=lambda r:r[0])[1]
    assert test(q).all()
    return float(np.max(abs(q-before)))
def run(root,far0,geo,out):
    row=j(root/'index.json')[K];base=row['base'];report={}
    stair=steps();v,t=stair
    extras=[]
    for l in [0,1]:
        a=Asset(root/'staged',root/'cache',K,base,l)
        block=next(g for g in a.groups.values() if len(g)==48)
        new,q,src,area=trim(a.tri[block],a.q[block])
        offset=fix_half(q,a.q[block][src])
        stone=[48720,31404][l]
        assert np.max(abs(a.tri[block][:,:,0]))<2.10001
        assert abs(a.tri[block][:,:,2].min()-.8)<.0001
        assert abs(a.tri[a.groups[stone]][:,:,1].min()+19.058)<.0001
        assert abs(a.tri[a.groups[[48870,31506][l]]][:,:,1].min()+22.70)<.0001
        assert abs(a.tri[a.groups[[48864,31500][l]]][:,:,2].max()-.06)<.0001
        uv=stair_chart(v,t,a,stone)
        if l==1:
            extras.extend([tris([new]),stair])
            for s in [31404,31410,31428,31440,31446,31452,31470,31482,31488,31500,31506,31512,31518]:
                extras.append(subset(a.p,a.t,a.groups[s]))
        patch=a.write(out/'edits',block,np.concatenate([new,v[t]]),np.concatenate([q,uv]),sections=np.r_[np.zeros(len(new)),np.ones(len(t))])
        report[str(l)]=dict(clipped_contacts_m2=area,guard_uv=offset,mesh=patch)
        print(l,offset,patch['after_topology'],flush=True)
        assert not any(patch['after_topology'].values())
    combined=combine([mesh(far0/(K+'.npz')),*extras])
    assert len(combined[1])<=500 and not any(topology(*combined).values()),(len(combined[1]),topology(*combined))
    write_geo(combined,geo/(K+'.npz'))
    report['2']=dict(body=len(combined[1]),stairs=len(t))
    save(geo/(K+'.json'),report)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
