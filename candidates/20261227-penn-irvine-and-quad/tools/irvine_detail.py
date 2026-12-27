"""Rebuild the visible architectural vocabulary on the surveyed Irvine footprint.
The brick, openings and parapets reuse the earlier asset as an interpretive model.
Heights of doors and concealed features are not survey observations.
"""
from irvine_shape import *
from cohen_shell import rot,solid,facing,curve
from math import sin,cos,atan2,sqrt
from loft import panel
def frame(edge):
    a,b=np.asarray(edge)
    center=(a+b)/2
    d=b-a
    M=rot(atan2(d[1],d[0]))
    return (lambda t:np.asarray(t)@M+[center[0],center[1],0.]),np.linalg.norm(d)
def contour(x,r,z,Z,rise):
    if rise<=0:return [(x-r,z),(x+r,z),(x+r,Z),(x-r,Z)]
    # Two circular arcs, sharing the crown, vertical at each spring.
    radius=(rise**2+r**2)/(2*r)
    phi=atan2(rise,radius-r)
    t=np.linspace(0,phi,6)
    arc=np.stack([r+radius*(np.cos(t)-1),Z-rise+radius*np.sin(t)],axis=1)
    return [(x-r,z),(x+r,z)]+(np.vstack([arc,arc[-2::-1]*[-1,1]])+[x,0]).tolist()
def ring(x,r,z,Z,rise,w,y,Y):
    # Reveal with a real open centre and no overlapped joints on the arch.
    a=contour(x,r,z,Z,rise)
    b=contour(x,r+w,z-w,Z+w,rise+w if rise>0 else 0.)
    def at(points,y):return np.array([[q,y,p] for q,p in points])
    af=at(a,y);ab=at(a,Y);bf=at(b,y);bb=at(b,Y)
    return np.concatenate([link(af,bf)[:,::-1],link(bf,bb)[:,::-1],link(bb,ab)[:,::-1],link(ab,af)[:,::-1]])
def edge_belt(path,outer,inner,z,Z):
    p=sh.Polygon(path)
    def offset(amount):
        v=sh.orient_polygons(sh.buffer(p,amount,join_style='mitre'))
        q=np.array(v.exterior.coords)[:-1]
        assert len(path)==len(q)
        # Alignment by cyclic minimum displacement, including short jogs at the shoulders.
        return min((np.roll(q,i,axis=0)for i in range(len(q))),key=lambda t:np.linalg.norm(t-path))
    a=offset(outer);b=offset(-inner)
    def at(q,z):return np.c_[q,np.full(len(q),z)]
    af=at(a,z);bf=at(b,z);ab=at(a,Z);bb=at(b,Z)
    return np.concatenate([link(af,ab),link(ab,bb),link(bb,bf),link(bf,af)])
