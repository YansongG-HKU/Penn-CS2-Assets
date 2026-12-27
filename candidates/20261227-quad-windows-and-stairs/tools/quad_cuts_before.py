"""Clip only analytical hidden pairs. Keep the returns at each end of a gable."""
import numpy as np
from surface import normal
from guard8 import unsafe
from quad_panels import box
def subpanels(mesh,p,ids,axis,lo_hi):
    t=p[mesh.t[ids]]
    assert len(t)==2 and np.min(normal(t)[:,axis])<-.9999
    coords=t[:,:,:2]
    amin=coords.min((0,1));amax=coords.max((0,1))
    # Fit the project's planar UV transfer on both triangles. If the
    # donors disagree the clip is not licensed by this test.
    a=np.c_[coords.reshape(-1,2),np.ones(6)]
    q=mesh.q[ids].reshape(-1,2)
    coeff=np.linalg.lstsq(a,q,rcond=None)[0]
    assert abs(q-a@coeff).max()<.00002,(mesh.name,ids,abs(q-a@coeff).max())
    out=[];uv=[];left=0.
    for direction,aux,other in lo_hi:
        other=int(other)
        span=1-other
        x=amin.copy();X=amax.copy()
        if direction<0:X[other]=aux
        else:x[other]=aux
        assert min(X-x)>.018
        assert np.min(x-amin)>-.00002 and np.min(amax-X)>-.00002
        v=np.array([[x[0],x[1]],[x[0],X[1]],[X[0],X[1]],[X[0],x[1]]])
        w=np.c_[v,np.ones(4)]
        xyz=np.c_[v,np.ones(4)*float(t[:,:,axis].mean())]
        f=np.array([[0,1,2],[0,2,3]])
        u=(w@coeff)[f]
        if unsafe(u).any():
            # The 50 mm end return sometimes maps to less than one half-UV
            # interval. Sample a slightly wider portion of this same underside
            # from its original outer edge. Do not change the geometry.
            assert other==0 and abs(X[0]-x[0]-.05)<.0001
            for width in (.055,.06,.065,.07,.075,.08,.09,.1):
                vw=w.copy()
                inside=vw[:,0].max() if direction<0 else vw[:,0].min()
                vw[vw[:,0]==inside,0]=amin[0]+width if direction<0 else amax[0]-width
                u=(vw@coeff)[f]
                if not unsafe(u).any():break
        assert not unsafe(u).any(),(mesh.name,ids,'guard',u)
        out.append(xyz[f]);uv.append(u)
        left+=np.prod(X-x)
    return np.concatenate(out),np.concatenate(uv),np.prod(amax-amin)-left
def clip_top(m,p,ws):
    v=p[m.t];n=normal(v);height=v[:,:,2].mean(1)
    removal=[];ext=[];uv=[];note={}
    def drop(i,ids):
        h=np.array(ids,dtype=int)
        assert len(h)
        removal.extend(h)
        r=v[h];A=np.linalg.norm(np.cross(r[:,1]-r[:,0],r[:,2]-r[:,0]),axis=1)*.5
        note[i]=note.get(i,0.)+float(A.sum())
    def trim(i,ids,specs):
        xyz,q,A=subpanels(m,p,ids,2,specs)
        assert A>0
        removal.extend(ids)
        ext.append(xyz);uv.append(q)
        note[i]=note.get(i,0.)+float(A)
    # The eaves band covers the rectangular roof cap. A shallow
    # brick return under each dormer sits inside it.
    g=m.groups[0]
    h=box(v[g])
    assert abs(h[5]-14.3)<.001
    roof=[];dorm=[];rakes=[];flights=[]
    for i,g in m.groups.items():
        b=box(v[g])
        if len(g)==12 and abs(b[2]-13.9)<.001 and abs(b[5]-14.3)<.001:
            band=b;assert (b[:2]<h[:2]).all() and (b[3:5]>h[3:5]).all()
        if len(g)==8 and abs(b[2]-14.3)<.001:roof.append(g)
        if len(g)==22 and abs(b[2]-14.3)<.001:rakes.append(g)
        if len(g)==8 and abs(b[2]-16.9)<.001:dorm.append((b,g))
        if len(g)==12 and abs(b[2])<1.e-4 and .18<b[5]<.61 and abs(b[4]-h[1])<.001:flights.append((b,g))
    g=m.groups[0]
    up=g[ (n[g,2]>.999) | ((n[g,2]<-.999)&(abs(height[g]-.6)<.00003)) ]
    assert len(up)==4 and np.allclose(np.sort(height[up]),[.6,.6,14.3,14.3],atol=.00003)
    drop('under_eaves',up[height[up]>14.])
    drop('plinth_in_full_wall',up[height[up]<.61])
    for w in ws:
        if 'core'not in w:continue
        g=m.groups[w['core']];b=box(v[g])
        assert (b[:2]>band[:2]).all() and (b[3:5]<band[3:5]).all()and abs(band[2]-b[2])<.001
        drop('dormer_in_band',g[n[g,2]<-.999])
    assert len(flights)==3
    for b,g in flights:
        assert b[0]>h[0] and b[3]<h[3]
        # The lot supports the bottom step at local zero. Rear surfaces
        # meet the main wall. No exterior riser or tread is modified.
        drop('step_rear',g[n[g,1]>.999])
        if b[5]>.21:drop('covered_lower_step',g[n[g,2]<-.999])
    assert len(roof)==1 and len(rakes)==2
    r=box(v[roof[0]])
    for g in rakes:
        a=box(v[g]);right=a[0]>0
        for sign in [-1,1]:
            sel=g[(n[g,2]<-.999)&(v[g,:,1].mean(1)*sign>0)]
            trim('rake_trim',sel,[(1 if right else -1,float(r[3] if right else r[0]),0)])
    for b,g in dorm:
        if b[3]-b[0]<3.:continue
        a,=[c for c,d in dorm if c[3]-c[0]<3. and c[0]>b[0] and c[3]<b[3] and c[1]<b[1] and c[4]>b[4]]
        trim('gable_return',g[n[g,2]<-.999],[(-1,float(a[0]),0),(1,float(a[3]),0)])
    assert len(removal)==len(set(removal))
    return np.array(removal),np.concatenate(ext),np.concatenate(uv),{k:round(v,5) for k,v in note.items()}
