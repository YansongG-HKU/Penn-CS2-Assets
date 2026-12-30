"""Share all 1,186 existing Wistar window outlines across all LODs.
Near and middle are stationary. Offset each far pane rigidly along the normal
of its narrowest source face, then verify the complete readback separately."""
from room_batch import choice,verify
from room_apply import patch
from components import components
from anchor_faces import fbx
from surface import Asset,normal,parse_fbx,node,map_uv
from replace_mesh import rewrite
from review import j,save
from pathlib import Path
import numpy as np,sys,os
K='Penn/WistarInstitute'
def design(root,dest):
    m=Asset(root/'staged',root/'cache',K,j(root/'index.json')[K]['base'],0,'_Win')
    src=[fbx(root,K,i,'_Win')for i in range(3)]
    w=src[0][1];q=w.uv.astype('f8')
    assert all(np.array_equal(getattr(w,r),getattr(src[1][1],r))for r in ('p','t','uv'))
    os.environ['STITCH']='.021'
    info,plan=choice([q],True,2,.00118,19)
    u=plan[0]
    assert not info['solver_left'] and verify(q,u,np.zeros(len(q)),True)
    path=dest/'edits'/K
    assert not path.exists()
    raw=[]
    for f,mesh in src[:2]:
        raw.append(patch(f,mesh,u,path,True))
    tree,_=parse_fbx.parse(str(path/src[0][0].name))
    final=map_uv(node(tree,'Objects/Geometry'))
    assert np.array_equal(final.astype('f4'),u.astype('f4'))
    a=components(w.p,w.t,.00001)
    n=normal(m.tri);new=m.p.copy();centerline=[]
    assert len(a)==1186
    for g in a:
        # Use one vector per connected window. Splitting a glazing face
        # normal-by-normal would open gaps on non-axis-aligned corners.
        ix=g[np.argmin(w.area[g])]
        z=n[ix]
        pts=np.unique(m.t[g])
        new[pts]=m.p[pts]+z*.013
        centerline.append(int(ix))
    assert np.max(np.linalg.norm(new-m.p,axis=1)-.013)<.000001
    assert np.min(np.linalg.norm(new-m.p,axis=1))>.012999
    f,_=src[2]
    config=rewrite(f,root/'cache'/K/(f.name+'.npz'),path/f.name,new,m.t,final,m.n)
    save(dest/'records'/(K+'-Win.json'),dict(groups=len(a),plan=info,aligned_m=.013,source_axis_faces=centerline,
        near_mid=raw,far=config,description='The old far projection had fragmented coplanar glazing. Use only the near segments and their own UV islands.'))
    print(K,len(a),config['before'],config['after'],config['delta_bytes'],flush=True)
if __name__=='__main__':design(*map(Path,sys.argv[1:3]))
