"""Keep Memorial Tower's original windows and complete distant asset unchanged.
Trim only wood or metal inside the glass plane, keep the fronts where measured."""
from quad_detail import *
K='Penn/QuadMemorialTower'
def run(root,out):
    rows=[]
    for l in (0,1):
        a=asset(root,K,l);u=asset(root,K,l,'_Win')
        window=Mesh(u.p,u.t)
        owner={int(j):i for i,g in a.groups.items() for j in g}
        slots={int(min(w['g'])):w for w in seats(u)}
        assert len(slots)==52
        v=slab(Mesh(a.p,a.t),window)
        hits={owner[f]:slots[w]for w,f,*_ in v}
        assert len(hits)==(232 if l==0 else 52)
        p=a.p.copy();n=normal(a.tri);front=[]
        for i,w in hits.items():
            g=a.groups[i];assert len(g)==12 and w['ax']==1
            q=np.unique(a.t[g]);depth=p[q]@w['N']-w['d']
            lip=round(float(max(depth)),3);z0=round(float(min(depth)),3)
            assert lip in (.070,.056,.050)and -.027<z0<-.008
            back={.070:.002,.056:.006,.05:.004}[lip]
            ids=q[depth<0];assert len(ids)==4
            p[ids,1]=w['sign']*(w['d']+back)
            if lip<.070:
                h=g[n[g]@w['N']>.9999]
                assert len(h)==2
                front.extend(h)
        # Remove only the old auxiliary window cards. The original
        # masonry remains behind the entire opening on both sides.
        cards=[g for g in a.groups.values()if len(g)==2]
        assert len(cards)==52
        for c in cards:
            assert np.ptp(a.tri[c,:,1])<.00003
        cut=np.concatenate(cards)
        left=np.delete(a.t,cut,0)
        extra=None
        if not l:
            strips=(p[a.t[front]],a.q[front])
            M=Mesh(p,left)
        else:
            extra=strips
            pts=strips[0].reshape(-1,3)
            M=Mesh(np.vstack([p,pts]),np.vstack([left,len(p)+np.arange(len(pts)).reshape(-1,3)]))
        chk=info(M,window)
        chk.update(old_crossings=len(v),trimmed=len(hits),added_faces=len(strips[0])if l else 0)
        print(K,l,chk,flush=True)
        if chk['pairs']:
            z,(P,I,J,A,H)=inspect(M)
            for h,g in zip(I[:3],J[:3]):print(box(M.tri[[h]]),box(M.tri[[g]]))
        chk['body']=save_changes(a,out/'edits'/K,p,cut,extra=extra)
        rows.append(chk)
    save(out/'records'/(K+'.json'),rows)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
