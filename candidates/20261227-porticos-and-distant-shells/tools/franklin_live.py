"""Map the preserved Franklin Field outline, track sheet and each mid-tier crest to a 1024px PBR set."""
from franklin_final import *
from bake_far import compact,reserve_gaps,measure,texels,sample_correspondence,encode_png,rewrite,unit,blend3,matches
from palette import sample,encode
from scipy.ndimage import distance_transform_edt
from PIL import Image
from uv_study import ROLES
from chart import area2
from surface import flat
S=1024
def cap_intervals(mid,B):
    # Work along measured arc length. Respect corners where a cap is rotated.
    line=shapely.LineString(B[:,:2])
    positions=[]
    for p,t in pieces((mid.p,mid.t)).values():
        if p[:,2].min()>24.98 and p[:,2].max()>26.1:
            d=shapely.line_locate_point(line,shapely.points(p[:,:2]))
            positions.append([float(d.min()),float(d.max())])
    assert len(positions)==128
    a=np.array(sorted(positions))
    assert np.min(a[1:,0]-a[:-1,1])>0
    return a
def make_uv(v,t,ids,bounds,B):
    n=len(B)-1
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B[:,:2],axis=0),axis=1))]
    r0,r1,floor_end,all_=bounds
    top=(ids>=r0)&(ids<r1)
    pitch=(ids>=r1)&(ids<floor_end)&(np.max(abs(v[t][:,:,2]-.013),1)<.0001)
    plain=~(top|pitch)
    remaining=subset(v,t,plain)
    compacted,atlas=compact(*remaining,S,8)
    q=np.zeros((len(t),3,2))
    q[plain]=compacted*[.32,.551]
    q[pitch]=(np.array([684.,280.])+v[t[pitch],:2]*[3.22,3.88])/S
    assert q[pitch,: ,0].min()>.325 and q[pitch].max()<.995
    assert top.sum()==6*n
    step=np.zeros((len(t),3));kind=np.full(len(t),-1);wing=np.full(len(t),-1)
    for i in np.flatnonzero(top):
        group,local=divmod(ids[i]-r0,2*n)
        part,second=divmod(local,2)
        # strip(a,b): triangles [a_i,a_(i+1),b_i] and [a_(i+1),b_(i+1),b_i]
        x=np.array([1,1,0] if second else [0,1,0])
        y=np.array([0,1,1] if second else [0,0,1])
        side=0 if part==0 else 2 if part==n-1 else 1
        left,right=[(0,1),(1,n-1),(n-1,n)][side]
        s=dist[part+x];step[i]=s
        uv_x=12.+(S-24.)*(s-dist[left])/(dist[right]-dist[left])
        base=574+side*150
        if group==0:
            uv_y=base+103+(v[t[i],2]-25.12)*4
            assert np.allclose(v[t[i],2],np.where(y,26.12,-.53),atol=.001)
        elif group==1:uv_y=base+118+9*y
        else:uv_y=base+137+8*y
        q[i]=np.stack([uv_x,uv_y],1)/S
        kind[i]=group;wing[i]=side
    q=q.astype('f4').astype('f8')
    before=q.copy();q,num=reserve_gaps(q,S)
    assert np.allclose(before[top],q[top])
    for arr in [q,q.astype('f2').astype('f8')]:
        metrics=measure(arr)
        assert not metrics['small'] and not metrics['intersections'],metrics
    atlas.update(reallocated=num,fp16=metrics)
    return q,step,kind,wing,atlas
