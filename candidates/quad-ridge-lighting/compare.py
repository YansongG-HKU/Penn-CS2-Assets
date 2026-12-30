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
    png = next(d.glob('*_LOD2_BaseColor.png')) if key == family else next(d.glob('*?x?_BaseColor.png'))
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
    title = ImageFont.truetype('DejaVuSans-Bold.ttf',24)
    text = ImageFont.truetype('DejaVuSans.ttf',16)
    def sheet(name,items,cols,w,h,label):
        rows = (len(items)+cols-1)//cols
        image=Image.new('RGB',(cols*(2*w+20)+20,rows*(h+42)+98),'white')
        pen=ImageDraw.Draw(image)
        pen.text((20,12),label,font=title,fill='#162f49')
        pen.text((20,49),'Before (left)    /    After (right)      •      Blender FBX readback    /    BaseColor + directional diffuse    /    Body only',font=text,fill='#435c70')
        results={}
        for i,(family,key) in enumerate(items):
            cx,cy=20+(i%cols)*(2*w+20),80+(i//cols)*(h+42)
            views,results[key]=draw_pair(root,family,key,w*2,h*2)
            caption=family[4:] if key==family else family[4:]+('    LOD1' if key.endswith('LOD1') else '    LOD0')
            pen.text((cx,cy),caption,font=text,fill='#162f49')
            for j,view in enumerate(views):
                image.paste(view,(cx+j*w,cy+24))
            pen.line((cx+w,cy+24,cx+w,cy+24+h),fill='white',width=2)
        image.save(root/(name+'.webp'),quality=94,method=6)
        return results
    far=[(family,family) for family in records]
    near=[(family,Path(k).stem) for family,d in records.items() for k in d['palette']]
    results=sheet('lighting',far,3,248,174,'Penn Quad    /    LOD2 lighting on roofs and walls')
    results.update(sheet('palette',near,1,532,320,'Ashhurst and Baird    /    Palette UV conservation'))
    (root/'views.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
