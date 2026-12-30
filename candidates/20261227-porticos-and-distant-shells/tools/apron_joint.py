"""Choose more rim vertices where the measured apron passes over tall return walls."""
from annulus_fit_c import boundary
from shell_parts import *
from scipy.optimize import minimize
import shapely
def sector_fit(v,n):
    ref=shapely.Polygon(v);area=ref.area
    # Retain nodes at the two exact edge crossings of the west concourse.
    u=np.asarray(v)
    def near(x,y):return int(np.argmin(np.linalg.norm(v-[x,y],axis=1)))
    def intersect(y):
        a,b=sorted(shapely.get_coordinates(ref.intersection(shapely.LineString([[-150.,y],[150.,y]])))[:,0])
        return np.array([a,y])
    # Counter-clockwise in XY. Bearings come from the Blender slab corners.
    anchors=[intersect(-38.),v[near(-94.,-40.)],v[near(-63.,-62.)],v[near(-48.,-65.)],
        v[near(-20.,-65.)],v[near(27.,-65.)],v[near(38.,-64.)],v[near(44.,-63.)],
        v[near(73.,-48.)],v[near(90.,-27.)],v[near(94.,-20.6)],v[near(96.,-13.)],v[near(97.,-6.)],
        v[near(98.,2.)],v[near(97.,9.)],v[near(96.,17.)],v[near(94.,23.6)],v[near(91.,30.)],v[near(75.,52.)],
        v[near(51.,66.)],v[near(44.,67.)],v[near(37.,68.)],v[near(32.,68.)],v[near(-9.,68.)],v[near(-42.,68.)],
        v[near(-49.,68.)],v[near(-56.,67.)],v[near(-82.,54.)],v[near(-92.,44.)],intersect(41.),[-106.7,14.],[-106.5,-11.]]
    x=np.array(anchors)
    focus=shapely.union_all([shapely.box(91.3,-35,109,38),shapely.box(-84.8,-70.,70,-63.1),shapely.box(-84.8,65.1,70,72),
        shapely.box(-112,-38.01,-84.5,-35.),shapely.box(-112,38.,-84.5,41.01)])
    def fraction(g):return g.area+45*g.intersection(focus).area
    def cost(q):
        g=shapely.Polygon(q)
        return fraction(g.symmetric_difference(ref)) if g.is_valid else 1e12
    while len(x)>n:
        i=min(range(len(x)),key=lambda i:cost(np.delete(x,i,0)))
        x=np.delete(x,i,0)
    # Refine chord bias at the actual changes of support. Leave lower
    # priority portions near their original edge for visual continuity.
    step=x.ravel()
    def obj(z):
        g=shapely.Polygon(z.reshape(-1,2))
        if not g.is_valid:return 1e9
        return cost(z.reshape(-1,2))+.4*((z-step)**2).sum()
    opt=minimize(obj,step,method='L-BFGS-B',bounds=[(a-3,a+3)for a in step],options=dict(maxiter=42))
    return opt.x.reshape(-1,2)
def ground(v,n):
    shape=shapely.Polygon(v)
    # The track top and its soffit are separated by only 14 cm. Cover the
    # entire playable surface using the track UV coordinates, retain real
    # contact samples on the underside and the exposed western lip.
    x=np.array([[-102.,-24.],[-82.,-48.],[-52.,-63.],[47.,-63.],[78.,-49.],[95.,-19.],[95.,26.],[72.,53.],[43.,67.],[-53.,67.],[-82.,50.],[-102.,27.]])
    def cost(z):
        g=shapely.Polygon(z)
        if not g.is_valid:return 1e8
        e=g.symmetric_difference(shape)
        return e.area+75*g.difference(shape).area+6*e.intersection(shapely.box(-120,-38.,-82,41.)).area
    while len(x)>n:
        i=min(range(len(x)),key=lambda i:cost(np.delete(x,i,0)))
        x=np.delete(x,i,0)
    opt=minimize(lambda q:cost(q.reshape(-1,2)),x.ravel(),method='L-BFGS-B',bounds=[(c-7,c+7)for c in x.ravel()],options=dict(maxiter=42))
    return opt.x.reshape(-1,2)
def floor(m,count,topn,phase=0.):
    p,t=m;tri=p[t];tri=tri[np.all(abs(tri[:,:,2]+.127)<.001,axis=1)]
    shape=shapely.union_all(shapely.polygons(tri[:,:,:2]))
    v=np.asarray(shape.exterior.coords)[:-1];h=np.asarray(shape.interiors[0].coords)[:-1]
    from apron_union import align
    x,y=align(v,sector_fit(v,count),ground(v,topn),phase);xi=boundary(h,10)
    outerring=shapely.Polygon(x,[xi])
    assert outerring.is_valid, (x,xi)
    faces=[]
    for q in shapely.get_parts(shapely.constrained_delaunay_triangles(outerring)):
        a=footprint_ring(np.array(q.exterior.coords)[:3],-.127)
        faces.append(a if normal(a[None])[0,2]<0 else a[::-1])
    top=footprint_ring(y,.013)
    return tris([fill_ring(top),np.asarray(faces)])
