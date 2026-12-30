"""Clip the buried strip at the street jamb and conform its reveal edges.
Preserve all exposed walls, existing face directions and original UV interpolation.
"""
from memorial_cut import *
from penn_detail import shoot
from glass_metrics import measure
def grid(s):
    return np.meshgrid(np.linspace(2.10025,2.29975,41)*s,np.linspace(.60032,3.1396,127))
def hidden(m):
    hits={}
    for s in (-1,1):
        x,z=grid(s)
        _,d,_=shoot(m,np.stack([x,x*0-10.80017,z],2),[0,-1,0])
        _,r,_=shoot(m,np.stack([x,x*0-11.387,z],2),[0,1,0])
        ok=(abs(d-.39983)<.00006)&(abs(r-.187)<.00006)
        hits[str(s)]=[int(ok.sum()),len(ok)]
        assert ok.all()
    return hits
def cut_jamb(a):
    m=Mesh(a.p,a.t,a.q);v=m.tri
    needed=hidden(m)

    front=(np.abs(v[:,:,1]+10.8).max(1)<2e-5)&(m.n[:,1]<-.999999)
    clipped=0.;rm=[];t=[];q=[];n=[]
    def emit(i,coords,weight):
        q0=weight@a.q[i]
        assert np.isfinite(weight).all()
        if np.dot(normal(coords[None])[0],m.n[i])<0:
            coords=coords[::-1];q0=q0[::-1];weight=weight[::-1]
        t.append(coords);q.append(q0);n.append(norm(weight@a.n[i]))
    # Dissolve only co-planar neighbours using the same affine UV map. Cutting
    # individual faces creates two sub-texel slivers across the common diagonals.
    for s in [-1,1]:
        mask=sh.box(min(s*2.10,s*2.30),.60,max(s*2.10,s*2.30),3.14)
        parts=[];take=[]
        for i in np.flatnonzero(front):
            pos=v[i][:,[0,2]]
            face=sh.Polygon(pos.round(5))
            if face.intersection(mask).area<2e-8:continue
            take.append(int(i));parts.append(face)
        joined=sh.union_all(parts)
        overlap=mask.intersection(joined)
        assert abs(overlap.area-.508)<.00001
        rm.extend(take)
        clipped+=overlap.area
        ref=max(take,key=lambda r:m.area[r])
        p=v[ref][:,[0,2]]
        def interpolate(coords):
            return bary(np.broadcast_to(p,(3,3,2)),coords)
        for i in take:
            b=interpolate(v[i][:,[0,2]])
            assert np.max(abs(b@a.q[ref]-a.q[i]))*2048<.001
            assert np.max(abs(b@a.n[ref]-a.n[i]))<1e-5
        for f in sh.get_parts(sh.constrained_delaunay_triangles(joined.difference(mask))):
            xy=np.asarray(f.exterior.coords)[:3]
            w=interpolate(xy)
            xyz=np.c_[xy[:,0],np.full(3,-10.8),xy[:,1]]
            originals=v[take].reshape(-1,3)
            for pt in xyz:
                idx=np.argmin(np.linalg.norm(originals-pt,axis=1))
                if np.linalg.norm(originals[idx]-pt)<1.e-5:pt[:]=originals[idx]
                else:
                    marks=originals[abs(originals[:,2]-pt[2])<.00001]
                    m0=marks[np.argmin(abs(marks[:,0]-pt[0]))]
                    pt[1:]=m0[1:]
            emit(ref,xyz,w)
    assert abs(clipped-1.016)<.00002
    # The left reveal's .6 m endpoint divides the long arch liner edge.
    for i in np.flatnonzero((abs(v[:,:,0]+2.1).max(1)<1.e-5)&(m.n[:,0]>.99999)):
        for j in range(3):
            order=np.roll(np.arange(3),-j)
            x,y,z=v[i][order]
            if max(abs(y[1]+10.8),abs(x[1]+10.8))>1.e-5 or min(x[2],y[2])>.001 or max(x[2],y[2])<3.139:continue
            rm.append(int(i))
            chain=np.eye(3)
            for lo,hi in zip([3.14,.60,.15],[.60,.15,0.]):
                w=(np.array([lo,hi])-x[2])/(y[2]-x[2])
                weights=np.array([chain[order[0]]*(1-t)+chain[order[1]]*t for t in w]+[chain[order[2]]])
                emit(i,weights@v[i],weights)
            break
    data=np.concatenate([np.delete(v,rm,0),t])
    uv=np.concatenate([np.delete(a.q,rm,0),q])
    tri=np.arange(data.size//3).reshape(-1,3)
    r=Mesh(data.reshape(-1,3),tri,uv)
    report=dict(expected_hidden_cover=needed,removed_area_m2=round(float(clipped),5),original_triangles=rm,added=len(t),
         before=topology(m.p,m.t),after=topology(r.p,r.t),surface=hidden(r))
    print(report,flush=True)
    for prec in ('f4','f2'):
        info=measure(np.array(q).astype(prec).astype('f8'))
        info['scope']='newly cut faces only'
        info['total_collapsed_or_near_zero']=int(np.sum(abs(area2(uv.astype(prec).astype('f8')))<2.e-9))
        print(prec,info,flush=True)
        assert info["total_collapsed_or_near_zero"]==0 and info["intersections"]==0
        report[prec]=info
    return report,rm,t,q,n
def main(root,out):
    book={}
    for l in range(2):
        a=Asset(root/'staged',root/'cache',K,j(root/'index.json')[K]['base'],l)
        s,rm,t,q,n=cut_jamb(a)
        s['record']=a.write(out/'edits',rm,t,q,n)
        book[l]=s
    save(out/'records'/'jamb.json',book)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