class Detailed(Hall):
    def __init__(self,source,l):
        super().__init__(source,l)
        self.fronts()
        self.lantern()
        if self.far:
            self.hoods()
            return
        self.move=lambda x:x
        self.podium_details()
        self.gables()
        self.buttresses()
        self.caps()
    def ledge(self,k,mat,edge,z,h,depth,end=.04):
        self.move,w=frame(edge)
        self.bx(k,mat,-w/2+end,w/2-end,-depth,.023,z,z+h)
    def light(self,key,x,r,z,Z,rise=0.,width=.121):
        self.panes[key]=self.move(facing(contour(x,r,z,Z,rise),-.024)).round(7)
        if self.far:return
        self.add(key+'reveal','stone',ring(x,r,z,Z,rise,width,-.163,.016))
        self.bx(key+'sill','cream',x-r-width-.058,x+r+width+.058,-.216,.032,z-width-.052,z-width+.042)
        if self.near or rise>0:
            # Seat the rails against the jambs and stay in front of the glazing.
            d=.045 if rise else .036
            self.bx(key+'mullion','iron',x-d,x+d,-.124,-.047,z-.028,Z+.027)
        if not self.near:return
        levels=[.302,.602,.81] if rise and Z-z>4 else [.58]
        for i,a in enumerate(levels):
            u=z+(Z-z-rise*.46)*a
            self.bx(key+'rail'+str(i),'iron',x-r-.016,x+r+.016,-.084,-.037,u-.037,u+.037)
        if rise>0:
            # The nested tracery has a copper centre and pale stone arch.
            self.add(key+'fillet','cream',ring(x,r+width*.41,z-width*.41,Z+width*.41,rise+width*.41,width*.265,-.207,-.129))
    def door(self,key,x,r,H,major=False):
        if self.far:return
        height=H-.25
        self.bx(key+'back','oak',x-r,x+r,.0-.076,.014,.012,H)
        self.bx(key+'centre','iron',x-.043,x+.043,-.118,-.064,.015,H-.009)
        self.bx(key+'lintel','stone',x-r-.28,x+r+.28,-.234,.044,H,H+.224)
        for k,s in enumerate((-1.,1.)):
            lo,hi=sorted([x+s*r,x+s*(r+.238)])
            self.bx(key+f'jamb{k}','stone',lo,hi,-.194,.023,.01,H)
            if not self.near:continue
            for i in range(3):
                mn=.15+i*(height-.13)/3
                mx=mn+(height-.13)/3-.105
                c=x+s*r*.5
                self.bx(key+f'leaf{k}_{i}','wood',c-r*.39,c+r*.39,-.096,-.069,mn,mx)
            self.bx(key+f'pull{k}','copper',x+.197*s-.031,x+.197*s+.031,-.188,-.073,.898,1.373)
        if not major:return
        # Do not close the bottom of the surround across the level approach.
        a=contour(x,r+.318,.014,H+2.461,2.145)
        b=contour(x,r+.549,.014,H+2.692,2.376)
        self.add(key+'outer','cream',solid(b[1:]+[b[0],a[0]]+a[:0:-1],-.273,.027))
        for k,s in enumerate([-1,1]):
            X=x+s*(r+.447)
            self.bx(key+f'pedestal{k}','granite',X-.204,X+.204,-.319,.041,.019,1.17)
    def fronts(self):
        a=np.array(self.poly.exterior.coords)
        # Re-seat the original three tiers on the articulated podium.
        for i in (1,5,9,13,17,21,25,30):
            self.move,w=frame(a[i:i+2])
            for j,x in enumerate([-1.376,1.376]if w>5.25 else [0.]):
                for d,(z,width,h) in enumerate([(1.59,1.32,2.21),(5.47,1.4,2.4),(9.215,1.25,1.82)]):
                    self.light(f'base{i}_{j}_{d}',x,width*.5,z,z+h)
        # The access guide distinguishes SE, NW, NE, west side and service entries.
        # The sloping approaches are outside this level lot trial.
        for i in [3,11,19,27]:
            self.move,w=frame(a[i:i+2])
            r=1.53 if i==19 else 1.128
            for j,s in enumerate((-1,1)):
                self.light(f'angle{i}_{j}',s*3.247,.716,4.451,9.487,1.041,.146)
            if i==19:
                self.door('SE',0.,r,3.481,True)
                self.light('roseSE',0.,1.365,3.973,5.555,1.23,.138)
                self.light('SEhigh',0.,1.224,6.64,11.171,1.472,.191)
            elif i in (3,27):
                self.door('NW'if i==3 else 'NE',0.,r,3.172)
                self.light('crown'+str(i),0.,1.125,4.272,9.795,1.50,.164)
            else:
                self.light('SWclose',0.,1.17,4.278,9.822,1.50,.164)
        self.move,w=frame(a[7:9])
        self.door('W',0.,1.041,2.93)
        self.move,w=frame(a[:2])
        self.door('N',0.,1.402,3.20)
        for i,x in enumerate([-9.,-5.63,-2.65,2.65,5.63,9.]):
            for k,z in enumerate([5.43,9.2]):
                self.light(f'rear{i}_{k}',x,.646,z,z+(2.29 if k==0 else 1.8))
    def lantern(self):
        a=np.array([[-8.468,-8.46],[8.406,-8.46],[8.406,8.46],[-8.468,8.46],[-8.468,-8.46]])
        for i in range(4):
            self.move,w=frame(a[i:i+2])
            for j,x in enumerate([-1.586,1.586]):
                self.light(f'lantern{i}_{j}',x,1.082,29.472,36.445,1.558,.152)
            if self.far:continue
            self.bx(f'crown{i}','stone',-w/2+.01,w/2-.01,-.195,.015,37.04,37.44)
            self.bx(f'eave{i}','iron',-w/2+.023,w/2-.023,-.334,.025,37.45,37.599)
            if self.near:
                for j,x in enumerate(np.linspace(-w*.435,w*.435,13)):
                    if i==2 and 2.6<x<5.98:continue
                    self.bx(f'corbel{i}_{j}','cream',x-.158,x+.158,-.317,-.046,36.955,37.463)
    def podium_details(self):
        # Retain the imported 56 m lot and two lawn strips.
        self.move=lambda x:x
        for i,(a,b) in enumerate([(-27.,-3.5),(3.5,27.)]):
            self.bx('kerb'+str(i),'granite',a,b,-27.50,-25.8,.0,.06)
            self.bx('lawn'+str(i),'grass',a+.2,b-.2,-27.30,-26.,.06,.08)
        a=np.array(self.poly.exterior.coords)
        self.add('cornice','stone',edge_belt(a[:-1],.098,.023,12.289,12.503))
        if self.near:self.add('string','cream',edge_belt(a[:-1],.126,.017,12.488,12.641))
        for i in range(len(a)-1):
            edge=a[i:i+2];w=np.linalg.norm(edge[1]-edge[0])
            if w<.58:continue
            self.move,w=frame(edge)
            if i in (0,3,7,19,27):
                R={19:2.161,3:1.47,27:1.47,7:1.39,0:1.75}[i]
                gaps=[(-w/2+.134,-R),(R,w/2-.134)]
            else:gaps=[(-w/2+.134,w/2-.134)]
            for n,(lo,hi)in enumerate(gaps):
                self.bx(f'basecourse{i}_{n}','granite',lo,hi,-.109,.022,.003,.914)
                if self.near:self.bx(f'water{i}_{n}','stone',lo+.031,hi-.031,-.155,.037,.853,1.017)
            if i not in (3,5,9,11,13,17,19,21,25,27):continue
            for j,s in enumerate([-1.,1.]):
                x=s*(w/2-.402)
                self.bx(f'post{i}_{j}','brick',x-.238,x+.238,-.332,.068,.056,10.634)
                # Stepped stone weathering on the corner pier faces.
                self.add(f'postcap{i}_{j}','cream',prism([(-.383,10.634),(.041,10.634),(.041,11.53),(-.058,11.53)],0,x-.248,x+.248))
                if self.near:
                    self.bx(f'foot{i}_{j}','granite',x-.271,x+.271,-.366,.025,.011,.95)
            if self.near and i in (3,11,19,27):
                for j,s in enumerate([-1.,1.]):
                    x=s*2.302
                    self.bx(f'downpipe{i}_{j}','copper',x-.077,x+.077,-.147,.012,1.13,12.185)
                    self.bx(f'spigot{i}_{j}','patina',x-.187,x+.187,-.246,.029,11.63,12.102)
    def hoods(self):
        for i,dist in enumerate([7.272,7.606,7.23,7.709]):
            # Ridge and spring triangle, with a fourth vertex buried into
            # the slate. This retains the four protrusions at distance.
            self.move=lambda v:(v+[0.,-dist,0.])@rot(i*pi/2)
            h=np.array([[-.78,-.107,39.406],[.78,-.107,39.406],[0.,-.201,41.861],[0.,1.892,41.377]])
            self.add(f'hood{i}','patina',h[[[0,1,2],[0,2,3],[1,3,2],[0,3,1]]])
    def gables(self):
        for i,dist in enumerate([7.272,7.606,7.23,7.709]):
            # Four small louvred hoods. Do not leave unsupported _Win islands at L2.
            self.move=lambda v:(v+[0.,-dist,0.])@rot(i*pi/2)
            a=.573
            self.add(f'dormer{i}','copper',solid([(-a,39.23),(a,39.23),(a,40.98),(0.,41.69),(-a,40.98)],-.06,1.781))
            self.add(f'dormer{i}cap','patina',solid([(-.728,40.892),(0,41.67),(.728,40.892),(.728,41.017),(0,41.795),(-.728,41.017)],-.195,1.737))
            self.bx(f'dormer{i}panel','iron',-.396,.396,-.136,-.014,40.16,40.955)
            if self.near:
                for j,z in enumerate(np.linspace(40.22,40.84,6)):
                    self.bx(f'dormer{i}_{j}','zinc',-.36,.36,-.179,-.096,z,z+.044)
        for name in DOMAINS:
            # Eaves and two stacks of copper leaders at each polygonal projection.
            path=np.asarray(skirt_outline(name))
            for i in range(5):
                edge=path[i:i+2]
                self.move,w=frame(edge)
                mover=self.move
                self.move=lambda t:site(mover(t),name)
                self.bx(f'lip{name}_{i}','copper',-w/2+.063,w/2-.063,-.193,.069,16.99,17.18)
                if i!=2:continue
                for j,s in enumerate([-1.,1.]):
                    x=s*w*.327
                    self.bx(f'leader{name}_{j}','copper',x-.091,x+.091,-.138,.021,12.482,16.955)
                    self.bx(f'spout{name}_{j}','patina',x-.24,x+.24,-.286,.025,16.483,16.838)
            self.move=lambda t:site(t,name)
    def buttresses(self):
        # Return to the metre frame that carries the four diagonal wall ends.
        for i,k in enumerate([-1,1]):
            for j,l in enumerate([-1,1]):
                a=np.array([[SPAN,15.38],[15.38,SPAN]])*[k,l]
                if k*l>0:a=a[::-1]
                mat=flank(np.c_[a,np.zeros(2)])[:,:2]
                self.move,w=frame(mat)
                pref=f'corner{i}{j}'
                self.bx(pref+'edge','stone',-w/2+.078,w/2-.078,-.089,.057,19.628,19.839)
        w=SPAN
        a=np.array(tower_outline())
        path=flank(np.c_[a,np.zeros(len(a))])[:,:2]
        self.move=lambda v:v
        self.add('curb','brick',edge_belt(path,.058,.231,27.701,28.616))
        self.add('curbcap','stone',edge_belt(path,.142,.274,28.616,28.765))
        for i,(p,q) in enumerate(zip(path,np.roll(path,-1,axis=0))):
            self.move,w=frame([p,q])
            # At the narrow decks an outer raised header is supported by the end wall.
            for j,s in enumerate([-1,1] if w>9 else [1]):
                x=s*(w*.5-.734)
                z=17.18 if w>9 else 20.171
                pref=f'outer{i}_{j}'
                self.bx(pref+'leg','brick',x-.299,x+.299,-.433,.067,z-.187,25.07)
                self.add(pref+'cap','cream',prism([(-.48,25.07),(.069,25.07),(.069,26.01),(-.035,26.01)],0,x-.321,x+.321))
            if not self.near:continue
            x=-w/2+.822
            self.bx(f'leader{i}','iron',x-.068,x+.068,-.177,.015,20.625,27.578)
            self.bx(f'box{i}','patina',x-.237,x+.237,-.304,.028,27.179,27.625)
        for i,(x,y,phi)in enumerate([(0,-8.46,0),(8.406,0,pi/2),(0,8.46,pi),(-8.468,0,-pi/2)]):
            self.move=lambda v:v@rot(phi)+[x,y,0.]
            for j,sg in enumerate((-1.,1.)):
                cx=sg*7.497
                pref=f'upper{i}_{j}'
                self.bx(pref+'brick','brick',cx-.362,cx+.362,-.416,.076,27.837,34.579)
                for k,z in enumerate((30.874,34.579)):
                    run=.533 if k==0 else .485
                    self.add(pref+f'cap{k}','cream',prism([(-run,z),(.037,z),(.037,z+1.10),(-.021,z+1.1)],0,cx-.379,cx+.379))
                if not self.near:continue
                X=sg*6.593
                self.bx(pref+'leader','copper',X-.084,X+.084,-.193,.031,27.862,36.776)
                self.bx(pref+'pot','patina',X-.247,X+.247,-.298,.04,36.253,36.803)
    def caps(self):
        self.move=lambda t:t
        n=32 if self.near else 16
        for i,(z,r,h)in enumerate([(37.211,1.453,.566),(41.305,1.449,.197)]):
            self.add(f'stairband{i}','stone',cylinder(-4.32,8.99,r,z,z+h,n))
        for i,(z,Z,r)in enumerate([(50.063,50.30,1.652),(52.782,53.003,1.31),(55.308,55.449,.944)]):
            self.add(f'rim{i}','zinc',cylinder(0.,0.,r,z,Z,16 if self.near else 8))
        if self.near:
            for j in range(8):
                phi=j*pi/4
                # The spire ribs are tied into the taper continuously.
                self.move=lambda t:t@rot(phi)
                self.add(f'rib{j}','stone',prism([(-1.409,50.18),(-1.151,50.18),(-.416,57.042),(-.684,57.042)],0,-.072,.072))
