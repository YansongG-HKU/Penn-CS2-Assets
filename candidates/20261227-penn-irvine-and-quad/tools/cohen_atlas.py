from cohen_shell import *
from panelatlas import *
def pri(c):
    if c.mat in ['iron','redwood']:return .76
    if c.mat in ['face','sand','stairs','wood','column']:return 1.25
    return 1.
from rays import bary,blend3
from texture_finish import encode_png
from uv_study import ROLES
from PIL import Image
from palette import sample
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from chart import area2
def glass(h,src):
    # Preserve the 84 exterior window cell assignments. Fit the 24 centre/facet
    # openings to the 24 vacated cells in the original 5 x 5 atlas.
    old=list(groups(src).values())
    windows=list(h.panes.values())
    def center(t):return (t.min((0,1))+t.max((0,1)))/2
    A=np.stack([center(t)for t in windows])
    B=np.stack([center(src.tri[g]) for g in old])
    d=cdist(A,B)
    assert len(A)==len(B) and sum(d.min(1)<.04)==84
    costs=d.copy();costs[d<.04]-=1.e4
    i,j=linear_sum_assignment(costs)
    assert (d[i,j]<.04).sum()==84
    UV=[]
    for a,b in zip(i,j):
        t=windows[a]
        g=old[b];q=src.uv[g];n=normal(t)[0]
        assert np.dot(n,normal(t).T).min()>.99 and abs(n[2])<.001
        up=np.array([0.,0.,1.]);axes=np.stack([np.cross(up,n),up])
        xy=t@axes.T
        scale=np.min(np.ptp(q,axis=(0,1))/np.ptp(xy,axis=(0,1)))
        out=(xy-center(xy))*scale+center(q)
        assert np.all((out*5).astype(int)==(q.mean((0,1))*5).astype(int))
        UV.append(out)
    uv=np.concatenate(UV)
    for V in [uv,uv.astype('f2').astype('f8')]:
        report=measure(V)
        assert not report['intersections'] and not report['small']
    return geometry(np.concatenate(windows),uv)
colors={'granite':(97,94,91),'ashlar':(126,114,101),'light':(179,166,138),'stone':(139,144,132),'brick':(136,78,62),
        'sand':(172,166,144),'face':(172,166,144),'warm':(155,138,111),'roof':(47,48,55),'iron':(31,34,35),
        'redwood':(93,49,35),'wood':(123,69,52),'column':(143,96,79),'dark':(39,33,31),'stairs':(136,131,125)}
wall={'face','granite','ashlar','sand','stone'}
def value(m,role):
    if role=='BaseColor':return (*colors[m],255)
    if role=='Emissive':return (0,0,0,255)
    if role=='Normal':return (128,128,255,255)
    if role=='ControlMask':
        if m in ['iron','redwood','wood','dark']:return (0,0,0,255)
        if m=='roof':return (0,0,255,0)
        if m in wall or m=='stairs':return (0,255,0,0 if m in ['granite','stairs'] else 255)
        return (255,0,0,255)
    return (102,0,0,127) if m=='roof' else (0,0,0,dict(iron=127,granite=115,ashlar=76,dark=127,stone=38).get(m,51))
