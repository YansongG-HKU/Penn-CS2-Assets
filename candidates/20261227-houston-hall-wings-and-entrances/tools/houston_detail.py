"""Houston Hall. Reattach 102 sets of casements, add the Penn Commons approach
using the documented trial's height change. Model coordinates, metres.
"""
from surface import Asset,flat,normal
from planting import asset,beds,penn
from review import j,save
from anchor_faces import fbx
from stpaul_shell import prism
import numpy as np,sys
from pathlib import Path
from collections import Counter
K=penn[3]
def ramp():
    # north face +Y=11. Sweep a single 4.87m sloping run with level landings.
    return prism([(11.14,-.016),(19.34,-.016),(19.34,.004),(18.89,.004),(14.02,.36),(11.14,.36)],0,-2.53,2.53)
def eq(a,b):return abs(a-b)<.000045
def reset(root,out,l):
    a=asset(root,K,l)
    w=Asset(root/'staged',root/'cache',K,a.base,l,'_Win')
    t=a.tri.copy();W=w.tri.copy();G=a.groups;count=Counter();extra=[];maps=[]
    # Match measured frame and window centres in the FBX before touching any coordinates.
    panels=sorted(i for i,g in G.items() if len(g)==36)
    assert len(panels)==len(w.groups)==102
    def mid(p):return (p.min((0,1))+p.max((0,1)))*.5
    def piece(i):return t[G[i]].copy()
    for i,h in zip(panels,[w.groups[j]for j in sorted(w.groups)]):
        p=piece(i);v=W[h].copy();c=mid(v);u=mid(p)
        n=np.rint(normal(v)[0]);ax=abs(n).argmax();s=n[ax]
        assert abs(n[2])<.01 and np.allclose(c+.04*n-[0,0,.06],u,atol=.00004)
        x,y,z=c;bay=abs(y)>15.25 and abs(y)<16.31 and z<9.
        if bay:wall=16.2 if s>0 else 15.2
        elif ax==0:wall=42.
        elif abs(x)<2.:wall=9.5
        elif abs(x)<26.:wall=11. if s>0 else 7.
        else:wall=15. if s>0 else 14.
        push=wall+.06-s*c[ax]
        assert -.10003<push<.00005,(i,c,wall,push)
        if abs(push)>.001:count['recessed']+=1
        W[h]+=push*n
        span=[0,18,24,30,36] if l else [0,18,24,30,36,42,48,54,60]
        for g in span:
            b=i+g;P=piece(b)+push*n
            if g==0:
                r=P[:,:,ax]*s
                P[:,:,ax][eq(r,r.min())]=s*(wall-.004)
                count['casements']+=1
            if not l and g in (24,42,48):
                # Keep glazing clear behind the front intersections of the grille.
                if g==24:P+=.004*n
                else:
                    r=P[:,:,ax]*s
                    P[:,:,ax][eq(r,r.min())]+=.003*s
            t[G[b]]=P
    # Join the low plinth to the central block and recess overlapping rear faces.
    for i,end in [(0,25.753),(12,25.963)]:
        p=piece(i);p[:,:,0]=np.sign(p[:,:,0])*end
        p[:,:,2][eq(p[:,:,2],p[:,:,2].max())]+=.004
        t[G[i]]=p
    door=2133 if l else 3153
    cornice=2157 if l else 3213
    for i in [door,cornice]:
        p=piece(i);p[:,:,1][eq(p[:,:,1],-9.62)]=-9.493
        p[:,:,2][eq(p[:,:,2],1.1)]=.90
        t[G[i]]=p
    # Use both parts of the existing panelled wooden door in the north opening.
    # Rotate it, including the jambs and stonework. No reflected normals.
    for i in [door,cornice]+([] if l else list(range(3159,3190,6))):
        p=piece(i)*[-1.,-1.,1.]
        p[:,:,1]+=1.73;p[:,:,2]-=.54
        if i in [door,cornice]:p[:,:,1][eq(p[:,:,1],11.223)]=10.993
        extra.append(p);maps.append(a.q[G[i]])
    P=ramp();extra.append(P)
    tread=4563 if l else 6873
    maps.append(a.q[G[tread]][(normal(P)@normal(piece(tread)).T).argmax(1)])
    for i in range(1,5):
        g=G[tread+i*6]
        p=t[g].copy();p[:,:,2][eq(p[:,:,2],0.)]=.18*i-.013;t[g]=p
    for _,v,x,y in beds(a):
        p=piece(v);p[:,:,2][eq(p[:,:,2],0.)]=.042;t[G[v]]=p
    # Drop the four projecting bay bodies onto the existing low foundation.
    for i,g in G.items():
        if len(g)!=12:continue
        p=t[g];c=mid(p)
        if eq(abs(c[0]),34.) and eq(c[2],5.3) and eq(np.ptp(p[:,:,0]),7.2):
            p[:,:,2][eq(p[:,:,2],.8)]=0.
            t[g]=p;count['bays']+=1
    assert count['bays']==4 and count['casements']==102,count
    mask=(abs(t-a.tri).max((1,2))>1.e-7)
    p=np.concatenate(extra)
    u=np.r_[t[mask],p];q=np.r_[a.q[mask],np.concatenate(maps)]
    assert abs(normal(t[mask])-normal(a.tri[mask])).max()<2.e-4
    m=a.write(out/'edits',np.flatnonzero(mask),u,q,np.r_[a.n[mask],flat(p)],eps=1e-7)
    v=w.write(out/'edits',np.arange(len(W)),W,w.q,w.n)
    print(l,count,m['after'],flush=True)
    return dict(body=m,windows=v,adjustments=dict(count))
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3])
    save(out/'houston.json',[reset(root,out,l)for l in [0,1]])
