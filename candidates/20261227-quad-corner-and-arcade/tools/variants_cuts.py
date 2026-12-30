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
    E=10.9 if 'QuadMcClelland' in m.name else 14.3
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
    assert abs(h[5]-E)<.001
    roof=[];dorm=[];rakes=[];flights=[]
    for i,g in m.groups.items():
        b=box(v[g])
        if len(g)==12 and abs(b[2]-(E-.4))<.001 and abs(b[5]-E)<.001:
            band=b;assert (b[:2]<h[:2]).all() and (b[3:5]>h[3:5]).all()
        if len(g)==8 and abs(b[2]-E)<.001:roof.append(g)
        if len(g)==22 and abs(b[2]-E)<.001:rakes.append(g)
        if len(g)==8 and abs(b[2]-(E+2.60))<.001:dorm.append((b,g))
        if len(g)==12 and abs(b[2])<1.e-4 and .18<b[5]<.61 and abs(b[4]-h[1])<.001:flights.append((b,g))
    g=m.groups[0]
    up=g[ (n[g,2]>.999) | ((n[g,2]<-.999)&(abs(height[g]-.6)<.00003)) ]
    assert len(up)==4 and np.allclose(np.sort(height[up]),[.6,.6,E,E],atol=.00003)
    drop('under_eaves',up[height[up]>E-.01])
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
    def inner(o,ids,axis,left,right,up,front=None):
        t=v[ids]
        assert len(t)==2
        amin=t[:,:,:2].min((0,1));amax=t[:,:,:2].max((0,1))
        assert amin[axis]<left<right<amax[axis]
        x=amin.copy();X=amax.copy()
        x[axis]=left;X[axis]=right
        if front is not None:
            assert amin[1-axis]<front<amax[1-axis]
            X[1-axis]=front
        q=m.q[ids].reshape(-1,2)
        a=np.c_[t[:,:,:2].reshape(-1,2),np.ones(6)]
        coeff=np.linalg.lstsq(a,q,rcond=None)[0]
        xyz=t.copy()
        xyz[:,:,:2]=x+(t[:,:,:2]-amin)/(amax-amin)*(X-x)
        assert (normal(xyz)[:,2]*(1 if up else -1)>.9999).all()
        if abs(q-a@coeff).max()<.00002:
            u=(np.c_[xyz[:,:,:2].reshape(-1,2),np.ones(6)]@coeff).reshape(-1,3,2)
        else:
            # Keep independent per-triangle charts inside their own
            # padded swatches. Both retained pieces stay on the sill.
            u=m.q[ids]
        if unsafe(u).any():
            # Do not compress a small chart below the half UV margin.
            u=m.q[ids]
        assert not unsafe(u).any(),(m.name,ids,'bad',u)
        A=float(np.prod(amax-amin)-np.prod(X-x))
        removal.extend(ids)
        ext.append(xyz);uv.append(u)
        note[o]=note.get(o,0.)+A
    for g in rakes:
        # Remove only the divider inside the meeting of the two slopes.
        ids=g[(abs(v[g,:,1]).max(1)<.0001)&(abs(n[g,1])>.9999)]
        assert len(ids)==2
        drop('rake_partition',ids)
    for i,g in m.groups.items():
        b=box(v[g])
        if len(g)==24 and b[2]>.69 and b[5]<(E-.4):
            # Paired corner stones meet on a single vertical edge. Drop
            # the two faces pressed against the actual opaque walls.
            hidden=[]
            for a in (0,1):
                c=1-a
                for s in (-1,1):
                    d=h[a+(3 if s==1 else 0)]
                    edges=g[(n[g,a]*s<-.9999)&(abs(v[g,:,a]-d).max(1)<.00003)&(v[g,:,c].min(1)>=h[c]-.00003)&(v[g,:,c].max(1)<=h[c+3]+.00003)]
                    hidden.extend(edges)
            assert len(hidden)==4,(m.name,i,b,len(hidden))
            drop('quoin_back',hidden)
        if len(g)==48 and b[5]<4.:
            # The porch and door abut the retained wall and each other.
            assert abs(b[5]-3.9)<.001 and abs(b[4]-h[1])<.00002
            hide=(n[g,1]>.9999)|((n[g,2]<-.9999)&(abs(height[g]-.6)<.00003))|(n[g,2]>.9999)
            x=v[g,:,0].mean(1)
            # Side cheeks of the inset door leaf lie behind its jambs.
            hide|=(abs(abs(x)-1.)<.00003)&(n[g,0]*x>.99)
            drop('door_interiors',g[hide])
            soffit=g[(n[g,2]<-.9999)&(abs(height[g]-3.2)<.00003)]
            inner('door_soffit',soffit,0,-1.,1.,False,float(h[1]-.08))
    # Remove ends fully concealed behind the adjacent solid members.
    # The exposed rear of an outer dormer trim is always kept.
    for w in ws:
        a=w['ax'];s=w['sign'];u=w['s'];N=w['N']
        base=box(v[m.groups[w['core']]]) if 'core'in w else h
        for kind in ('frame','sill','lintel','cap'):
            g=m.groups[w[kind][0]]
            b=v[g]
            inward=(n[g]@N<-.9999)
            covered=((b.min(1)>=base[:3]-.00003)&(b.max(1)<=base[3:]+.00003)).all(1)
            if (covered&inward).any():drop('buried_trim_back',g[covered&inward])
            if kind=='frame':
                # The jamb foot and head terminate in the sill and lintel.
                low=box(v[m.groups[w['sill'][0]]]);high=box(v[m.groups[w['lintel'][0]]])
                # Sill and lintel span the full outward depth of each jamb.
                # Keep the sill's visible upper edge inside the clear opening.
                under=(n[g,2]<-.9999)
                crown=(n[g,2]>.9999)&(abs(height[g]-high[2])<.00003)
                assert under.sum()==6 and crown.sum()==4
                assert b[under,:,u].min()>low[u] and b[under,:,u].max()<low[u+3]
                assert b[crown,:,u].min()>high[u] and b[crown,:,u].max()<high[u+3]
                assert np.max(s*b[under,:,a])<max(s*low[a],s*low[a+3])
                assert np.max(s*b[crown,:,a])<max(s*high[a],s*high[a+3])
                drop('jamb_joint',g[under|crown])
                strip=g[(n[g,2]>.999)&~crown]
                assert abs(w['x']-b[:,:,u].min()-.12)<.0001
                assert abs(w['X']-b[:,:,u].max()+.12)<.0001
                inner('clear_sill',strip,u,b[:,:,u].min()+.12,b[:,:,u].max()-.12,True)
        for j in w['bars']:
            g=m.groups[j]
            drop('muntin_end',g[abs(n[g,2])>.9999])
        for j in w['rail']:
            g=m.groups[j]
            drop('rail_end',g[abs(n[g,u])>.9999])
    assert len(removal)==len(set(removal))
    return np.array(removal),np.concatenate(ext),np.concatenate(uv),{k:round(v,5) for k,v in note.items()}
