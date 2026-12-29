from hall_contact import *
from college_check import K,approach,windows as dormer,roof,enclosed
def site(d,k,l,m,w):
    terrain=shoot(m,xy(-44.,44.,-28.,28.,z=-.137,n=1201,m=863),[0.,0.,1.],cut=(-.05004,-.04996))
    assert not any(terrain[k]for k in ['miss','off_target','wrong_orientation'])
    r=dict(ground=terrain,steps=approach(m,l),dormers=dormer(m,w),roof=roof(m),buried=enclosed(w))
    assert not r['buried'] and not r['dormers']['front_covered'] and not r['dormers']['no_local_backing']
    return r
def verify(d,e):
    r=proof(d,e,K,site)
    for a,b in zip(r['before']['elevation'],r['after']['elevation']):
        for key in ['roof','steps','dormers']:assert a['site'][key]==b['site'][key],key
        assert not b['views']['above_1mm'] and not b['detached']
    return r
if __name__=='__main__':savej(P(sys.argv[3]),verify(*map(P,sys.argv[1:3])))
