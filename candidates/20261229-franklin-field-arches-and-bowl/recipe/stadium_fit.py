"""Survey the same pier stations in both directions, without conflating a translucent chart with a solid surface."""
from stadium_posts import *
from layer_sweep import sweep,texture_a
from palette import sample
from PIL import Image
def opaque(m,alpha,p,d,maxd,side=True):
    d=np.broadcast_to(d,p.shape)
    s=np.full(len(p),np.inf);idx=np.full(len(p),-1,dtype=int)
    i=np.arange(len(p));offset=np.zeros(len(p))
    for _ in range(9):
        if not len(i):break
        f,h,b=m.cast(p[i]+d[i]*offset[i,None],d[i])
        dist=offset[i]+h
        live=(f>=0)&(dist<maxd)
        ids=i[live]
        if not len(ids):break
        j=f[live]
        ok=np.ones(len(j),bool) if not side else (m.n[j]*d[ids]).sum(1)<-1.e-5
        if alpha is not None:
            uv=m.sample(j,b[live])
            ok&=sample(alpha[:,:,None],uv,'Normal')[:,0]>127.5
        s[ids[ok]]=dist[live][ok];idx[ids[ok]]=j[ok]
        offset[ids[~ok]]=dist[live][~ok]+.000024
        i=ids[~ok]
    return idx,s
def plan(d):
    t=readmesh(d,K,0).tri[:1536].reshape(128,12,3,3)
    x=t[:,0,:,:2]
    c=(x[:,0]+x[:,2])*.5;u=x[:,1]-x[:,0];n=(x[:,2]-x[:,1])/.70
    assert abs((u*n).sum(1)).max()<.00004
    n/=np.linalg.norm(n,axis=1)[:,None]
    return c,u,n
def tests(d,l,scale=1):
    m=readmesh(d,K,l);tex=texture_a(d,K,l)
    if scale>1:tex=np.rint(np.array(tex,dtype='f8').reshape(len(tex)//scale,scale,len(tex)//scale,scale).mean((1,3))).astype('u1')
    c,u,n=plan(d)
    result=[]
    for what,x,s,q in [('piers',c,u,n),('gaps',(c[1:]+c[:-1])*.5,u[:-1],n[:-1])]:
        row={}
        for direction in [-1,1,0]:
            if direction:
                U,H=np.meshgrid(np.linspace(-.33,.33,7),np.linspace(25.21,26.03,7))
                start=x+q*(direction*1.54)
                points=start[:,None]+s[:,None]*U.reshape(1,-1,1)
                p=np.c_[points.reshape(-1,2),np.tile(H.ravel(),len(x))]
                v=np.repeat(np.c_[-q*direction,np.zeros(len(q))],U.size,axis=0)
                f,dist=opaque(m,tex,p,v,3.08)
            else:
                U,V=np.meshgrid(np.linspace(-.35,.35,7),np.linspace(-.20,.20,7))
                pts=x[:,None]+s[:,None]*U.reshape(1,-1,1)+q[:,None]*V.reshape(1,-1,1)
                p=np.c_[pts.reshape(-1,2),np.full(U.size*len(x),27.)]
                f,dist=opaque(m,tex,p,[0.,0.,-1.],1.)
            ok=(f>=0).reshape(len(x),-1);mid=ok[:,ok.shape[1]//2]
            row[str(direction)]=dict(N=len(x),centres=int(mid.sum()),miss_id=np.where(~mid)[0].tolist()if what=='piers'else np.where(mid)[0].tolist(),
                hits=int(ok.sum()),samples=int(ok.size),arc=int(ok[42:86].sum()))
        result.append(row)
    return dict(piers=result[0],gaps=result[1])
def report(d):
    for l,scale in [(2,1),(2,2),(2,4)]:
        r=tests(d,l,scale)
        print(d,l,scale,[(k,[[v['centres'],v['hits'],v['arc']] for v in t.values()])for k,t in r.items()],flush=True)
        if scale==1:print([x['miss_id'][:12] for v in r.values()for x in v.values()])
if __name__=='__main__':
    for d in sys.argv[1:]:report(P(d))
