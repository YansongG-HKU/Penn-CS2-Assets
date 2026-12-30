"""Remove hidden coplanar seat faces inside the existing wing and crown solids."""
from ac_lights import *
def plan(m,l):
    r={};n=normal(m.tri);t=m.tri
    def cover(keys,z,direction,reason):
        ids=m.group(*keys)
        a=ids[(n[ids,2]*direction>.999)&(abs(t[ids,:,2]-z).max(1)<.00006)]
        assert len(a)==(4 if z==28 else 2*len(keys)),(m.name,keys,a)
        r[reason]=a.tolist()
    if l!=2:
        cover([0,6,24,30,48,54],0.,-1.,'plinth_on_site')
        cover([6,30],14.,1.,'wings_inside_cornice')
        cover([54],12.,1.,'rear_link_under_coping')
        # The lower caps of the casements are entirely inside the solid two-step roof.
        inside=(abs(t[:,:,2]-14.).max(1)<.00003)&(abs(t[:,:,0]).min(1)>8.30)&(abs(t[:,:,0]).max(1)<15.)&(abs(t[:,:,1]).max(1)<6.)
        r['under_deck']=np.flatnonzero(inside).tolist()
        assert len(r['under_deck'])==(24 if not l else 16)
        assert np.max(abs(abs(n[inside,2])-1.))<.00001
        back=(n[:,1]>.99999)&(abs(t[:,:,1]+12.12).max(1)<.00005)&(t[:,:,2].max(1)<.80005)&(abs(t[:,:,0]).max(1)<4.90005)
        r['steps_at_landing']=np.flatnonzero(back).tolist()
        assert len(r['steps_at_landing'])==8
    cover([72 if l!=2 else 190],28.,1.,'central_cap')
    cover([83 if l!=2 else 150],28.,1.,'middle_cap')
    return r
def model(d,out):
    result=[]
    for l in (0,1,2):
        m=raw(d,l);r=plan(m,l);a=np.array(sum(r.values(),[]),int)
        from opaque_trim import same
        rm,T,Q,N,keys,pieces=same(m,a,permitted=lambda i,j,h:i==48 and j in (0,24) and h[2]>.99,threshold=.00001)
        if l==2:
            from ac_rail import jambs
            drop,T,Q,N,keys,heads=jambs(m,d)
            assert not rm
            a=np.r_[a,drop]
            r['internal_bases']=drop
        info=m.write(out/'edits',np.r_[a,np.asarray(rm,int)],T,Q,N,keys,1.e-7)
        info.update(plinth=pieces)
        if l==2:info.update(header_faces_in_middle=heads)
        info.update(excluded=r)
        result.append(info)
    savej(out/'records'/K/'opaque.json',result)
if __name__=='__main__':model(*map(P,sys.argv[1:3]))
