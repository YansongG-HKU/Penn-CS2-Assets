from court_wings import *
from step_heads import street
from building_parts import Bake,store
from sharp_shell import sharp
class Facade(Bake):
    density={'foot':.53,'wall':1.61,'cap':.54,'drum':.89,'cone':.84,'lantern':.82,'stair':1.27,'entry':1.66,'sills':1.95,'heads':2.05,'court':.72}
    reach={'foot':(.13,.27,.25),'wall':(.48,1.1,.21),'cap':(.15,.53,.33),'drum':(.33,1.27,.05),'cone':(.33,.84,.43),'lantern':(.28,.81,.12),'stair':(.18,.34,.28),'entry':(.31,.72,.15),'sills':(.19,.49,.17),'heads':(.15,.39,.18),'court':(.12,.34,.14)}
def bake(d,out,k,n=6):
    a=asset(d,k,2)
    fn=street(d,a)if k==S else museum(a,d)
    t=store(out,k,fn);sharp(out,k);m=soup(t)
    L=tags(t,(.001,))[0]
    assert not set(L)-set(L[t[:,:,2].min(1)<.001])
    assert not test(m)['same']['count']
    assert not classify(m,readmesh(d,k,2,'_Win'))['interior']
    b=Facade(d,out/'geo',out,k,1024,6)
    b.apply(n)
if __name__=='__main__':
 bake(P(sys.argv[1]),P(sys.argv[2]),'Penn/'+sys.argv[3],int(sys.argv[4]))
