from penn_detail import *
from memorial_shell import K,survey
from masked_lod import group,visible
from palette import sample
from PIL import Image
def arch(root,l):
    f,m=fbx(root,K,l)
    _,w=fbx(root,K,l,'_Win')
    span=survey()[::-1]
    # Fresh probes of the published dimensions. The 20261123 record does not store probe coordinates.
    x=np.linspace(-2.046,2.046,79)
    hi=np.interp(x,span[:,0],span[:,1])
    z=.09+np.linspace(0.,1.,26)[:,None]*(hi-.155)
    xyz=np.stack([np.broadcast_to(x,z.shape),z*0,z],axis=-1)
    bad=0;win=0;case=[]
    for d in (-1.,1.):
        start=xyz+np.array([0.,-11.85*d,0.])
        idx,r,_=shoot(m,start,[0.,d,0.])
        good=(idx<0)|(r>23.7)
        bad+=int((~good).sum())
        if not good.all():
            errors=start.reshape(-1,3)[~good]+np.array([0.,d,0.])*r[~good,None]
            case+=errors[:3].round(6).tolist()
        idx,r,_=shoot(w,start,[0.,d,0.])
        win+=int(((idx>=0)&(r<=23.7)).sum())
    def along(xx,yy,height,u):
        x,y=np.meshgrid(xx,yy);_,r,_=shoot(m,np.stack([x,y,x*0+height],-1),[0.,0.,u])
        return height+r.reshape(x.shape)*u
    floor=along(np.linspace(-1.96,1.96,6),np.linspace(-10.64,10.475,9),1.,-1)
    x=[-2.04,-1.6,-.72,0,.72,1.6,2.04]
    vault=along(x,np.linspace(-10.71,10.49,8),1.,1)
    target=np.interp(x,span[:,0],span[:,1])
    side=[]
    yy,zz=np.meshgrid(np.linspace(-10.69,10.555,41),np.linspace(.221,3.065,19))
    for d in (-1.,1.):
        _,r,_=shoot(m,np.stack([yy*0,yy,zz],axis=-1),[d,0.,0.])
        side.extend(r)
    def rng(a):return np.round([np.min(a),np.max(a)],7).tolist()
    return dict(passages=4108,body_block=bad,window_block=win,cases=case,floor_samples=int(floor.size),floor_z_m=rng(floor),vault_samples=int(vault.size),
                vault_m=rng(vault[:,3]),vault_max_error_m=round(float(np.max(abs(vault-target))),7),width_samples=len(side),half_width_m=rng(side))
def top(root,l):
    f,m=fbx(root,K,l)
    heights=[]
    for x,y in [(-7.2,-4.6),(0,-5.2),(7.2,-4.6),(-8.,5.3),(8.,5.3),(-5.,9.1),(5.,9.1)]:
        i,d,_=shoot(m,[[x,y,46.]],(0.,0.,-1.))
        heights.append(round(float(46.-d[0]),5)if i[0]>=0 else None)
    x=np.linspace(-10.568,10.568,578)
    p=np.column_stack([x,np.full_like(x,5.30),np.full_like(x,43.)])
    r=43.-shoot(m,p,[0.,0.,-1.])[1]
    return dict(summits_chimneys_dormers_m=heights,ridge_n=len(x),ridge_m=round(float(np.median(r)),5))
