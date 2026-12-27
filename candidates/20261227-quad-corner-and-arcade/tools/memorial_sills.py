"""Maintain the Memorial Tower through path while retaining physical window returns.
The six crenel bands and archivolt have fully covered contact faces. Replace
those faces with eight independently masked exterior charts tied to eaves.
"""
from memorial_shell import *
from collections import defaultdict

def shell(root):
    original=design()
    _,w=fbx(root,K,0,'_Win')
    # Include each sash only on its own setback. Nothing spans the passage.
    sets=defaultdict(list)
    for g in groups(w).values():
        p=w.tri[g]
        l=p.min((0,1));h=p.max((0,1))
        y=round(float(l[1]),3)
        side=int(np.sign(l[0]+h[0])) if abs(y+10.818)>.0001 else 0
        sets[y,side].append((l,h))
    assert sorted(map(len,sets.values()))==[1,1,2,6,6,12,12,12]
    for i in range(3):
        for j in (0,1):
            key='row'+str(i)+str(j)
            t=original[key];cut=normal(t)[:,2]<-.99999
            assert cut.sum()==2
            support=original['cap'+str(i)]
            assert np.max(abs(t[cut,:,2]-support[:,:,2].max()))<1.e-6
            assert np.all(t[cut,:,:2]>=support[:,:,:2].min((0,1))-1e-6)
            assert np.all(t[cut,:,:2]<=support[:,:,:2].max((0,1))+1e-6)
            original[key]=t[~cut]
    t=original['lintel'];idx=normal(t)[:,1]>.99999
    assert idx.sum()==2 and np.max(abs(t[idx,:,1]+10.80))<.00001
    assert t[idx,:,2].min()>survey()[:,1].max()
    # The rear of this projection is in contact with the uncut spandrel.
    original['lintel']=t[~idx]
    for i,((y,s),panes)in enumerate(sorted(sets.items())):
        left,_,base=np.min(panes,(0,1)).round(4)
        right,_,top=np.max(panes,(0,1)).round(4)
        L=left-.18;R=right+.18;B=base-.185;H=top+.202
        if y==-9.618:H=26.
        elif y==-10.818:H=30.
        elif y==10.618:
            H=14.3
            if s<0:R=min(R,-2.108)
            elif s>0:L=max(L,2.108)
        else:
            assert y==10.385;B=14.42
        D=y+np.sign(y)*.046
        q=np.array([[L,D,B],[R,D,B],[R,D,H],[L,D,H]])
        if y>0:q=q[::-1]
        v=panel(q)
        assert np.all(normal(v)[:,1]*y>9.)
        original['sash'+str(i)]=v
    return original
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3]);record(root,K,out,shell(root))
