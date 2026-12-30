"""Fix only observed bars and confirmed opaque co-planar faces at the two higher levels."""
from clear_bar import *
from reveal_study import loose
from edge_class import classify
K='Penn/HillCollegeHouse'
def primary(d,out):
    for l,expected in ((1,270),(0,1296)):
        a=asset(d,K,l);w=readmesh(d,K,l,'_Win')
        assert not loose(a)[1]
        r=bars(a,w)
        assert r['adjusted']==expected,(l,r['adjusted'],r['held'][:2])
        assert not loose(a)[1]
        assert not classify(Mesh(a.p,a.t),w)['interior']
        apply(a,d,out,set(),dict(mullions=r))
if __name__=='__main__':primary(P(sys.argv[1]),P(sys.argv[2]))
