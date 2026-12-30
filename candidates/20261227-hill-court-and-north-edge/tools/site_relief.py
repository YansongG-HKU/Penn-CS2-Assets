"""Recover the spacing of Hill's muntins and remove buried duplicate bases.
All motions are in the local frame. Leave independent window and glass layers intact.
"""
from planting import asset,beds,penn
from anchor_faces import fbx,shift
from components import components
from review import j,save
from scipy.spatial import cKDTree
from pathlib import Path
from collections import Counter
import numpy as np,sys
def outlines(f,raw):
    layers=components(raw.p,raw.t)
    c=np.array([raw.tri[g].mean((0,1))for g in layers])
    n=np.array([raw.n[g[0]]for g in layers])
    assert len(c)==270
    return cKDTree(c),c,n
def position(root,k,l):
    f,m=fbx(root,k,l);p=m.p.copy();msg=Counter()
    a=asset(root,k,l)
    inside=set(v for u,v,x,y in beds(a))
    hill=k==penn[0]
    if hill and l==0:
        tree,c,N=outlines(*fbx(root,k,0,'_Win'))
        track=Counter()
    for i,g in sorted(a.groups.items()):
        ids=np.unique(m.t[g]);v=m.p[ids];lo=v.min(0);hi=v.max(0)
        d=hi-lo;mid=(hi+lo)*.5
        if i in inside and lo[2]<.001:
            sel=ids[v[:,2]<.001]
            assert len(sel)==4
            p[sel,2]=.042
            msg['inside_green_bases']+=1
        if hill and len(g)==12:
            if abs(lo[1]+18.43)<.00003 and abs(hi[1]+18.325)<.00003 and abs(hi[2]-3.065)<.00003:
                p[ids[v[:,1]>-18.33],1]-=.003
                msg['jamb_back']+=1
            if l==0 and max(d[:2])<.1 and min(abs(d[2]-np.array([1.6,2.2,2.3])))<.00003:
                dist,jj=tree.query(mid)
                axis=np.rint(N[jj])
                depth=np.sum(axis*(mid-c[jj]));width=min(d[:2])
                assert dist<.51 and abs(width*.5-depth-.01)<.00002
                assert abs(width-.08)<.00002 or abs(width-.06)<.00002
                # Set the centre mullion proud of its horizontal bars by
                # 4 mm. The lighter side bars only need a rear-face relief.
                if width>.07:
                    p[ids]+=.004*axis
                    msg['main_mullions']+=1
                else:
                    rear=(v-mid)@axis<0
                    p[ids[rear]]+=.003*axis
                    msg['side_muntins']+=1
                track[int(jj)]+=1
    if hill:
        assert msg['jamb_back']==3
        if l==0:
            assert msg['main_mullions']==270 and msg['side_muntins']==540
            assert set(track.values())=={3}
    assert msg['inside_green_bases']==len(inside)
    return f,m,p,dict(msg)
def run(root,out,k):
    for l in (0,1):
        f,m,p,msg=position(root,k,l)
        if not np.max(abs(p-m.p))>1.e-7:continue
        report=shift(f,m,out/'edits'/k/f.name,p)
        print(k,l,msg,flush=True)
        save(out/'records'/(k+'-relief-'+str(l)+'.json'),dict(changes=msg,model=report))
if __name__=='__main__':
    for k in sys.argv[3:]or penn[:4]:run(Path(sys.argv[1]),Path(sys.argv[2]),k)
