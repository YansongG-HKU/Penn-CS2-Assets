from five_eaves import *
from building_parts import Bake,store
from sharp_shell import sharp
class ReadingRoom(Bake):
    density={'foot':.64,'facade':1.35,'merlon':.85,'roof':.89,'drum':1.46,'cone':.78,'dormer':1.52}
    reach={'foot':(.12,.26,.21),'facade':(.52,1.05,.29),'merlon':(.18,.41,.19),'roof':(.23,.4,.21),'drum':(.47,.56,.38),'cone':(.29,.92,.51),'dormer':(.43,.87,.13)}
def chosen(d):
    return form(d,13.23789,13.75,1.90,12.31,9.50,22.55,12.34475,.059)
def bake(d,out,grid=4):
    layers=chosen(d)
    t=store(out,F,layers);sharp(out,F)
    mesh=soup(t);r=test(mesh)
    assert not r['same']['count']and not looseT(mesh)
    a,p,errors=pane(d,mesh)
    info=relocate(a,p,out/'edits')
    savej(out/'records'/F/'lifts.json',dict(positions=errors,export=info))
    print(info,flush=True)
    b=ReadingRoom(d,out/'geo',out,F,1024,6)
    b.apply(grid)
if __name__=='__main__':bake(*map(P,sys.argv[1:3]),*map(int,sys.argv[3:]))
