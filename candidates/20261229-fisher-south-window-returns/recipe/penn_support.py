from geo import *
from window_match import support,samples4,points as pts
from visibility import Wgrid
from edge_class import classify
k='Penn/FisherFineArts'
def profile(d,l,grid,verbose=False):
    b=readmesh(d,k,l);w=readmesh(d,k,l,'_Win')
    u=group(w);v=group(b)
    r=classify(b,w)
    loc=Wgrid(grid)if grid else samples4()
    p,n,m=pts(w,loc);e,z,bary=b.closest(p,n,cutoff=2.,angle=.7)
    first,dt,vv=b.cast(p+.00008*n,-n)
    i,h,vv=b.cast(p-.0017*n,-n)
    hit=(i>=0)&(h<.095)
    para=(b.n[i]*n).sum(1)
    def report(mask):
        return [int(mask.sum()),round(float(m[mask].sum()),6)]
    reasons={}
    for code,s in [('unmatched',e<0),('front',(e>=0)&(z>.01)),('coplanar',(e>=0)&(abs(z)<.001)),('no_physical',~hit),('no_facing',~hit|(para<.8))]:
        reasons[code]=[report(s),report(s&~hit),report(s&(para<.8))]
        if verbose:print(l,code,reasons[code])
        if verbose and code=='no_physical':
            ix=np.flatnonzero(s)
            for h0,count in Counter(u[ix//len(loc)]).most_common(7):
                ids=ix[u[ix//len(loc)]==h0]
                print(' ',h0,count,desc(p[ids]),round(float(h[ids].min()),6))
    return dict(grid=grid,count=len(p),behind_1_7mm_to_96_7mm=reasons,edges=r)
