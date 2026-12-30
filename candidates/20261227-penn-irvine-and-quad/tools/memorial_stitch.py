"""Rejoin split planes around old cutouts. Retain the existing loops and their texture interpolation."""
from memorial_anchor import *
from scipy.spatial import cKDTree
def split(m,custom,restricted=False):
    P,T=weld(m.p,m.t,1e-5)
    edges=np.stack([T.ravel(),np.roll(T,-1,1).ravel()],1)
    pairs,inv,count=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
    open_set=np.flatnonzero(count[inv.ravel()]==1)
    boundary=np.unique(edges[open_set])
    side={};added=[];uv=[];n=[];cut=[]
    # Edge subdivisions must lie on an existing collinear cut in this same connected shell.
    shell=np.zeros(len(P),int)
    for i,g in enumerate(components(m.p,m.t,1.e-5)):
        shell[T[g]]=i
    for e in open_set:
        i,j=edges[e]
        a,b=P[[i,j]]
        f=e//3
        if restricted and f not in [53,3837,4693]:continue
        v=P[boundary]-a
        x=(v@(b-a))/np.sum((b-a)**2)
        over=(x>1e-5)&(x<.99999)&(np.linalg.norm(v-x[:,None]*(b-a),axis=1)<1.35e-5)&(shell[boundary]==shell[i])
        key=e%3
        if np.any(over):
            idx=np.where(over)[0]
            side.setdefault(int(f),[]).append((key,x[idx],P[boundary[idx]]))
    for f,specs in side.items():
        v=m.tri[f];flatnormal=m.n[f]
        q=m.uv[f];a=custom[f]
        def tri(ii):return (v[ii],q[ii],a[ii])
        pieces=[(tri(0),tri(1),tri(2))]
        for idx,fracs,p in specs:
            A=v[idx];B=v[(idx+1)%3]
            for u,R in sorted(zip(fracs,p),key=lambda g:g[0]):
                new=(R,q[idx]+u*(q[(idx+1)%3]-q[idx]),a[idx]+u*(a[(idx+1)%3]-a[idx]))
                scores=[]
                for face in pieces:
                    for l in range(3):
                        S=face[l][0];dt=face[(l+1)%3][0]-S
                        k=dt@(R-S)/(dt@dt)
                        if not .00001<k<.99999:continue
                        miss=np.linalg.norm(R-S-dt*k)
                        scores.append((miss,face,l))
                if not scores:continue
                miss,face,l=min(scores,key=lambda row:row[0])
                if miss>2.8e-5:continue
                pieces=[h for h in pieces if h is not face]
                pieces.extend([(face[l],new,face[(l+2)%3]),(new,face[(l+1)%3],face[(l+2)%3])])
        if len(pieces)<2:continue
        V,Q,N=[np.array([[p[m]for p in h]for h in pieces]) for m in range(3)]
        d=normal(V)@flatnormal
        if np.min(d)<.99998:continue
        if np.min(abs(area2(Q)))<2e-10:continue
        if abs(area2(q[None].astype('f2').astype('f8'))[0])>2e-9 and np.min(abs(area2(Q.astype('f2').astype('f8'))))<2e-9:continue
        cut.append(f);added.extend(V);uv.extend(Q);n.extend(norm(N))
    return cut,np.asarray(added),np.asarray(uv),np.asarray(n)
def inspectmesh(m):
    from plate_rays import inspect
    a=inspect(m)[0]
    return dict(topo=topology(m.p,m.t),facing=a['centers_exposed'],area=a['area_of_exposed_pairs_m2'],triangles=len(m.t))
def main(root,out,restrict=False):
    book={}
    for l in range(2):
        f,m=fbx(root,K,l)
        a=Asset(root/'staged',root/'cache',K,j(root/'index.json')[K]['base'],l)
        before=inspectmesh(m)
        m=Mesh(a.p,a.t,a.q)
        cut,t,q,n=split(m,a.n,restrict)
        print('split',len(cut),len(t),flush=True)
        v=np.concatenate([np.delete(m.tri,cut,0),t])
        new=Mesh(v.reshape(-1,3),np.arange(v.size//3).reshape(-1,3))
        after=inspectmesh(new)
        print(before,after,flush=True)
        info=a.write(out/'edits',cut,t,q,n)
        book[l]=dict(before=before,after=after,record=info)
    save(out/'records'/'stitch.json',book)
if __name__=='__main__':
    import sys
    main(*map(Path,sys.argv[1:3]),'--restricted'in sys.argv)
