"""Fixed orthographic CPU rasterization from saved Blender readbacks, not a game capture."""
from pathlib import Path
import sys
import hashlib
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def unit(v):
    return v / np.linalg.norm(v,axis=-1,keepdims=True)


def draw_pair(root, family, key, width, height):
    d = root/'after'/family
    png = next(d.glob('*_LOD2_BaseColor.png')) if key == family else next(d.glob('*18x6_BaseColor.png'))
    tex = np.array(Image.open(png))[:,:,:3]
    a,b = [np.load(root/'readback'/f'{key}-{tag}.npz') for tag in ('before','after')]
    assert np.array_equal(a['t'],b['t'])
    eye = unit(np.array([.48,-1,.56]))
    sun = unit(np.array([.22,-.54,1.]))
    side = unit(np.cross([0,0,1],eye))
    up = np.cross(eye,side)
    v = a['t'] @ np.stack([side,-up,eye]).T
    lo,hi = v.min(axis=(0,1)),v.max(axis=(0,1))
    v -= (lo+hi)/2
    v *= .93*min(width/(hi[0]-lo[0]),height/(hi[1]-lo[1]))
    v[:,:,:2]+=[width/2,height/2]
    ids = np.full((height,width),-1,int)
    bary = np.zeros((height,width,3))
    depths = np.full((height,width),-1e9)
    for i in np.flatnonzero(a['face']@eye>1e-7):
        tri = v[i]
        x0,y0 = np.floor(tri[:,:2].min(0)).astype(int)
        x1,y1 = np.ceil(tri[:,:2].max(0)).astype(int)
        if x0==x1 or y0==y1:
            continue
        corners = tri[:,:2]
        matrix = np.vstack([corners.T,np.ones(3)])
        if abs(np.linalg.det(matrix))<1.e-10:
            continue
        y,x = np.mgrid[y0:y1,x0:x1]
        coords = np.stack((x+.5,y+.5,np.ones_like(x)),axis=2)
        w = coords@np.linalg.inv(matrix).T
        z = w @ tri[:,2]
        sl = np.s_[y0:y1,x0:x1]
        choose = (w.min(2)>=-1e-8)&(z>depths[sl])
        depths[sl][choose] = z[choose]
        ids[sl][choose] = i
        bary[sl][choose] = w[choose]
    mask = ids>=0
    idx = ids[mask]
    weights = bary[mask][:,:,None]
    images = []
    for m in (a,b):
        n = unit(np.sum(m['n'][idx] * weights,axis=1))
        t = np.sum(m['uv'][idx] * weights,axis=1)
        x,y = t[:,0]*tex.shape[1]-.5,(1-t[:,1])*tex.shape[0]-.5
        i,j = x.astype(int),y.astype(int)
        u,w=x-i,y-j
        rgb=sum(tex[j+dy,i+dx]*f[:,None] for dx,dy,f in
                [(0,0,(1-u)*(1-w)),(1,0,u*(1-w)),(0,1,(1-u)*w),(1,1,u*w)])
        shade = (.24+1.28*np.clip(n@sun,0,1))**.5
        frame = np.full((height,width,3),[237,242,246],np.uint8)
        frame[mask]=np.rint(np.clip(rgb*shade[:,None],0,255)).astype(np.uint8)
        images.append(frame)
    dif = np.abs(images[1].astype(int)-images[0].astype(int))[mask]
    views=[Image.fromarray(frame).resize((width//2,height//2),Image.Resampling.LANCZOS)
           for frame in images]
    return views, dict(foreground_samples=len(dif), max_rgb_delta=int(dif.max()),
                       mean_rgb_delta=round(float(dif.mean()),4), identical_silhouette=True)



def main(root):
    records=json.loads((root/'patch.json').read_text())
    title=ImageFont.truetype('DejaVuSans-Bold.ttf',24)
    small=ImageFont.truetype('DejaVuSans.ttf',17)
    comparison=Image.new('RGB',(1540,840),'white')
    pen=ImageDraw.Draw(comparison)
    pen.text((20,14),'Van Pelt Library    /    Shared palette UV correction',font=title,fill='#162f49')
    pen.text((20,52),'Left    Original                       Right    Candidate                       Blender FBX readback    /    BaseColor + directional diffuse    /    Body only',font=small,fill='#435c70')
    report={}
    for i,name in enumerate(sorted(records)):
        images,metric=draw_pair(root,'VanPeltLibrary',Path(name).stem,1500,656)
        report[name]=metric
        cy=90+370*i
        pen.text((20,cy),f"LOD{i}     •     {records[name]['repaired']:,} point UV triangles repaired     •     Largest sampled RGB difference {metric['max_rgb_delta']}/255",font=small,fill='#162f49')
        for j,view in enumerate(images):
            comparison.paste(view,(20+j*750,cy+27))
        pen.line((770,cy+27,770,cy+354),fill='white',width=2)
    comparison.save(root/'comparison.webp',quality=95,method=6)
    (root/'views.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
