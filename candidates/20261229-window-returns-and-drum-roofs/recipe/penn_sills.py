from clear_bar import *
from geo import *
def buried(a):
    # Museum strip ends inside the paving and grade pad. Retain the two exposed treads.
    if a.k!='Penn/PennMuseum':return set()
    lower,upper,strip=[np.array(v) for v in ([-84.,-60.,-.05,84.,60.,0.],[-65.,-58.,0.,65.,-49.,.06],[-12.,-58.,-.02,12.,-52.,.02])]
    def identify(target):
        parts=[s for i,s in a.groups.items()if len(s)==12 and np.max(abs(np.r_[bounds(a.tri[s])]-target))<2.e-5]
        assert len(parts)==1
        u=a.tri[parts[0]]
        assert len(np.unique(u.reshape(-1,3).round(4),axis=0))==8
        assert ((u.mean(1)-u.mean((0,1)))*normal(u)).sum(1).min()>.009
        return parts[0]
    assert len(identify(lower))==len(identify(upper))==12
    return set(map(int,identify(strip)))
def initial(d,k,l,out):
    a=asset(d,k,l)
    cut,meta=fit(a)
    t=buried(a);meta['covered_strip']=sorted(t)
    w=readmesh(d,k,l,'_Win');meta['mullions']=bars(a,w)
    apply(a,d,out,cut|t,meta)
if __name__=='__main__':
 for k in ['Penn/SteinbergDietrich','Penn/PennMuseum','Penn/FisherFineArts']:
    for l in [1,0]:
        initial(P(sys.argv[1]),k,l,P(sys.argv[2]))
