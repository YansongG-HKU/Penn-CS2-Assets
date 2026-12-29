"""Steinberg-Dietrich. Keep all 41 projected head positions and both 0.5 m court pads."""
from court_wings import *
from building_parts import box

def prism(lo,hi,omit):
    t=box(lo,hi)
    return t[~np.isin(normal(t)@np.array([1.,2.,3.]),omit)]
def wedge(lo,hi):
    # Fold the return underneath the original top projection. The missing
    # back is seated in the opaque wall. The top faces upwards on either side.
    x,y,z=lo;X,Y,H=hi
    inside,outside=(y,Y) if y>0 else (Y,y)
    a,b=[np.array([[u,outside,H],[u,inside,H],[u,inside,z]])for u in (x,X)]
    return oriented(np.array([a,b,[a[0],a[1],b[0]],[a[1],b[1],b[0]],[a[0],b[0],a[2]],[a[2],b[0],b[2]]]),(a+b).mean(0)*.5)

def street(d,a):
    middle=asset(d,S,1)
    heads=[];roofs=[];steps=[]
    for s in middle.groups.values():
        t=middle.tri[s];lo,hi=bounds(t.round(4));x,y,z=hi-lo
        if abs(hi[2]-16.95)<.00001 and np.max(abs((hi-lo)-[2.34,.30,.45]))<.00002:
            heads.append(wedge(lo,hi))
        if lo[2]==18. and hi[2]in (21.,22.) and x>26.:
            roofs.append(prism(lo,hi,[-3]))
        if lo[2]==0. and hi[2] in (.4,.6,.8,1.)and hi[1]==-36. and x>=18.:
            step=lo.copy()
            step[2]=0. if hi[2]==.4 else round(hi[2]-.2,2)
            steps.append(prism(step,hi,[-3]))
    assert len(heads)==41 and len(roofs)==4 and len(steps)==4
    # The two spans are the exposed portions of the common raised plate.
    t=middle.tri
    top=t[(abs(t[:,:,2]-.50)<.00001).all(1)]
    assert len(top)==2 and np.allclose(np.r_[bounds(top)],[-58.,-32.,.5,58.,32.,.5],atol=.00001)
    pads=[]
    for u,v in [(-30.,-14.),(14.,30.)]:
        pads.extend([horizontal(u,-32.,v,-20.,.50),wall((u,-32.),(v,-32.),0.,.50)])
    steps.append(prism([-54.5,-37.5,0.],[54.5,-33.5,.08],[-3]))
    # Use the measured portal silhouette. The recessed door leaf and small
    # plaque are transferred from the middle material to the front surface.
    entry=[
        prism([-3.,-36.4,1.],[3.,-36.,4.5],[2,3,-3]),
        prism([-3.4,-36.7,4.5],[3.4,-36.,4.8],[2]),
        wedge([-3.2,-36.24,5.25],[3.2,-36.,6.10]),
        wedge([-4.25,-36.4,6.3],[4.25,-36.,6.6]),
        prism([-4.12,-36.27,6.6],[-4.,-36.,14.6],[2,-3,3]),
        prism([4.,-36.27,6.6],[4.12,-36.,14.6],[2,-3,3]),
        prism([-.045,-36.23,6.6],[.045,-36.0195,14.6],[-3,3]),
        prism([-4.37,-36.3,14.6],[4.37,-36.,15.05],[2]),
        wedge([-.18,-36.37,15.05],[.18,-36.,15.55])]
    u=wide(a)
    u.update(lantern=np.vstack(roofs),stair=np.vstack(steps),entry=np.vstack(entry),court=np.vstack(pads),heads=np.vstack(heads))
    return u
if __name__=='__main__':
    d=P(sys.argv[1]);a=asset(d,S,2);fn=street(d,a)
    print(list((x,len(y))for x,y in fn.items()),sum(map(len,fn.values())),flush=True)
    diagnose(d,S,fn)
