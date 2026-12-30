"""Penn's 36th Street approach. Preserve all side/rear window centres and existing main ridgeline.
The portal is a photo-scaled interpretation in model units, not a measured survey.
"""
from morningside_shell import *
from surface import normal
from collections import Counter
from loft import fill_ring
from math import sin,cos,sqrt
K="Penn/ClaudiaCohenHall"
ENTRY=2.50
FLIGHT=11
START=-19.94
RUN=(-17.50-START)/FLIGHT
DECK=START+FLIGHT*RUN
def facing(points,y):
    """Fill an x-z contour outward to the street."""
    poly=footprint_ring(points,-y)
    return fill_ring(poly)[:,:,[0,2,1]]*[1,-1,1]
def solid(points,y,Y,ends=(True,True)):
    return prism([(z,x) for x,z in points],1,y,Y,ends)
def curve(x,l,z,h,n=8):
    return [(x+l*cos(t),z+h*sin(t)) for t in np.linspace(0,pi,n+1)]
def opening(x,l,z,Z,h,n=8):
    return [(x-l,z),(x+l,z)]+curve(x,l,Z-h,h,n)
def roofhat(x,r,eave,top,side,base=16.46):
    # Intersect the descending dormer cheeks with the existing main roof pitch.
    X=[(x-r,16.5),(x+r,16.5),(x+r,eave),(x,top),(x-r,eave)]
    lo=footprint_ring(X,14)
    hi=lo.copy()
    hi[:,2]=14-(hi[:,1]-16.5)*(14/5.5+.014)
    pieces=[fill_ring(lo),np.array([[hi[0],hi[1],hi[3]],[hi[1],hi[2],hi[3]],[hi[3],hi[4],hi[0]]])[:,::-1]]
    sides=link(hi,lo)
    pieces.append(sides[np.linalg.norm(np.cross(sides[:,1]-sides[:,0],sides[:,2]-sides[:,0]),axis=1)>1e-7])
    a=np.concatenate(pieces)
    # +v in front -> -y.
    return (a[:,:,[0,2,1]]*[1,-1,1])*side
def rot(phi):
    return np.array([[cos(phi),sin(phi),0],[-sin(phi),cos(phi),0],[0,0,1.]])
def without(t,k,v):
    return t[~np.all(abs(t[:,:,k]-v)<1e-7,axis=1)]
