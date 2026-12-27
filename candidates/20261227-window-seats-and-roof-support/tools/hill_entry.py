"""Remove the old entrance's low-frequency albedo imprint between the jambs. No re-atlas, no resampling of normal or mask files."""
from hill_seat import K,fbx
from palette import save_png
from pathlib import Path
import sys,numpy as np
from PIL import Image
from review import j,save
from fbx_helpers import digest
from scipy.ndimage import gaussian_filter,gaussian_filter1d
D=38
X=487
Y=3848
def project(src):
    # The patch and safety pixels must belong exclusively to the flat + entrance side of the brick wall.
    rows=[]
    for l in [0,1]:
        _,m=fbx(src,K,l)
        u=m.uv*np.array([4096,-4096])+[0,4096]
        lo=u.min(1);hi=u.max(1)
        mask=((lo[:,0]<X+D+2)&(hi[:,0]>X-2)&(lo[:,1]<Y+D+2)&(hi[:,1]>Y-2))
        assert mask.sum()==4 and np.max(abs(m.tri[mask,:,1]+18))<.00012 and np.max(m.n[mask,1])<-.9999
        pts=m.tri[mask].reshape(-1,3)
        M=np.c_[u[mask].reshape(-1,2),np.ones(12)]
        P=np.linalg.lstsq(M,pts,rcond=None)[0]
        assert np.max(abs(M@P-pts))<.00012
        q=np.array([[X,Y,1],[X+D,Y+D,1]])@P
        rows.append(q.round(5).tolist())
    return rows
def path(src):
    return src/'staged'/K/(j(src/'index.json')[K]['base']+'_BaseColor.png')
def compare(A):
    center=A[3858:3876,496:520].astype(float)
    sides=A[np.r_[3840:3851,3883:3894],496:520].astype(float)
    return dict(center_mean_RGB=center.mean((0,1)).round(4).tolist(),adjacent_mean_RGB=sides.mean((0,1)).round(4).tolist(),
                center_std_RGB=center.std((0,1)).round(4).tolist())
def repair(src,out):
    chosen=project(src)
    f=path(src)
    image=np.array(Image.open(f));assert image.shape==(4096,4096,3)
    y,x=np.mgrid[Y:Y+D,X:X+D]
    target=image[y,x].astype(float)
    # Estimate the course colour from the same elevations directly on either side of the old phantom.
    reference=np.stack([image[3840:3851,X:X+D].mean(0),image[3883:3894,X:X+D].mean(0)])
    reference=gaussian_filter1d(reference,1.25,axis=1)
    mix=np.clip((y-3845)/43.,0.,1.)[:,:,None]
    low=gaussian_filter(target,(1.05,.88,0.))
    neighbours=(1.-mix)*reference[0]+mix*reference[1]
    mask=np.minimum.reduce([(x-X)/5.,(X+D-1-x)/3.,(y-Y)/5.,(Y+D-1-y)/5.]).clip(0.,1.)[:,:,None]
    patch=target+mask*(neighbours-low)
    p=np.rint(patch.clip(0,255)).astype('u1')
    raw,n=save_png(f.read_bytes(),[p],[(X,Y)],D)
    outpath=out/'edits'/K/f.name
    outpath.parent.mkdir(parents=True,exist_ok=True)
    outpath.write_bytes(raw)
    print(n,len(raw),f.stat().st_size,chosen,flush=True)
def verify(a,b,out):
    orig,now=map(path,[a,b])
    A,B=[np.array(Image.open(f))for f in (orig,now)]
    mask=(A!=B).any(2)
    count=int(mask.sum());assert count>0 and count==mask[Y:Y+D,X:X+D].sum()
    assert project(a)==project(b)
    assert all(j(a/'index.json')[K]['final'][f]==j(b/'index.json')[K]['final'][f]for f in j(a/'index.json')[K]['final'] if f!=orig.name and not f.endswith('.fbx'))
    p,q=compare(A),compare(B)
    assert p['adjacent_mean_RGB'][0]-p['center_mean_RGB'][0]>15. and abs(q['adjacent_mean_RGB'][0]-q['center_mean_RGB'][0])<1.
    save(out,dict(x_y_width=[X,Y,D],corners_m_per_tier=project(a),name=orig.name,changed_texels=count,
        before=p,after=q,sha256=[digest(orig),digest(now)],byte_change=now.stat().st_size-orig.stat().st_size))
if __name__=='__main__':
    if sys.argv[1]=='verify':verify(*map(Path,sys.argv[2:]))
    elif sys.argv[1]=='build':repair(*map(Path,sys.argv[2:]))