def run(root,geo,out):
    row=j(root/'index.json')[K]
    src=root/'staged'/K;stem=row['base']+'_LOD2';nm=stem+'.fbx'
    cache=root/'cache'/K/(nm+'.npz')
    old,win=data(root/'cache',K,row['base'],2)
    mid,_=data(root/'cache',K,row['base'],1)
    v,t=mesh(geo/(K+'.npz'));meta=j(geo/(K+'.json'))
    ids=np.asarray(meta['keep'])
    bounds=meta['ends'];B=np.asarray(meta['profile'])
    windows=cap_intervals(mid,B)
    q,s,kind,wing,atlas=make_uv(v,t,ids,bounds,B)
    body=Mesh(v,t,q)
    hit=texels(q,S)
    good=hit>=0
    assert np.bincount(hit[good],minlength=len(t)).min()>0
    orig,roll=matches(v,t,old)
    uv,ff,w,selected,wb,diag=sample_correspondence(old,body,orig,roll,hit,S)
    xyz=blend3(body.tri[ff],w)
    # Top-down from above the pitch, below the lower deck so that track lane
    # markings, end zones and the playing surface are all sampled in depth order.
    horizontal=(body.n[ff,2]>.999)&(ids[ff]>=bounds[1])&(ids[ff]<bounds[2])&(abs(xyz[:,2]-.013)<.0002)
    p=xyz[horizontal].copy();p[:,2]=.11
    i,dist,b=old.cast(p,np.broadcast_to([0.,0.,-1.],p.shape))
    available=(i>=0)&(dist<.28)
    ix=np.flatnonzero(horizontal)[available]
    uv[ix]=old.sample(i[available],b[available])
    # Sample the fine white lane, yard and end-zone lines over the footprint
    # of a texel. A single centre ray leaves holes in subpixel paint.
    from palette import srgb_decode,srgb_encode
    sum_rgb=np.zeros((len(ix),3));mass=np.zeros(len(ix))
    color=np.asarray(Image.open(src/(stem+'_BaseColor.png')))
    for dx in (np.arange(4)+.5)/4-.5:
        for dy in (np.arange(4)+.5)/4-.5:
            r=p[available]+[dx/3.22,dy/3.88,0.]
            i,h,b=old.cast(r,np.broadcast_to([0.,0.,-1.],r.shape))
            seen=(i>=0)&(h<.28)
            rgb=sample(color,old.sample(i[seen],b[seen]),'BaseColor')[:,:3]
            sum_rgb[seen]+=srgb_decode(rgb)
            mass[seen]+=1.
    field_rgb=encode(srgb_encode(sum_rgb/mass[:,None].clip(1.,None)))
    # Stamp opaque cap widths from the actual individual mid-tier positions. All
    # three visible surfaces use the same metric arc-length coordinate.
    cap=(kind[ff]>=1)|((kind[ff]==0)&(xyz[:,2]>=25.12))
    dist=(s[ff]*w).sum(1)
    k=np.clip(np.searchsorted(windows[:,0],dist,side='right')-1,0,len(windows)-1)
    solid=(dist>=windows[k,0])&(dist<=windows[k,1])
    stamp=cap&solid
    stats=[]
    for a in [0,1,2]:
        count=np.bincount(k[stamp&(kind[ff]==a)],minlength=128)
        assert count.min()>0,(a,count.min())
        stats.append([int(count.min()),int(count.max())])
    mask=~cap|solid
    assert np.all(mask[xyz[:,2]<24.99])
    # Use the original cap swatch on each side and the original flat normal.
    candidates=np.flatnonzero(old.tri[:,:,2].min(1)>24.98)
    for face in [0,1,2]:
        ii=np.flatnonzero((kind[ff]==face)&cap)
        idx=candidates[old.n[candidates,2]>.99] if face==1 else candidates[abs(old.n[candidates,2])<.01]
        factors=body.n[np.unique(ff[ii])]@old.n[idx].T
        choices=idx[factors.argmax(1)]
        uv[ii]=old.uv[choices[np.searchsorted(np.unique(ff[ii]),ff[ii])]].mean(1)
    # A chart guard prevents neighbouring colours entering the UV islands.
    y,x=distance_transform_edt(~good,return_distances=False,return_indices=True)
    dest=out/'edits'/K;dest.mkdir(exist_ok=True,parents=True)
    files={}
    for role in ROLES:
        name=stem+'_'+role+'.png'
        path=src/name
        ref=np.asarray(Image.open(path))
        pixels=np.empty((S,S,ref.shape[2]),'u1')
        rgb=encode(sample(ref,uv,role))
        if role=='BaseColor':
            assert ref[:,:,3].min()==255
            rgb[ix[mass>0],:3]=field_rgb[mass>0]
            rgb[:,3]=mask.astype('u1')*255
        if role=='Normal':assert np.all(ref==[128,128,255])
        pixels[good]=rgb
        pixels[~good]=pixels[y[~good],x[~good]]
        raw=encode_png(path.read_bytes(),pixels)
        (dest/name).write_bytes(raw)
        files[role]=dict(side=S,bytes=len(raw))
    info=rewrite(src/nm,cache,dest/nm,v,t,q)
    save(out/'records'/(K+'.json'),dict(model=info,atlas=atlas,materials=files,mid_crest_s_m=windows.tolist(),
        alpha_coverage_by_strip_min_max=stats,projected_pitch_hits=int(available.sum()),projected_pitch_samples=len(p),initial=diag))
    print('Franklin',len(t),stats,files,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
