"""Integrated LOD2 top cover including texture filtering, compared with the near dimensions."""
from stadium_fit import *
def coverage(d,step=.02):
    m=readmesh(d,K,2);tex=texture_a(d,K,2)
    c,u,n=plan(d)
    out=[]
    W=round(3.0/step);H=round(2.0/step)
    X,Y=np.meshgrid(-1.5+(np.arange(W)+.5)*3./W,-1.+(np.arange(H)+.5)*2./H)
    ins=(abs(X)<.5)&(abs(Y)<.35)
    roi=np.arange(42,86)
    p=c[roi,None]+X.reshape(1,-1,1)*u[roi,None]+Y.reshape(1,-1,1)*n[roi,None]
    q=np.c_[p.reshape(-1,2),np.full(len(roi)*X.size,27.)]
    f,h,b=m.cast(q,np.broadcast_to([0.,0.,-1.],q.shape))
    live=(h<1.)&(f>=0)
    coord=m.sample(f[live],b[live])
    for s in (1,2,4,8):
        sub=np.rint(tex.reshape(1024//s,s,1024//s,s).mean((1,3)))
        hit=np.zeros_like(live)
        hit[live]=sample(sub[:,:,None],coord,'Normal')[:,0]>127.5
        ok=hit.reshape(len(roi),H,W)
        cover=np.mean(ok,axis=(1,2))*6.
        overlap=np.sum(ok&ins)/np.sum(ok|ins)
        out.append(dict(reduction=s,survey=[44,H,W],area_m2=round(float(cover.sum()),5),plan_iou=round(float(overlap),6),
            m2_per_pier_range=np.round([cover.min(),cover.max()],5).tolist()))
    return out
if __name__=='__main__':
 for d in sys.argv[1:]:print(d,coverage(P(d)),flush=True)
