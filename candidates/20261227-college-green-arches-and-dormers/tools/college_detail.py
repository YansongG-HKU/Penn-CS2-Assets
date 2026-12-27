"""College Hall. Correct crossed arch mitres and coincident sash faces.
The entrance interpolation remains a reference-guided option on the original
11 by 7 lot. All units metres relative to the existing site slab.
"""
from planting import asset,penn
from surface import Asset,normal,flat
from stpaul_shell import box,prism
from support_scan import tags
from review import save,j
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np,sys
K=penn[2]
def close(x,y):return abs(x-y)<.00006
def bounds(p):
    lo=p.min((0,1));hi=p.max((0,1))
    return lo,hi,(lo+hi)*.5,hi-lo
def steps(far=False):
    L=3.06;y=-21.35;a=-26.75
    r=[(a,-.009),(-19.61,-.009),(-19.61,L),(y,L)]
    if far:
        r+=[(a,.085)]
    else:
        for i in range(18,0,-1):
            r.append((a+.30*(i-1),i*.17))
            if i!=1:r.append((a+.30*(i-1),(i-1)*.17))
    return prism(r,0,-2.8,2.8)
def details(l):
    rec=defaultdict(list)
    rec['stone'].append(steps())
    # Tapered sides. The lower parts terminate within the site slab.
    for s in (-1,1):
        x=2.955*s
        rec['stone'].append(prism([(-26.82,-.003),(-19.633,-.003),(-19.633,3.36),
                    (-21.462,3.36),(-26.82,.368)],0,x-.163,x+.163))
        x=1.825*s
        rec['stone']+=[box(x-.410,x+.410,-20.58,-19.69,3.047,3.44),
             box(x-.398,x+.398,-20.566,-19.68,5.894,6.12)]
        for i in [-1,1]:
            t=np.arange(12 if l else 20)*2*np.pi/(12 if l else 20)
            for r,z,Z in [(.149,3.49,5.849),(.171,3.429,3.523),(.179,5.821,5.912)]:
                rec['stone'].append(prism(np.c_[x+.187*i+r*np.cos(t),-20.332+r*np.sin(t)],2,z,Z))
    # Separate middle bead and two leaves in each tier
    rec['wood'].append(box(-.035,.035,-19.793,-19.69,3.056,6.025))
    return {k:np.concatenate(v) for k,v in rec.items()}
def front(p):
    x=bounds(p)[2][0];s=np.sign(x);u=abs(x)
    if u>6.5:p[:,:,0]+=.745*s
    elif u>5.:
        assert close(u,5.4)
        p[:,:,0]=(p[:,:,0]-s*5.4)*.67+s*5.765
    elif u>2.9:p[:,:,0]-=.05*s
    else:
        assert close(x,0.)
        p[:,:,2]+=1.16;p[:,:,0]*=1.436
    return p
def inside(u):
    x,y,z=u;X=abs(x)
    if abs(X-25.5)<.43 and -9.<y<9.:return 'buried'
    if abs(X-10.)<.43:
        if -6.<y<7.:return 'buried'
        if -10.6<y<-7.5:return 'corner'
        if -15.5<y<-12.5:return 'adjacent'
    return ''
