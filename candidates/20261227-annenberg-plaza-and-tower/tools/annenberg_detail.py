"""Annenberg Center, existing 10x9 interpretation. Use the original façade axes.
No reprojection of the separate 2022 surveyed roof cores onto this footprint.
"""
from planting import asset,beds,penn
from surface import Asset,normal,flat
from stpaul_shell import box,prism
from review import save,j
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np,sys
K=penn[1]
def u16(root,k,l,tag):
    return Asset(root/'staged',root/'cache',k,j(root/'index.json')[k]['base'],l,tag)
def close(x,y):return abs(x-y)<.00004
def entry(l):
    # Five existing 2m bays. Bar widths cover the measured gaps in the
    # source panes. The 3 glass layers retain their different subdivisions.
    rec=defaultdict(list)
    def c(label,*v):
        rec[label].append(box(*v))
    y=-12.12
    for x in [-3.,-1.,1.,3.]:
        c('frame',x-.224,x+.224,y-.089,y+.08,.799,7.32)
    for x in [-4.,-2.,0.,2.,4.]:
        c('frame',x-.049,x+.049,y-.077,y+.069,.808,2.732)
        for z,Z in ([(2.660,2.701),(3.599,3.641),(4.529,4.571),(5.459,5.501),(6.379,6.421)] if l==0 else
                    [(2.660,2.701),(4.529,4.571)] if l==1 else [(2.660,2.701)]):
            c('frame',x-.785,x+.785,y-.061,y+.061,z,Z)
    c('frame',-4.89,4.89,y-.065,y+.099,.792,.820)
    c('frame',-4.91,4.91,y-.084,y+.098,7.279,7.425)
    for x,X in [(-4.912,-4.774),(4.774,4.912)]:
        c('jamb',x,X,y-.09,-10.636,.785,7.317)
    c('soffit',-4.9,4.9,y+.065,-10.61,7.287,7.40)
    # Local threshold 0.80 and four inherited heights. Extend the top landing
    # to the left to meet the documented side approach. Lengths are estimates.
    c('seat',-4.90,4.90,y,-7.40,-.005,.80)
    for i in range(4):
        c('tread',-4.90+.003*i,4.9-.003*i,-15.+i*.64,y,.2*i-.006,.2*(i+1))
    # Additional flanking run is limited to the existing clear court;
    # keep off the west wing, align landing and top stair.
    rec['ramp'].append(prism([(-25.6,-.012),(-12.12,-.012),(-12.12,.80),(-13.40,.80),
                              (-24.6,.006),(-25.6,.006)],0,-7.24,-4.891))
    return {k:np.concatenate(v)for k,v in rec.items()}