def battlements(root):
    m,tex=group(root,K,2)
    _,mid=fbx(root,K,1)
    def run(x,y,z,axis):
        P=np.column_stack([np.broadcast_to(v,x.shape)for v in [x,y,z]])
        def trace(mesh,tex,limit):
            return visible(mesh,P,np.array(axis),tex)<limit
        a=trace(mid,None,.13)
        b=trace(m,tex,.13)
        def runs(s):return int(s[0])+int(np.sum(s[1:]&~s[:-1]))
        return dict(tested=len(x),solid=int(np.sum(b)),expected=int(np.sum(a)),agree=int((a==b).sum()),
                    runs=[runs(a),runs(b)],positions=x[a!=b][:12].round(4).tolist())
    rows=[]
    for x,y,z,n in [(-7.2,-9.9,26.5,6),(0.,-11.1,30.5,8),(7.2,-9.9,26.5,6)]:
        for front in [y,.4]:
            centers=x+(np.arange(n)-(n-1)/2)*1.2
            gap=(centers[1:]+centers[:-1])*.5
            xx=np.arange(centers[0]-.297,centers[-1]+.292,.035)
            q={}
            for name,v in [('blocks',centers),('gaps',gap),('scan',xx)]:
                q[name]=dict(front=run(v,front-.027,z+.623,[0,1,0]),rear=run(v,front+.327,z+.626,[0,-1,0]),top=run(v,front+.15,z+.83,[0,0,-1]))
            rows.append(q)
    return rows
from bake_far import texels
from chart import area2
def discontinuities(m):
 from components import weld
 u,a=weld(m.p,m.t,1e-4)
 sides={}
 for f,row in enumerate(a):
    for i,j in enumerate(row):
        k=row[(i+1)%3];edge=tuple(sorted([j,k]))
        q=m.uv[f][[i,(i+1)%3]]
        if j>k:q=q[::-1]
        if edge in sides:
            g,b=sides[edge]
            if np.max(abs(b-q))>1.e-5 and np.dot(m.n[f],m.n[g])>.999999:
                yield g,f,u[list(edge)]
        else:sides[edge]=(f,q)

def shell_review(root):
    from memorial_jamb import hidden
    out={}
    for l in range(3):
        _,m=fbx(root,K,l)
        uv={}
        for prec in ('f4','f2'):
            a=abs(area2(m.uv.astype(prec).astype('f8')))
            uv[prec]=dict(min_double_area=float(a.min()),below_2e_minus_9=int((a<2e-9).sum()))
            assert not uv[prec]['below_2e_minus_9']
        out[l]=dict(precision=uv)
        if l<2:
            out[l]['jamb']=hidden(m)
        else:
            breaks=list(discontinuities(m))
            out[l]['seam_edges']=[dict(indices=[int(i),int(j)],endpoints=edge.round(5).tolist())for i,j,edge in breaks]
            assert not any(np.max(edge[:,2])>.00003 for _,_,edge in breaks)
    return out
def main(old,new,out):
    result={}
    for name,R in [('baseline',old),('candidate',new)]:
        a=checks(R,K)
        for l,d in enumerate(a):
            d['portal']=arch(R,l);d['top']=top(R,l)
            print(name,l,d['portal']['body_block'],d['portal']['vault_max_error_m'],d['top'],flush=True)
        result[name]=a
    rows=result['crowns']=battlements(new)
    print([(r['blocks']['top']['solid'],r['gaps']['top']['solid'],[e['runs'] for e in r['scan'].values()])for r in rows],flush=True)
    result['review']=shell_review(new)
    save(out,result)
    for l,a in enumerate(result["candidate"]):
        assert not a['clusters_clear_of_structure']
        assert not a['body_topology']['wrong_pair'] and not a['overlap']['centers_exposed']
        assert not a['backing']['unbacked_visible'] and not a['backing']['fully_obscured']
        for v in a['win_uv']:assert not(v['small'] or v['intersections'])
        p=a['portal']
        assert not p['body_block'] and not p['window_block'] and p['passages']==4108
        assert np.max(np.abs(p['floor_z_m']))<.00003 and p['vault_max_error_m']<.00003
        assert np.max(abs(np.array(p['half_width_m'])-2.1))<.00003
        assert abs(a['top']['ridge_m']-18.275)<.00003
        if l==2:assert not any(a['body_topology'].values()) and a['tris']==498
    for r in rows:
        for name in ['blocks','gaps']:
            for item in r[name].values():assert item['agree']==item['tested']
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
