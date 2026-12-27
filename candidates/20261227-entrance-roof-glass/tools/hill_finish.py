"""Restore the verified Hill entrance from the second archive under the live file contract."""
import sys,json
from surface import *
from hill_roof import make_far,landmarks
from palette import sample
from texture_finish import hemisphere,encode_png,masks
from PIL import Image
from uv_study import ROLES
from scipy.ndimage import maximum_filter

K='Penn/HillCollegeHouse'
OLD='NA_HillCollegeHouseTrial_10x6'
NEW='NA_HillCollegeHouse_10x6'
def fix(a,near,work):
    bad=np.where(abs(area2(a.q.astype('f2').astype('f8')))<1e-12)[0]
    assert len(bad)==12
    v=a.q.copy();changes=[]
    for s,t in zip(bad[:6],bad[6:]):
        ij=[s,t]
        q=a.q[ij]
        p=a.tri[ij]
        assert len(np.unique(p.reshape(-1,3),axis=0))==4
        if not np.any(area2(q)):
            assert np.ptp(q,axis=(0,1)).max()==0
            scale=p[:,:,1:3]
            ext=np.ptp(scale,axis=(0,1))
            assert np.allclose(ext,[3.1,.08],atol=.0001)
            u=q+((scale-scale.min((0,1)))/ext-.5)*3/4096
        else:
            assert np.all(np.sign(area2(q))==np.sign(area2(q))[0])
            for i in range(0,400):
                for k in (1,-1):
                    u=q+[i*k/(256*4096),0.]
                    if np.all(np.sign(area2(u.astype('f4').astype('f2').astype('f8')))==np.sign(area2(q))):break
                else:continue
                break
            else:raise ValueError('insufficient UV separation')
        v[ij]=u
        changes.append(dict(ids=[int(s),int(t)],delta_max_texels=float(np.max(abs((u-q)*4096)))))
    info=dict(charts=changes,samples_per_role=0,role_max_255={})
    weights=np.array([[i,j,3-i-j] for i in range(4) for j in range(4-i)])/3
    uq=lambda x: (weights@x[bad]).reshape(-1,2)
    for role in ROLES:
        img=np.asarray(Image.open(a.f.parent/(OLD+'_'+role+'.png')))
        change=abs(sample(img,uq(a.q),role)-sample(img,uq(v),role))
        info['role_max_255'][role]=float(change.max())
        info['samples_per_role']=len(change)
    set_uv(a.g,bad,v[bad]);a.q=map_uv(a.g)
    assert np.min(abs(area2(a.q.astype('f4').astype('f2').astype('f8'))))>1e-12
    for (fieldname,previous),add in zip(tangent_data(a.g),tangent_basis(a.tri[bad],a.q[bad],a.n[bad])):
        previous[bad]=add@a.inv
        replace(a.g,fieldname,previous)
    if a.level==1:
        pinsets=landmarks(near); pins=np.concatenate(pinsets)
        info['metalwork']=a.write(work,[],near.tri[pins],near.q[pins],near.n[pins],np.repeat(np.arange(len(pinsets)),12))
    else:
        (work/K).mkdir(exist_ok=True,parents=True)
        write(a.root,a.version,work/K/a.name)
    return info

def run(arc,arccache,src,cache,out):
    work=out/'work';ed=out/'edits'/K
    ed.mkdir(parents=True,exist_ok=False)
    old=[Asset(arc,arccache,K,OLD,i) for i in range(3)]
    ref=[Asset(src,cache,K,NEW,i) for i in range(3)]
    result={'body':{},'maps':{}}
    for i,(a,b) in enumerate(zip(old,ref)):
        assert np.array_equal(a.R,b.R)
        info=fix(a,old[0],work) if i<2 else make_far(*old,work)
        f,ver=parse_fbx.parse(str(work/K/a.name))
        assert ver==b.version
        geom=node(f,'Objects/Geometry')
        b.g.elems[:]=geom.elems
        dest=ed/b.name
        write(b.root,b.version,dest)
        assert b'Trial_10x6' not in dest.read_bytes()
        result['body'][b.name]=dict(source_archive=digest(a.f),reference=digest(b.f),result=digest(dest),details=info)
    for l in [0,2]:
        a,b=old[l],ref[l]
        for role in ROLES:
            archive=a.stem+'_'+role+'.png'
            current=b.stem+'_'+role+'.png'
            oldf=arc/K/archive
            live=src/K/current
            native=work/K/archive
            chosen=native if native.is_file() else oldf
            v=chosen.read_bytes()
            tex=np.asarray(Image.open(chosen))
            base=np.asarray(Image.open(live))
            info={}
            if l==2 and role=='Normal':
                uv_now=map_uv(ref[2].g)
                hit=masks(uv_now,1024)
                tex,info=hemisphere(tex,hit)
                v=encode_png(v,tex)
            if l==2 and role=='Emissive':
                # Protect the toned live emission. Restrict any change to the
                # newly sampled deck and pin atlas, excluding pre-existing wall UV.
                uid=map_uv(ref[2].g)
                reserved=maximum_filter(masks(uid[-188:],1024),size=9)
                info['nonblack_live_swatch_pixels']=int(np.count_nonzero(np.any(base[:,:,:3],axis=2)&reserved))
                tex=base.copy()
                tex[reserved]=np.asarray(Image.open(oldf))[reserved]
                v=encode_png(live.read_bytes(),tex)
            info.update(n_pixels=int(np.count_nonzero((tex!=base).any(axis=2))),channels=tex.shape[-1],size=len(tex))
            if info['n_pixels']:(ed/current).write_bytes(v)
            result['maps'][current]=info
    (out/'changes.json').write_text(json.dumps(result,indent=1)+'\n')
    for k,v in result['body'].items():
        print(k,v['details'].get('role_max_255',{}))
    print(result['maps'])
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