def model(root,out,l):
    a=asset(root,K,l);w=u16(root,K,l,'_Win');G=a.groups
    t=a.tri.copy();q=a.q.copy();N=a.n.copy();T=w.tri.copy()
    cut=np.zeros(len(t),bool);discard=np.zeros(len(T),bool)
    extra=[];maps=[];info=Counter()
    def copy(part,donor):
        h=G[donor]
        orders=h[(normal(part)@normal(a.tri[h]).T).argmax(1)]
        extra.append(part);maps.append(q[orders])
    def omit(i):cut[G[i]]=True
    index,walk,glass,stair,back=[(566,14016,28113,28245,28305),(330,8892,17866,17998,18058)][l]
    for i in G:
        if 104<=i<index-12 or i>=glass:omit(i)
    # Remove the bottom of the tower (inside the site slab) and the five
    # front panels which intersected the top treads. The former lobby floor
    # is replaced by a platform with the same height and straight front.
    h=G[72]
    p=t[h]
    f=(p[:,:,2].max(1)<.801)&(p[:,:,1].max(1)<-7.399)
    cut[h[f|(p[:,:,2].max(1)<.001)]]=True
    # Replace the long unsplit edge opposite the cut of the angled wall.
    # Use its interpolated UV, and exactly the position of the cut junction.
    P=a.tri[h]
    i,=h[(P[:,0,0]>9.9)&(P[:,0,2]<.01)&(P[:,2,1]<-13.4)&(P[:,2,2]>27.)]
    b=a.tri[80,1]
    assert close(b[0],4.9) and 14.22<b[2]<14.23
    f=b[2]/28.
    assert np.linalg.norm(b-((1.-f)*a.tri[i,0]+f*a.tri[i,2]))<.00003
    cut[i]=True;idx=[[0,1,3],[3,1,2]]
    extra.append(np.vstack([a.tri[i],b])[idx])
    maps.append(np.vstack([a.q[i],(1-f)*a.q[i,0]+f*a.q[i,2]])[idx])
    for tag,r in entry(l).items():copy(r,glass if tag in ('frame','jamb','soffit')else stair)
    for u,v,_,__ in beds(a):
        p=t[G[v]].copy();p[:,:,2][close(p[:,:,2],0.)]=.042;t[G[v]]=p
    # Keep material and chart identity on dry casements. Drop false backing
    # cards and four units entirely inside the two 14m wings.
    frames=sorted(i for i,h in G.items()if index<=i<walk and len(h) in (26,36))
    panes=sorted(w.groups)
    assert len(frames)==len(panes)==204
    keys=sorted(i for i in G if index<=i<walk)
    for ix,(i,j) in enumerate(zip(frames,panes)):
        h=w.groups[j];W=T[h];n=normal(W)[0]
        n=np.r_[n[:2]/np.linalg.norm(n[:2]),0.]
        tang=np.array([-n[1],n[0],0.])
        P=t[G[i]]
        ids=[x for x in keys if i<=x<(frames[ix+1] if ix+1<len(frames) else walk)]
        assert len(ids) in ([5] if l else [8,9]),(i,ids)
        if ix in (10,11,25,26):
            assert np.min(abs(W[:,:,0]))>9.93 and W[:,:,2].max()<12. and abs(W[:,:,1]).max()<4
            discard[h]=True
            for x in ids:omit(x)
            info['fully_internal']+=1;continue
        W0=float(np.mean(W@n))
        assert abs((P@n).min()-W0+.03)<.00006,(i,n,W0)
        if ix<30:
            wall=11.50*np.cos(np.pi/6.)-2.*n[1]
            shift=0.
        else:
            wall=(38. if abs(n[0])>.99 else 30. if n[1]<0. else 28.)
            shift=wall+.06-W0
            assert abs(shift+.10)<.00006,(i,n,shift)
        T[h]+=n*shift
        for rank,x in enumerate(ids):
            g=G[x];p=t[g]+shift*n
            if rank==0:
                r=p@n;p[close(r,r.min())]+=n*(wall-.003-r.min())
                info['frames']+=1
            elif rank==len(ids)-1 and ix<30:
                # Several keystones were displaced and rotated to the next
                # tower face. Use an intact key in the same vertical file.
                donor=frames[(ix//5)*5+3]+(36 if l else 60)
                assert len(g)==len(G[donor])==12
                ref=a.tri[G[donor]].copy();Z=p[:,:,2].min();ref[:,:,2]+=Z-ref[:,:,2].min()
                if ix in (15,20):
                    mid=.5*((W@tang).max()+(W@tang).min())
                    ref+=tang*(mid-np.mean(ref@tang))
                if abs(ref-p).max()>.0001:info['keys']+=1
                p=ref;q[g]=a.q[G[donor]]
                N[g]=a.n[G[donor]]
            elif not l:
                if rank==2:p+=n*.004
                if rank in (5,6) and rank<len(ids)-2:
                    r=p@n;p[close(r,r.min())]+=.003*n
            t[g]=p
    update=((abs(t-a.tri).max((1,2))>1.e-7)|(abs(q-a.q).max((1,2))>1.e-10))&~cut
    turn=(abs(normal(t)-normal(a.tri)).max(1)>2.e-5)&update
    N[turn]=flat(t[turn])
    P=np.concatenate(extra)
    result=a.write(out/'edits',np.flatnonzero(cut|update),np.r_[t[update],P],np.r_[q[update],np.concatenate(maps)],np.r_[N[update],flat(P)],eps=.0000001)
    rule=w.write(out/'edits',np.arange(len(T)),T[~discard],w.q[~discard],w.n[~discard])
    print(l,result['after'],info,flush=True)
    return dict(body=result,windows=rule,parts=dict(info))
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3])
    save(out/'annenberg.json',[model(root,out,l)for l in (0,1)])