def model(root,out,l):
    a=asset(root,K,l);G=a.groups
    w=Asset(root/'staged',root/'cache',K,j(root/'index.json')[K]['base'],l,'_Win')
    t=a.tri.copy();q=a.q.copy();N=a.n.copy();T=w.tri.copy()
    cut=np.zeros(len(t),bool)
    extra=[];maps=[];info=Counter()
    def copy(part,donor):
        h=G[donor]
        orders=h[(normal(part)@normal(a.tri[h]).T).argmax(1)]
        extra.append(part);maps.append(a.q[orders])
    first,door,lint,arch,stop,low=[(11016,13692,13752,13782,14024,47597),(454,2830,2854,2884,3120,32673)][l]
    # Find the seat direction from the existing glazing normals, including
    # recessed west and east faces. All the sash members are orthogonal.
    wc=[];wn=[];discard=np.zeros(len(T),bool)
    for i,h in sorted(w.groups.items()):
        wc.append(bounds(T[h])[2]);wn.append(normal(T[h])[0])
        if i<19:T[h]=front(T[h])
        if 303<=i<316:T[h,:,1]+=np.sign(wc[-1][1])*.351
        if i==316:T[h,:,1]-=.108
        where=inside(wc[-1]) if abs(wn[-1][0])>.99 else ''
        if where=='buried':discard[h]=True;info['internal_windows']+=1
        if where=='corner':T[h,:,1]-=2.27;info['corner_windows']+=1
    wc,wn=np.array(wc),np.array(wn)
    assert len(wc)==317
    floating=set()
    if not l:
        c=tags(a.tri,[.001])[0]
        floating=set(c)-set(c[a.tri[:,:,2].min(1)<.01])
    for i,g in sorted(G.items()):
        p=t[g];lo,hi,d,ext=bounds(p);x,y,z=lo;X,Y,Z=hi
        where=inside(d) if i>=first and X-x<.48 and z>.85 and Z<=21.06 else ''
        if where in ('buried','corner'):
            cut[g]=True;info[where]+=len(g);continue
        if not l and len(g)==12 and np.all(close(ext,.14)) and abs(d[0])<2.19 and close(d[1],-19.836):
            # Nine studs originally intersected the front of the main
            # gable. They lie wholly inside it after the roof realignment.
            assert c[i] not in floating and z>21.8 and Z<22.1
            info['internal_dentils']+=1
            cut[g]=True;continue
        if not l and c[i] in floating:
            assert len(g)==12 and np.all(close(ext,.14))
            p[:,:,2][close(p[:,:,2],z)]-=.024
            info['dentils']+=1
        if lint<=i<arch or i in [low,low+6]:
            cut[g]=True;continue
        if len(g)==12 and (close(Z,.06) or close(Z,.08)) and ext[0]*ext[1]>4:
            if close(Z,.08):p[:,:,2][close(p[:,:,2],0)]=.042
            if y<-26:
                cut[g]=True
                for s in [-1,1]:
                    t0=p.copy();t0[:,:,0][t0[:,:,0]*s<0]=s*(3.42 if Z<.07 else 3.72)
                    extra.append(t0);maps.append(a.q[g])
                continue
        if door<=i<lint:
            zz=p[:,:,2]
            zz[:]=np.interp(zz,[.9,4.7,5.4],[3.053,6.013,6.192])
            if i==door:
                p[:,:,1][close(p[:,:,1],-19.64)]=-19.489
                p[:,:,1][close(p[:,:,1],-19.94)]=-20.181
            t[g]=p;continue
        # Every 2-piece arch has four end caps. Join the exposed peak at a
        # common mitre and omit only the opposed end faces, leaving the feet.
        if len(g) in (184,224,144) and min(ext[:2])<.221:
            a0=int(np.argmax(ext[:2]));u=p[:,:,a0];h=p[:,:,2]
            outer=max(min(ext[:2]),0)>.15
            band=.160 if outer else .045
            mask=close(abs(u-d[a0]),band)&close(h,Z-(0 if outer else .077942))
            assert mask.any(),(i,Z,d,a0)
            u[mask]=d[a0];h[mask]=Z+(.048 if outer else -.102)
            caps=close(u,d[a0]).all(1)&(h>Z-.31).all(1)
            assert caps.sum()==4,(i,caps.sum())
            cut[g[caps]]=True
            info['mitres']+=1
        # Lift the rails slightly clear of their stiles and their glazing
        # bead. Both sides of each bar move together.
        if i>=first and len(g) in (8,10,12):
            rail=close(ext[2],.07) or close(ext[2],.08)
            post=ext[2]>1 and max(ext[:2])<.101 and min(ext[:2])>.059
            if (rail and min(ext[:2])<.101 and max(ext[:2])>1.) or post:
                axis=(np.argmin(ext[:2]) if rail or (close(ext[0]+ext[1],.17) or close(ext[0]+ext[1],.13)) else np.argmax(ext[:2]))
                j0=np.argmin(np.linalg.norm(wc-d,axis=1)+1000*(abs(wn[:,axis])<.99))
                n=wn[j0]
                if abs((wc[j0]-d)@n)<.12 and abs(n[2])<.01:
                    p+=n*(.004 if rail else .008 if max(ext[:2])>.085 else -.003)
                    info['bars']+=1
        # Stagger the two narrow links where their stone belts overlap
        # those on the broad wings. End the four adjacent lintels below
        # the plinth cap instead of co-planar against its exposed corner.
        if close(abs(d[0]),17.75) and (close(ext[0],15.58) or close(ext[0],15.54)):
            p[:,:,2][close(p[:,:,2],Z)]+=.004
            if z>5.:p[:,:,2][close(p[:,:,2],z)]-=.003
        if close(Z,4.20) and close(z,3.75) and close(abs(d[0]),10.24) and close(ext[1],1.94):
            p[:,:,2][close(p[:,:,2],Z)]-=.004
        if first<=i<stop:
            p=front(p)
            if i==arch:p[:,:,1][close(p[:,:,1],-19.72)]=-20.541
            if i==arch+224:p[:,:,1][close(p[:,:,1],-19.86)]=-20.590
        if low+12<=i<low+2703:
            assert z>=21.76
            # Recover the sill in front of the roof pitch. The rear
            # intersection of the dormer with the roof stays in place.
            s=np.sign(d[1]);move=s*p[:,:,1]>max(s*y,s*Y)-.68
            p[:,:,1][move]+=s*.351
            if close(ext[0],2.4):info['dormer']+=1
        if i>=low+2871 and abs(d[0])<.01 and y<-19.78:
            p[:,:,1][p[:,:,1]<-19.58]-=.108
        if where=='adjacent':
            other=p.copy();other[:,:,1]+=2.73
            extra.append(other[~cut[g]]);maps.append(a.q[g[~cut[g]]])
            info['replacement']+=len(other[~cut[g]])
        t[g]=p
    assert info['internal_windows']==56 and info['corner_windows']==8
    assert info['dormer']==13
    assert info['internal_dentils']==(0 if l else 9)
    assert info['dentils']==(0 if l else 459)
    assert info['mitres']==270
    for kind,p in details(l).items():copy(p,door if kind=='wood' else lint)
    update=(abs(t-a.tri).max((1,2))>1.e-7)&~cut
    turn=(abs(normal(t)-normal(a.tri)).max(1)>2.e-5)&update
    N[turn]=flat(t[turn])
    P=np.concatenate(extra)
    result=a.write(out/'edits',np.flatnonzero(cut|update),np.r_[t[update],P],np.r_[q[update],np.concatenate(maps)],np.r_[N[update],flat(P)],eps=.0000001)
    rule=w.write(out/'edits',np.arange(len(T)),T[~discard],w.q[~discard],w.n[~discard])
    print(l,result['after'],info,flush=True)
    return dict(body=result,windows=rule,parts=dict(info))
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3])
    save(out/'college.json',[model(root,out,l)for l in (0,1)])