def paint(tiles,role):
    s=tiles.S
    def patch(c,u,v,dst,turn):
        m=c.mat;dst[:]=value(m,role)
        if m not in wall|{'roof'}:return
        # Coordinate-continuous staggered courses are derived in local metres.
        # Do not stamp the original photo or externally sourced textures onto any surface.
        origin=c.origin
        v0=origin@c.axis[1];u0=origin@c.axis[0]
        V=v+v0;U=u+u0
        if m=='face' and abs(c.norm[2])<.3:
            lo=np.broadcast_to(origin[2]+u*c.axis[0,2]+v*c.axis[1,2]<2.39,dst.shape[:2])
            dst[lo]=value('granite',role)
        if role not in ('Normal','BaseColor'):return
        if m=='roof':
            h,w=.277,.336
        elif m=='ashlar':h,w=.61,1.268
        elif m=='granite':h,w=.33,.693
        else:h,w=.314,.69
        y=np.floor(V/h);x=np.floor(U/w+.5*(y%2))
        d=(U/w+.5*(y%2)-x-.5)*w
        e=(V/h-y-.5)*h
        thick=.036 if m!='roof' else .026
        a=np.clip(1-(.5*w-abs(d))/thick,0.,1.)
        b=np.clip(1-(.5*h-abs(e))/thick,0.,1.)
        if s==1024:a*=.48;b*=.48
        if role=='Normal':
            strength=20 if m!='roof' else 13
            nu=(np.sign(d)*a*strength).astype(int)
            nv=(np.sign(e)*b*strength).astype(int)
            dst[:,:,0]=128-nv if turn else 128+nu
            dst[:,:,1]=128+nu if turn else 128+nv
            dst[:,:,2]=np.round(127.5+np.sqrt(127.5**2-nu**2-nv**2))
        else:
            # Cadenced mortar and subtle non-uniform stone tones at the same scale for each level.
            jitter=((x*79+y*29+x*y*11+13*x*x+41*y*y)%193/193.-.5)
            val=np.round(jitter*(11 if m=='roof' else 15)-np.maximum(a,b)*(12 if m=='roof' else 29))
            dst[:,:,:3]=np.clip(dst[:,:,:3]+val[:,:,None],0,255)
    if role=='Emissive':return np.broadcast_to(np.array([0,0,0,255],'u1'),(s,s,4))
    return tiles.paint(value('iron',role),patch)
def reprojection(mid,far,S,h):
    ids=texels(far.uv,S)
    y,x=np.where(ids>=0)
    f=ids[y,x];q=far.uv[f];N=far.n[f]
    P=blend3(far.tri[f],bary(q,np.c_[x+.5,S-y-.5]/S))
    j,d,w=mid.cast(P+N*.36,-N)
    keep=(j>=0)&(d<.355)&(np.einsum('ij,ij->i',N,mid.n[j])>.65)
    # Exclude the rail shadows and horizontal landing. Transfer only visible vertical ornament.
    allow=np.array([not k.startswith(('handrail','support')) and abs(n[2])<.65 for k,(_,t)in h.m.items() for n in normal(t)])
    keep&=allow[j]&(abs(N[:,2])<.56)
    return y[keep],x[keep],mid.sample(j[keep],w[keep])
def main(root,dest):
    halls=[Hall(i) for i in range(3)]
    win=glass(halls[0],fbx(root,K,0,'_Win')[1])
    result=dict(window_count=len(halls[0].panes),wings_original_cells=84,centre_reassigned=24,levels={})
    levels=[Tiles(halls[:2],4096,5,6,pri),Tiles(halls[2:],1024,4,6,pri)]
    bodies=[]
    for l,h in enumerate(halls):
        m=geometry(h.data(),levels[l//2].assign(l%2))
        assert not any(topology(m.p,m.t).values())
        assert np.array_equal(np.concatenate(list(h.panes.values())),win.tri)
        result['levels'][l]=dict(body=generate(root,dest,K,l,'',m),windows=generate(root,dest,K,l,'_Win',win))
        bodies.append(m)
    result['atlas']=[t.stat for t in levels]
    y,x,q=reprojection(bodies[1],bodies[2],1024,halls[1])
    result['trim_texels']=len(x)
    out=dest/'edits'/K
    for l,t in enumerate(levels):
        f=fbx(root,K,2*l)[0]
        for role in ROLES:
            src=f.with_name(f.stem+'_'+role+'.png')
            image=paint(t,role)
            if l and role in ['BaseColor','ControlMask','MaskMap']:
                donor=np.asarray(Image.open(out/src.name.replace('_LOD2','')))
                image[y,x]=np.clip(np.round(sample(donor,q,role)),0,255).astype('u1')
            (out/src.name).write_bytes(encode_png(src.read_bytes(),image))
            print(src.name,(out/src.name).stat().st_size,flush=True)
    save(dest/'records'/(K+'.json'),result)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
