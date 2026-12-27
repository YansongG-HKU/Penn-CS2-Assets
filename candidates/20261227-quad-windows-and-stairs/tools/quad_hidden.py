"""Exterior depth test before and after removal of concealed join faces."""
import numpy as np,sys,re
from pathlib import Path
from anchor_faces import fbx
from review import save,j
from ortho import axes,raster,project
def compare(m1,m2,N):
    src=[(m.p,m.t)for m in (m1,m2)]
    coverage=[];resample=[];total=0;lost=0;gain=0;worst=0.
    for ang in (2.,28.,60.):
        for az in np.arange(12)*30.+7.:
            p,s,o=project(src,az,ang,N)
            a,b=(raster(x,m.t,N,cull=1)[0]for x,m in zip(p,(m1,m2)))
            i=np.isfinite(a);q=np.isfinite(b)
            miss=i&~q
            extra=q&~i
            delta=np.zeros_like(a);delta[i&q]=abs(a[i&q]-b[i&q])
            diff=delta>.0005
            area=float((diff|miss|extra).sum()*s*s)
            if area>.0001:coverage.append([int(az),int(ang),round(area,6),round(float(delta.max()),6)])
            if diff.any():
                y,x=np.where(diff)
                M=axes(az,ang)
                p0=np.c_[o[0]+(x+.5)*s,o[1]+(y+.5)*s,np.full(len(y),100.)]@M.T
                u=np.concatenate([p0+M[:,0]*dx+M[:,1]*dy for dx in (-.001,-.00001,0,.00001,.001)for dy in (-.001,-.00001,0,.00001,.001)])
                r=np.tile(-M[:,2],(len(u),1))
                i0,t0,w=m1.cast(u,r);i1,t1,w=m2.cast(u,r)
                assert (i0>=0).all() and (i1>=0).all()
                resample.append(dict(view=[int(az),int(ang)],pixels=np.c_[x,y].tolist(),samples=len(u),max_delta_m=round(float(abs(t1-t0).max()),8)))
            total+=int(i.sum());lost+=int(miss.sum());gain+=int(extra.sum());worst=max(worst,area)
    return dict(max_area=round(worst,6),lost=lost,gain=gain,occupied=total,ray_test=resample,above_half_mm=coverage)
if __name__=='__main__':
    a,b,out=map(Path,sys.argv[1:4])
    N=int(sys.argv[4])
    for k in j(b/'index.json'):
        d=[compare(fbx(a,k,l)[1],fbx(b,k,l)[1],N)for l in range(2)]
        save(out/(k+'.json'),d)
        print(k,*[v['max_area']for v in d],*[v['lost']for v in d],*[v['gain']for v in d],flush=True)
