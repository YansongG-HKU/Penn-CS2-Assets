"""Compute screen-space residual scale by conservative offsets on both axes."""
from grade_exposure import *
def bands(d,l,N,azimuths,elev,details=True):
    obs,s=rows(d,'Penn/FranklinField',l,N,azimuths,elev)
    a=readmesh(d,'Penn/FranklinField',l)
    geo=[(b.p,b.t)for t in TAGS if (b:=readmesh(d,'Penn/FranklinField',l,t))is not None]
    alpha=texture_a(d,'Penn/FranklinField',l)
    high=obs[obs[:,2]>.001]
    s['above_by_height_m']=Counter(np.round(high[:,2],3).astype(str).tolist()).most_common(20)
    if not details:return s
    bands=Counter();samples=[]
    for x in high:
        az,el=x[7:9]
        ps,step,_=project(geo,az,el,N)
        n=a.n@x[3:6];limit='larger'
        # Original screen origin and pixel indices. Test whether all nine
        # neighbouring samples stay on a back face at this magnification.
        for um in (5,25,50,100,150,200,250,500,1000,2000,5000,10000):
            pts=ps[0].copy();pts[:,:2]=(pts[:,:2]-x[10:12]-.5)*(step*1.e6/um)+1.5
            r,j=cast(pts,a,3,alpha)
            if ((j<0)|(n[j]>=-1.e-5)).any():limit=str(um);break
        bands[limit]+=1
        if len(samples)<6 or limit=='larger':samples.append(dict(local_m=x[:3].round(7).tolist(),az=float(az),el=float(el),offset_um=limit,no_front=bool(x[9])))
    s['edge_zone_per_axis_um']=dict(bands);s['examples']=samples
    return s
if __name__=='__main__':
    d=P(sys.argv[1])
    for N,m,e in [(448,12,(1.,8.,28.,55.,84.)),(634,19,(.35,2.,9.,18.,37.,67.,84.)),(954,27,(.51,1.74,6.78,15.,39.,52.,79.,85.))]:
        k=bands(d,2,N,m,e);print(k['visible'],k['through'],k['above_1mm'],k['through_above_1mm'],k['edge_zone_per_axis_um'],k['above_by_height_m'][:6],k['examples'][:1],flush=True)
