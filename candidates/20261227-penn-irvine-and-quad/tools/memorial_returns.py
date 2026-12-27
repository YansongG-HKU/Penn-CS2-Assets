"""Cap the physically exposed ends of the tower's sawn stone, sill and frame pieces only."""
from memorial_shell import K,survey
from anchor_faces import *
from bake_far import texels
from texture_finish import encode_png
from uv_study import ROLES
from PIL import Image
from plate_rays import pairs
from loft import panel
from glass_metrics import measure
from scipy.ndimage import maximum_filter
def strips(l):
    # Trim the cut back to the tower wall, never duplicate the passage lining.
    c=np.vstack([[2.1,.6],survey()])
    patches=[]
    for sign in (1,-1):
        for k,(a,b) in enumerate(zip(c[:7],c[1:7])):
            dx,dz=b-a
            def run(lo,hi,y,Y,mat):
                if hi-lo<1e-6:return
                x,z=a+lo*(b-a)
                X,Z=a+hi*(b-a)
                q=panel([(x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z)])
                if sign<0:q=q[:,::-1]*[-1.,1.,1.]
                patches.append((mat,q))
            def rang(z,Z,y,Y,mat):
                if dz>.001:run(max(0.,(z-a[1])/dz),min(1.,(Z-a[1])/dz),y,Y,mat)
            def span(x,X,y,Y,mat):
                if dx<-.001:run(max(0.,(X-a[0])/dx),min(1.,(x-a[0])/dx),y,Y,mat)
            # Three contiguous front ranges, including the recessed spandrel.
            zi=np.interp(1.8,c[:7,0][::-1],c[:7,1][::-1])
            rang(.6,zi,-11.2,-10.8,'stone')
            rang(zi,5.,-10.98,-10.8,'dark')
            rang(5.,5.42,-11.2,-10.8,'stone')
            # Courtyard sill, jamb and lintel returns. These terminate exactly at y=10.6.
            rang(.95,1.13,10.6,10.858,'stone')
            rang(1.13,3.05,10.6,10.728,'iron')
            rang(3.05,3.50,10.6,10.758,'stone')
            rang(4.05,4.27,10.6,10.640,'stone')
            span(.85,.97,10.6,10.728,'iron')
            span(0.,.045,10.608,10.688,'iron')
            if l==0:span(.39,.46,10.608,10.668,'iron')
    # The previous bore removed a 0.4 mm sliver on both paving ends. Close that cut at the lot boundary.
    for s in (-1,1):
        t=panel([[-2.1,-12.,-.0004],[2.1,-12.,-.0004],[2.1,-12.,0.],[-2.1,-12.,0.]])
        patches.append(('stone',t if s<0 else t[:,::-1]*[1,-1,1]))
    return patches
def reserve(root):
    a=[]
    for l in range(2):
        f,m=fbx(root,K,l)
        a.append(m.uv)
    q=np.concatenate(a);S=2048
    mask=(texels(q,S)>=0)|(texels(q.astype('f2').astype('f8'),S)>=0)
    # Include thin islands that happen to miss an individual texel centre.
    for t in q:
        if np.any(np.ptp(t,axis=0)<3/S):
            x,y=np.floor(t.min(0)*S).astype(int);X,Y=np.ceil(t.max(0)*S).astype(int)
            mask[max(0,S-Y-1):min(S,S-y+1),max(0,x-1):min(S,X+1)]=True
    slots=[];N=len(strips(0))
    for sz in (32,24,20,16,14):
        g=maximum_filter(mask,size=sz+8)
        y,x=np.where(g[sz:2048-sz:sz,sz:2048-sz:sz]==0)
        if len(y)>=N:
            slots=np.c_[x+1,y+1]*sz
            break
    assert len(slots)>=N
    return slots[:N],sz
def main(root,out):
    target=out/'edits'/K;book={};S=2048
    f,m=fbx(root,K,0)
    centers,size=reserve(root)
    print('tiles',len(centers),size,flush=True)
    def key(item):return item[0],item[1].round(6).tobytes()
    slots={key(p):t for p,t in zip(strips(0),centers)}
    for l in range(2):
        a=Asset(root/'staged',root/'cache',K,j(root/'index.json')[K]['base'],l)
        patches=strips(l)
        asset=[];uv=[]
        for item in patches:
            mat,t=item
            u,v=slots[key(item)]
            half=(size//2-5)
            pts=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*half+[u,S-v]
            r=pts[[[0,1,2],[0,2,3]]].astype('f8')/S
            # Snap to the imported reveal line in FBX coordinates. The existing orientation is about 0.25 microradians.
            t=t.copy()
            t[:,:,1][np.isclose(t[:,:,1],10.60,atol=1.e-7)]+=1.05e-6
            if np.all(abs(t[:,:,1])>11.99):
                # Preserve the tiny imported slope across the entire lot.
                from scipy.spatial import cKDTree
                distance,index=cKDTree(a.p).query(t.reshape(-1,3))
                assert max(distance)<.000005
                t=a.p[index].reshape(-1,3,3)
            asset.extend(t);uv.extend(r)
        for uv1 in (np.asarray(uv),np.asarray(uv).astype('f2').astype('f8')):
            assert measure(uv1)['intersections']==0
        book[l]=a.write(out/'edits',[],asset,uv)
    for role in ROLES:
        src=f.with_name(f.stem+'_'+role+'.png')
        img=np.asarray(Image.open(src)).copy()
        for (u,v),(tag,t)in zip(centers,strips(0)):
            data=dict(BaseColor=dict(stone=[161,153,134],dark=[49,42,36],iron=[26,25,25])[tag],
                      ControlMask=[255,0,0,255] if tag=='stone' else [0,0,0,255],Normal=[128,128,255],Emissive=[0,0,0,255],
                      MaskMap=[0,0,0,51 if tag=='stone'else 127])[role]
            r=size//2-1
            img[v-r:v+r,u-r:u+r,:len(data)]=data
        (target/src.name).write_bytes(encode_png(src.read_bytes(),img))
    save(out/'records'/'returns.json',book)
if __name__=='__main__':
    import sys
    main(*map(Path,sys.argv[1:3]))
