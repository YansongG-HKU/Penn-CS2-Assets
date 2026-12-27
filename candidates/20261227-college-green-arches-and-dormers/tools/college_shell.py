"""Five hipped sections, thirteen dormers and the centre gable.
No bottom faces inside the site slab. Join the roof slopes to the exact
plateau heights. All the dormer triangles end inside the hipped roofs."""
from morningside_shell import *
from college_detail import steps,K
from collections import defaultdict
def build():
    parts=defaultdict(list)
    def add(key,p):
        parts[key].append(p)
    def ring(x,X,y,Y,z,r=0):
        return footprint_ring([(x-r,y-r),(X+r,y-r),(X+r,Y+r),(x-r,Y+r)],z)
    add('site',box(-44,44,-28,28,-.05,0))
    for x,X,y,Y in [(-36,-3.42,-27.5,-20.2),(3.42,36,-27.5,-20.2),(-36,36,16.2,27.),
                   (-43.5,-40.5,-16.,12.),(40.5,43.5,-16.,12.)]:
        add('beds',box(x,X,y,Y,-.001,.08,(False,True)))
    def wing(x,X,y,Y,Z,peak,small=False):
        def band(z,r=0):return ring(x,X,y,Y,z,r)
        a,b=band(-.003,.029),band(Z-.54,.029)
        c=band(Z,.506);e=band(peak,-1.95)
        def walls(v):
            return v[[2,3,6,7]] if small else v
        add('wall',walls(link(a,b)))
        shelf=c.copy()
        shelf[:,1]+=np.sign(c[:,1])*.527
        if x==-40:shelf[[0,3],0]-=.484
        if X==40:shelf[[1,2],0]+=.484
        # Turn each end of the lip into the slope with the same corner.
        # Small connector cheeks remain embedded in the two tall blocks.
        shelf[:,2]-=.057
        add('belt',walls(link(b,shelf)))
        lip=link(shelf,c)
        sleeve=(abs(lip[:,:,1]).min(1)>8.)&(np.ptp(lip[:,:,1],1)<1.)
        sleeve|=not small
        add('lip',lip[sleeve])
        add('pitch',link(c,e))
        add('cap',fill_ring(e))
    wing(-40,-25.5,-16.5,12.5,21.814,27.65)
    wing(25.5,40,-16.5,12.5,21.814,27.65)
    wing(-10,10,-19.5,15.5,22.414,29.05)
    wing(-25.5,-10,-9.5,9.,21.214,26.85,True)
    wing(10,25.5,-9.5,9.,21.214,26.85,True)
    for x,y,h in [(u,v,0)for u in (-40,40) for v in (-16.5,12.5)]+[(-10,-19.5,.6),(10,-19.5,.6)]:
        def sq(r,z):return ring(x-r,x+r,y-r,y+r,z+h)
        a=sq(1.10,20.6);b=sq(1.186,25.10);c=np.array([[-.078,-.051,30.39],[.078,-.051,30.39],[0,.091,30.39]])+[x,y,h]
        add('tower',fill_ring(a,False));add('tower',link(a,b))
        add('slate',np.r_[b,c][[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,6],[3,0,4],[3,4,6]]])
        add('tip',np.array([[c[i-1],c[i],[x,y,h+31.80]]for i in range(3)]))
    def gable(x,y,z,r,m,H,s,run):
        # Inclined side returns and two roof slopes. The inner edge of the
        # triangle at the back lies below the corresponding main roof skin.
        a,b,c,d,e=[np.array([x+u,y,z+v]) for u,v in [(-r,0),(r,0),(r,m),(0,H),(-r,m)]]
        P=np.array([c,d,e])+[0,-s*run,0]
        C,D,E=P
        def face(key,v):add(key,np.array(v)[:,::(-s)])
        face('gable',[[a,b,c],[a,c,e],[e,c,d],[b,C,c],[a,e,E]])
        if r>2.:
            face('gable',[[C,E,D]])
        face('ridge',[[c,C,D],[c,D,d],[d,D,E],[d,E,e]])
    for x in (-36.25,-29.25,29.25,36.25):
        for s in [-1,1]:gable(x,-2+s*14.851,21.78,1.26,3.4,4.90,s,2.385)
    for x,s in [(-6,-1),(6,-1),(-6,1),(0,1),(6,1)]:
        gable(x,-2+s*17.851,22.38,1.26,3.4,4.90,s,2.32)
    gable(0,-19.908,22.,2.3,5.6,8.20,-1,3.808)
    t=steps(True)
    t=t[~((t[:,:,2].max(1)<0)|(t[:,:,1].min(1)>-19.62))]
    t[:,:,1][t[:,:,1]>-19.62]=-19.51
    add('steps',t)
    for s in [-1,1]:
        # Keep both posts visible on the first cut to LOD2. Taper from
        # the planting to the luminaire, reserve separate high density charts.
        x=4.2*s;y=-21.90
        A=np.array([[-.184,-.132,3.18],[.184,-.132,3.18],[0,.22,3.18]])+[x,y,0]
        add('lamp',np.array([[A[i],A[i-1],[x,y,.02]] for i in range(3)]+[[A[i-1],A[i],[x,y,3.63]]for i in range(3)]))
        x=1.825*s
        add('post',box(x-.39,x+.39,-20.51,-19.49,3.035,6.35,(False,True))[[0,1,2,3,4,5,8,9]])
    add('door',box(-1.45,1.45,-19.757,-19.478,3.05,6.31,(False,True))[[2,3,8,9]])
    return {k:np.concatenate(v) for k,v in parts.items()}
if __name__=='__main__':record(Path(sys.argv[1]),K,Path(sys.argv[2]),build(),win=1)
