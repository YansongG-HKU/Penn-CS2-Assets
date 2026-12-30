"""Set the parallax layer behind its crossing bars and trim the four edges covered by the roof and jambs."""
from geo import *
from surface import Asset,set_uv,write,replace,tangent_data,tangent_basis,digest
from plane_clip import chart,sign_ok
from guard8 import unsafe
K='Penn/AnnenbergCenter'
def raw(d,l,s=''):
    return Asset(d/'staged',d/'cache',K,j(d/'index.json')[K]['base'],l,s)
def panes(a,offset=.028,edge=0.):
    t=a.tri.copy();q=a.q.copy();kept={}
    for k,ids in sorted(a.groups.items()):
        old=a.tri[ids];n=normal(old)[0];n[2]=0.;n/=np.linalg.norm(n)
        assert abs((old-old[0,0])@n).max()<.00001
        t[ids]-=offset*n
        if k not in [10,13,18,24]:continue
        T=t[ids].copy();adjust=T.copy()
        if k in (10,24):
            adjust[:,:,2]=np.maximum(adjust[:,:,2],14.35+edge)
        else:
            dx=np.sign(T[0,0,0])*np.maximum(4.912+edge-abs(T[:,:,0]),0)
            adjust[:,:,0]+=dx;adjust[:,:,1]-=dx*n[0]/n[1]
        move=np.linalg.norm(adjust-T,axis=2)>.0001
        R=chart(T,n)
        def uv3(u):return np.dstack([(u-T[0,0])@R,np.ones((len(u),3))])
        J=uv3(T).reshape(-1,3);A=np.linalg.lstsq(J,q[ids].reshape(-1,2),rcond=None)[0]
        residual=abs(J@A-q[ids].reshape(-1,2)).max();assert residual<1.e-7
        Q=q[ids].copy();Q[move]=(uv3(adjust)@A)[move];q[ids]=Q
        t[ids]=adjust
        kept[k]=dict(faces=ids.tolist(),moved=int(move.sum()),residual=float(residual))
    assert np.max(abs(normal(t)-normal(a.tri)))<.00003
    assert not unsafe(q).any()and sign_ok(q)
    return t,q,kept
def edit(d,out):
    a=raw(d,0,'_Win')
    T,Q,trim=panes(a)
    idx=a.group(*trim.keys())
    r=[]
    for l in range(3):
        w=raw(d,l,'_Win')
        assert np.max(abs(w.tri-a.tri))<.00001 and np.array_equal(w.t,a.t)and np.array_equal(w.q,a.q)
        p=w.p.copy();p[w.t]=T
        assert np.max(abs(p[w.t]-T))<.000001
        replace(w.g,'Vertices',p@w.inv)
        set_uv(w.g,idx,Q[idx])
        if tangent_data(w.g):
            for (k,u),basis in zip(tangent_data(w.g),tangent_basis(T[idx],Q[idx],w.n[idx])):
                u[idx]=basis@w.inv
                replace(w.g,k,u)
        dst=out/'edits'/K/w.name
        dst.parent.mkdir(parents=True,exist_ok=True)
        write(w.root,w.version,dst)
        r.append(dict(source=digest(w.f),final=digest(dst),delta_bytes=dst.stat().st_size-w.f.stat().st_size,
            points=len(p),max_shift_mm=round(1000*float(np.linalg.norm(p-w.p,axis=1).max()),5)))
    savej(out/'records'/K/'windows.json',dict(panels=len(a.groups),recess_mm=28,clipped=trim,readback_sources=r))
if __name__=='__main__':edit(*map(P,sys.argv[1:3]))
