"""Trim hidden plinth seats and covered roof caps. All coordinates are local metres."""
from frames_rebate import *
from caps_trim import same
from plane_clip import sign_ok
H='Penn/HoustonHall'
def select(m,l):
    t=m.tri;n=normal(t)
    cut={}
    def include(title,idx):
        assert len(idx) and not set(idx)&set(sum(cut.values(),[])),title
        cut[title]=[int(i)for i in idx]
    if m.k==H:
        site=m.groups[0] if l==2 else np.flatnonzero(t[:,:,2].min(1)<-.0499)
        site0=t[site].reshape((-1,3));assert np.allclose([site0.min(0),site0.max(0)],[[-44,-20,-.05],[44,20,0]],atol=.00003)
        include('inside_main_slab',np.flatnonzero((n[:,2]<-.99999)&(abs(t[:,:,2]).max(1)<.000013)))
        g=m.groups[12 if l==2 else 0]
        sides=g[abs(n[g,0])>.99999]
        assert len(sides)==4 and abs(abs(t[sides,:,0])-26.).max()<.00002
        assert t[sides,:,2].max()<11.01 and t[sides,:,1].max()<11.01 and t[sides,:,1].min()>-7.01
        include('joints_to_both_wings',sides)
        if l<2:
            for i,z,reason in [(0,11.,'middle'),(23,11.5,'west'),(63,11.5,'east'),(103,12.8,'gate')]:
                g=m.groups[i]
                idx=g[(n[g,2]>.99999)&(abs(t[g,:,2]-z).max(1)<.00002)]
                assert len(idx)==2
                include('behind_frieze_'+reason,idx)
        else:
            g=m.groups[430]
            idx=g[(n[g,2]<-.99999)&(abs(t[g,:,2]+.016).max(1)<.00003)]
            if len(idx):include('inside_back_return',idx)
    return cut
def apply(d,out,k,l,trim=True):
    m=raw(d,k,l)
    if l!=2 and k!= 'Columbia/StPaulsChapel':
        w=raw(d,k,l,'_Win')
        p,changes=measures(m,w)
        changed=(p!=m.p).any(1)
        assert np.min(np.sum(normal(p[m.t])*normal(m.tri),axis=-1))>1.-1.e-9
        m.raw[changed]=p[changed]@m.inv
        m.p=m.raw@m.R;m.tri=m.p[m.t]
    else:changes={}
    cut=select(m,l)
    a=np.asarray(sum(cut.values(),[]),int)
    rm,T,Q,N,keys,details=same(m,a,threshold=.00001)if trim else ([],[],[],np.empty((0,3,3)),[],[])
    if len(T):assert sign_ok(Q)
    if not changes and not len(a) and not rm:return
    rec=m.write(out/'edits',np.r_[a,np.asarray(rm,int)],T,Q,N,keys,1.e-7)
    rec.update(covered=cut,bars=changes,trim=details)
    print(k,l,rec['before'],rec['after'],len(changes),len(a),len(rm),len(T),round(sum(r['m2']for r in details),5),flush=True)
    savej(out/'records'/k/(str(l)+'-body.json'),rec)
def alltiers(d,out,k):
    for l in [0,1,2]:apply(d,out,k,l)
if __name__=='__main__':
 for k in sys.argv[3:]:alltiers(P(sys.argv[1]),P(sys.argv[2]),k)