class Hall:
    def __init__(self,l):
        self.l=l;self.far=l==2;self.near=l==0
        self.m={};self.panes={};self.move=lambda p:p
        self.wings()
        self.portico()
        self.steps()
        self.close()
    def close(self):
        # Subtract the archway to avoid retaining concealed blocks on the back of the door.
        import manifold3d as md
        def build(xyz):
            p,t=weld(xyz.reshape(-1,3),np.arange(xyz.size//3).reshape(-1,3),1e-6)
            m=md.Manifold(md.Mesh64(p.copy(),t.astype('u8')))
            assert m.status()==md.Error.NoError and m.volume()>0
            return m
        poly=[(-7.,-17.5),(7.,-17.5),(9.627451,-14.0),(-9.627451,-14.0)]
        stone=build(prism(poly,2,.7,16.50))
        cut=build(solid(opening(0,1.98,ENTRY,6.298,.518,8),-18.,-16.42))
        q=(stone-cut).as_original().simplify(.00001).to_mesh64()
        body=q.vert_properties[q.tri_verts]
        cut=~np.all(abs(body[:,:,1]+17.50)<1e-6,axis=1)
        # Constrained triangulation avoids the old diagonal fan across the arched head.
        import shapely as sh
        poly=sh.Polygon([(-7,.7),(7,.7),(7,16.5),(-7,16.5)],holes=[opening(0,1.98,ENTRY,6.298,.518,8)])
        face=[]
        for g in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            coords=np.array(g.exterior.coords)[:3]
            t=np.c_[coords[:,0],np.full(3,-17.5),coords[:,1]]
            if normal(t[None])[0,1]>0:t=t[::-1]
            face.append(t)
        self.add("pavilion","face",np.concatenate([body[cut],face]))
        # One contact polygon at grade includes the centre projection.
        w=7+2.68*(17.5-14.2)/3.57
        self.add('ground','granite',prism([(-22.2,-14.2),(-w-.016,-14.2),(-7.016,-17.5),(7.016,-17.5),(w+.016,-14.2),(22.2,-14.2),(22.2,14.2),(-22.2,14.2)],2,0,.7))
    def add(self,name,mat,t,detail=False):
        if self.far and detail:return
        if name in self.m:raise ValueError(name)
        t=self.move(np.asarray(t,dtype=float)).round(7)
        assert np.isfinite(t).all()
        self.m[name]=mat,t
    def bx(self,name,mat,*b,detail=False,ends=(True,True)):self.add(name,mat,box(*b,ends=ends),detail)
    def pane(self,name,seq):
        p=self.move(np.asarray(seq,dtype=float)).round(7)
        self.panes[name]=p
    def data(self):
        return np.concatenate([t for _,t in self.m.values()])
    def wings(self):
        # Retain L0 heights and belt. Use one contact plane per interface.
        self.bx('rustic','ashlar',-22,22,-14,14,.7,4.)
        self.bx('belt','light',-22.04,22.04,-14.04,14.04,4.,4.4)
        self.bx('wall','stone',-22,22,-14,14,4.4,16.5,ends=(True,False))
        for i,sg in enumerate((-1,1)):
            # Exposed eave belt kept well below the dormer glass.
            for j,(a,b)in enumerate([(-22.04,-9.53),(9.53,22.04)] if sg<0 else [(-22.04,22.04)]):
                self.bx(f'eaves{i}_{j}','light',a,b,*sorted([sg*13.987,sg*14.07]),15.36,15.49,detail=True)
        g=prism([(-14,16.5),(14,16.5),(0,22)],0,-22,22)
        g=without(g,2,16.5)
        end=abs(normal(g)[:,0])>.9
        self.add('gable','stone',g[end])
        self.add('roof','roof',g[~end])
        # The old pair x +/- 5.5 on the main front lay behind the centre pavilion.
        for i,(x0,y0,phi,xs) in enumerate([(0,-14,0,[-16,-11,11,16]),(0,14,pi,[-16,-11,-5.5,0,5.5,11,16]),(-22,0,-pi/2,[-8,-4,0,4,8]),(22,0,pi/2,[-8,-4,0,4,8])]):
            R=rot(phi)
            self.move=lambda v:v@R+[x0,y0,0]
            for j,x in enumerate(xs):
                prefix=f'w{i}_{j}'
                if i<2:
                    hat=roofhat(x,1.056,18.078,18.77,1)+[0,14,0]
                    slope=normal(hat)[:,2]>.1
                    self.add(prefix+'hood','stone',hat[~slope])
                    self.add(prefix+'slate','roof',hat[slope])
                    self.add(prefix+'hoodtrim','brick',solid([(x-1.103,17.98),(x,18.65),(x+1.103,17.98),(x+1.103,18.138),(x,18.807),(x-1.103,18.138)],-.15,.057),True)
                for h,(z,w,d) in enumerate([(4.8,1.5,2.4),(8.5,1.5,2.4),(12.2,1.4,2.2),(15.8,1.3,2.)]):
                    a=x-.5*w;b=x+.5*w;Z=z+d
                    name=prefix+f'_{h}'
                    self.pane(name,panel([[a,-.024,z],[b,-.024,z],[b,-.024,Z],[a,-.024,Z]]))
                    if self.far:continue
                    # Match existing sill, surround and keystone sizes. Seat the back of every reveal into the facade.
                    self.bx(name+'sill','brick',a-.25,b+.25,-.30,.019,z-.3,z-.12)
                    self.bx(name+'head','light',a-.37,b+.37,-.20,.024,Z,Z+(.236 if h==3 and i<2 else .45))
                    if not (h==3 and i<2):
                        self.bx(name+'key','warm',x-.18,x+.18,-.27,.012,Z+.45,Z+.95)
                    for r,X in enumerate((a-.12,b)):
                        self.bx(name+'post'+str(r),'light',X,X+.12,-.17,.015,z-.12,Z)
                    self.bx(name+'lip','light',a,b,-.159,.009,z-.12,z)
                    self.bx(name+'j','iron',x-.045,x+.045,-.13,-.021,z,Z)
                    if self.near:
                        for r,f in enumerate((.333333,.666667)):
                            self.bx(name+'bar'+str(r),'iron',a,b,-.109,-.03,z+f*d,z+f*d+.08)
                        for r,f in enumerate((.25,.75)):
                            self.bx(name+'line'+str(r),'iron',a+f*w-.035,a+f*w+.035,-.094,-.022,z,Z)
        self.move=lambda v:v
    def arch(self,name,x,z,Z,w,h,mat='brick',row=1):
        r=w/2
        coords=opening(x,r,z,Z,h)
        self.pane(name,facing(coords,-.024))
        if self.far:return
        b=.115 if row else .08
        # Head mouldings, sills and side jambs follow a single arch profile.
        self.bx(name+'sill',mat,x-r-.16,x+r+.16,-.19,.035,z-.13,z)
        for i,t in enumerate((x-r-b,x+r)):
            self.bx(name+'post'+str(i),mat,t,t+b,-.134,.022,z,Z-h)
        mold=curve(x,r+b,Z-h,h+b)+curve(x,r,Z-h,h)[::-1]
        self.add(name+'mold',mat,solid(mold,-.147,.031))
        if self.near and row>0:
            self.add(name+'outer','light',solid(curve(x,r+b+.13,Z-h,h+b+.13)+curve(x,r+b,Z-h,h+b)[::-1],-.11,.021))
        self.bx(name+'line','redwood',x-.034,x+.034,-.082,-.019,z,Z-.002)
        if self.near:
            levels=[Z-h-.05] if not row else [Z-h-.05,z+.39*(Z-h-z)]
            for i,t in enumerate(levels):
                self.bx(name+'cross'+str(i),'redwood',x-r,x+r,-.07,-.027,t,t+.054)
    def portico(self):
        # Front width 14 from the existing asset. Bevels fit between the outermost front light and the jamb.
        a=[(-7.,-17.5),(7.,-17.5),(9.627451,-14.0),(-9.627451,-14.0)]
        b=ENTRY
        self.bx('door','redwood',-1.79,1.79,-16.515,-16.42,b,6.275)
        # Gable wall registers with the front. The former projecting dark gable obscured its glass.
        g=solid([(-7,16.5),(7,16.5),(0,23.)],-17.508,-12.8)
        top=abs(normal(g)[:,1])>.9
        self.add('centre_gable','sand',g[top])
        self.add('centre_roof','roof',g[~top])
        for i,s in enumerate((-1,1)):
            x=s*5.43
            if self.far:
                self.bx('flue'+str(i),'sand',x-.586,x+.586,-16.89,-15.675,16.25,23.)
            else:
                self.bx('flue'+str(i),'sand',x-.52,x+.52,-16.82,-15.74,16.25,22.68)
            self.bx('fluecap'+str(i),'warm',x-.635,x+.635,-16.94,-15.62,22.68,23.,detail=True)
            self.bx('flueband'+str(i),'warm',x-.61,x+.61,-16.915,-15.645,20.13,20.41,detail=True)
        # Horizontal bands terminate at the outer bevel or the door opening.
        for h,z in enumerate([2.17,6.39,10.72,14.33]):
            for i,s in enumerate((-1,1)):
                gap=2.18 if h==0 else 0.
                if h and i:continue
                self.bx(f'belt{h}_{i}','warm',*(sorted((s*gap,s*7.13)) if h==0 else (-7.13,7.13)),-17.646,-17.454,z,z+.165,detail=True)
        self.move=lambda t:t+[0,-17.50,0]
        for h,(z,Z,w,apex) in enumerate([(7.04,9.94,1.28,.68),(11.08,13.98,1.31,.28)]):
            for j,x in enumerate((-4.18,-2.09,0.,2.09,4.18)):
                self.arch(f'lights{h}_{j}',x,z,Z,w,apex)
        for i,s in enumerate((-1,1)):
            self.arch(f'attic{i}',s*.96,16.04,18.72,1.26,.59)
            self.arch(f'low{i}',s*4.10,.39,1.86,1.36,.17,'granite',0)
            self.arch(f'porch{i}',s*4.10,3.18,6.13,1.39,.29,'warm')
            # Stepped corner buttress with weathering.
            x=s*6.55
            self.add('buttress'+str(i),'light',prism([(-.57,2.35),(-.57,3.34),(-.39,3.85),(-.39,7.12),(-.23,7.43),(-.23,10.27),(.023,10.67),(.023,2.35)],0,x-.375,x+.375),True)
        # Dark circular recessed panel visible below the ridge. Glazing cannot be confirmed.
        self.add('roundel','iron',solid([(r*cos(t),19.56+r*sin(t))for r in [.51]for t in np.arange(20)*pi/10],-.04,.03),True)
        if not self.far:
            for i in range(2):
                angle=(-1)**i
                t=np.linspace(i*pi,(i+1)*pi,11)
                ring=[(r*cos(a),19.56+r*sin(a))for r,T in [(.74,t),(.51,t[::-1])]for a in T]
                self.add('roundrim'+str(i),'brick',solid(ring,-.138-.005*i,.021+.004*i))
            self.add('gate','warm',solid(curve(0,2.07,5.78,.765,10)+curve(0,1.956,5.78,.495,8)[::-1],-.235,.023))
            self.add('cap','light',solid([(-7.08,16.41),(0,22.785),(7.08,16.41),(7.08,16.59),(0,23.0),(-7.08,16.59)],-.172,.06))
        self.move=lambda v:v
        for i,s in enumerate((-1,1)):
            R=rot(np.arctan2(s*3.57,2.68))
            self.move=lambda v:v@R+[s*8.34,-15.715,0]
            for j,(z,Z) in enumerate([(.39,1.86),(3.18,6.13),(7.04,9.94),(11.08,13.98)]):
                self.arch(f'facet{i}_{j}',0,z,Z,1.23,[.17,.29,.68,.28][j],'brick' if j>0 else 'granite',j)
        self.move=lambda v:v
        # Two red granite shaft supports framed by stone bases and capitals.
        for i,x in enumerate((-2.40,2.40)):
            self.bx(f'plinth{i}','warm',x-.515,x+.515,-18.06,-17.03,b,3.22)
            self.add(f'shaft{i}','column',cylinder(x,-17.54,.381,3.22,5.252 if self.near else 5.385,[24,12,5][self.l],pi/12))
            self.bx(f'capital{i}','warm',x-.546,x+.546,-18.097,-16.99,5.385,5.785)
            if self.near:
                for h,(r,z,Z) in enumerate([(.49,3.221,3.329),(.462,3.329,3.445),(.466,5.252,5.385)]):
                    self.add(f'collar{i}_{h}','light',cylinder(x,-17.54,r,z,Z,24))
            self.bx(f'mould{i}','redwood',x*.38-.777,x*.38+.777,-16.579,-16.515,b+.145,3.67,detail=True)
            if self.near:
                for j in (-1,1):
                    self.add(f'diagonal{i}_{j}','wood',solid([(x*.38+j*.035,b+.2),(x*.38+j*.67,3.31),(x*.38+j*.67,3.49),(x*.38+j*.035,b+.38)],-16.60,-16.579))
            self.bx(f'doortop{i}','dark',x*.38-.76,x*.38+.76,-16.578,-16.515,3.84,5.46,detail=True)
        self.bx('join','wood',-.076,.076,-16.615,-16.515,b,5.65,detail=True)
        self.bx('header','wood',-1.816,1.816,-16.593,-16.448,5.65,5.795,detail=True)
    def steps(self):
        b=ENTRY;d=START;r=RUN;m=DECK
        # Build a single sawtooth section. The landing falls inside the 7 x 5 cell allotment.
        q=[(d,0)]
        for i in range(FLIGHT):
            z=(i+1)*b/FLIGHT
            q.extend([(d+r*i,z),(d+r*(i+1),z)])
        q[-1]=(-17.5,b)
        q.append((-17.5,0))
        self.add('stairs','stairs',prism(q,0,-1.948,1.948))
        for i,s in enumerate((-1,1)):
            x=s*2.248
            self.add(f'curb{i}','light',prism([(d-.009,0),(-17.5,0),(-17.5,b+.408),(d-.009,.442)],0,x-.30,x+.30))
            self.bx(f'bench{i}','warm',*sorted([s*2.93,s*4.995]),-17.89,-17.42,b-.02,3.016,detail=True)
        # Three light rail runs as visible from the walk. Thin members are omitted at LOD2.
        for i,x in enumerate((-1.86,0.,1.86)):
            if self.far:continue
            for u in (0,5,10):
                y=d+r*u+.056;z=(u+1)*b/FLIGHT
                self.add(f'support{i}_{u}','iron',cylinder(x,y,.029,z-.055,z+.927,8))
            self.add(f'handrail{i}','iron',prism([(d,.99),(-17.50,b+.90),(-17.50,b+.98),(d,1.07)],0,x-.037,x+.037))
if __name__=='__main__':
    for i in range(3):
        a=Hall(i)
        print(i,len(a.data()),sum(map(len,a.panes.values())),Counter(y for y,x in a.m.values()))
