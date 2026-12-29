"""Preserve the bridge, moat, rail and curb. Delete only six internal contact caps over the verified pad."""
from old_stones import *
from hill_identity import K
from grade_witness import xy,shoot
import shapely as sh
class Court(Bake):
    density=dict(base=.53,walls=1.72,top=.63,bridge=1.95,north=.9,posts=.84)
    reach=dict(base=(.09,.26,.18),walls=(.31,.84,.22),top=(.26,.61,.08),bridge=(.09,.3,.13),north=(.045,.18,.26),posts=(.19,.39,.07))
def areas(d):
    a=readmesh(d,K,2);t=a.tri
    assert len(t)==486
    base=t[:44];m=base[(a.n[:44,2]>.9999)&(abs(base[:,:,2])<.00002).all(1)]
    s=sh.union_all(sh.polygons(m[:,:,:2]),grid_size=.0001)
    dropped=t[200:206]
    assert np.max(abs(dropped[:,:,2]))<.00001 and (a.n[200:206,2]<-.9999999).all()
    lost=sh.union_all(sh.polygons(dropped[:,:,:2]),grid_size=.0001)
    assert round(lost.area,3)==2592. and sh.difference(lost,s).area<1e-7
    power=t[140:208];mask=np.ones(68,bool);mask[60:66]=False
    roof=a.n[140:208,2]>.44
    bridge=np.vstack([t[44:140],t[422:]])
    return OrderedDict(base=base,bridge=bridge,walls=power[mask&~roof],top=power[roof&mask],posts=t[208:394],north=t[394:422])
def bake(d,out,n=6):
    layers=areas(d);t=store(out,K,layers);sharp(out,K)
    m=soup(t);w=readmesh(d,K,2,'_Win')
    assert not classify(m,w)['interior']
    assert not test(m)['same']['count']
    L=tags(t,(.001,))[0];assert not set(L)-set(L[t[:,:,2].min(1)<.001])
    for l in [1,2]:
        with Image.open(texture(d,K,l))as im:assert 'A' not in im.getbands()
    print('visibility',cover(m,N=512,num=18,el=(.5,6,18,36,60,84))[1].sum(),flush=True)
    Court(d,out/'geo',out,K,1024,6).apply(n)
if __name__=='__main__':bake(P(sys.argv[1]),P(sys.argv[2]),int(sys.argv[3]))
