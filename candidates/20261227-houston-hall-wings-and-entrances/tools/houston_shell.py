"""Houston Hall LOD2. North porch and south steps in different local planes.
Retain rear landing, two wing ridges, two chimneys and four two-storey bays."""
from morningside_shell import *
from houston_detail import K,ramp
from collections import defaultdict
def build():
    M=defaultdict(list)
    def cell(part,x,X,y,Y,z,Z,base=True,top=True):
        M[part].append(box(x,X,y,Y,z,Z,(base,top)))
    cell('site',-44.,44.,-20.,20.,-.05,0.)
    cell('wall',-26.,26.,-7.,11.,0.,11.,False)
    cell('plinth',-25.753,25.753,-7.25,11.25,0.,.804,False)
    M['ridge'].append(prism([(-7.5,10.85),(11.5,10.85),(2.,17.4)],0,-26.,26.))
    for s in (-1.,1.):
        def span(x,X):return sorted([s*x,s*X])
        cell('wall',*span(26.,42.),-14.,15.,0.,11.5,False)
        cell('plinth',*span(25.75,42.25),-14.25,15.25,0.,.8,False)
        x=34.*s
        M['roof'].append(prism([(11.35,x-8.5),(11.35,x+8.5),(21.40,x)],1,-14.046,15.046))
        cell('tip',x-.3,x+.3,-14.12,-13.6,20.8,21.5)
        for y,Y,b,B in [(-15.2,-13.996,-15.4,-13.993),(14.996,16.2,14.993,16.4)]:
            cell('bay',x-3.6,x+3.6,y,Y,0.,9.8,False,False)
            cell('cap',x-3.80,x+3.80,b,B,9.8,10.2)
        cell('stack',*span(19.1,20.9),1.,2.8,14.,19.50,True,False)
        cell('stack',*span(18.95,21.05),.85,2.95,19.50,19.80)
        cell('edge',*span(6.5,25),-19.,-9.5,0.,.06,False)
        cell('green',*span(6.7,24.8),-18.8,-9.7,.06,.08,False)
    profile=[(0.,-4.5),(12.80,-4.5),(15.053,-2.25),(16.622,-.5625),(16.85,0.),(16.622,.5625),
             (15.053,2.25),(12.80,4.5),(0.,4.5)]
    M['gable'].append(prism(profile,1,-9.5,-6.996))
    ridge=[(z,x*1.001) for z,x in profile[1:-1]]
    M['crest'].append(prism([(z+.18,x) for z,x in ridge]+[(z-.02,x) for z,x in ridge[::-1]],1,-9.65,-9.35))
    cell('tip',-.35,.35,-9.75,-9.25,16.60,17.30)
    cell('plinth',-4.75,4.75,-9.75,-6.749,0.,.8,False)
    for s,back,z0 in [(-1,-9.5,.9),(1,11.23,.36)]:
        def yr(a,b):return sorted([back+s*a,back+s*b])
        cell('door',-1.5,1.5,*yr(-.24,.42),z0,z0+3.9,False,False)
        cell('lintel',-1.9,1.9,*yr(-.24,.72),z0+3.9,z0+4.20)
    M['ramp'].append(ramp())
    for i in range(5):
        w=6.-.3*i
        cell('tread',-w,w,-14.5+.5*i,-9.5,.18*i,.18*(i+1),False)
    return {k:np.concatenate(xyz)for k,xyz in M.items()}
if __name__=='__main__':record(Path(sys.argv[1]),K,Path(sys.argv[2]),build())
