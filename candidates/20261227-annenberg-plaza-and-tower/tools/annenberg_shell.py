"""Annenberg: keep the original stage dimensions, three roof slabs,
asymmetric glazing recess, canopy, podium, slope and four-tread front."""
from morningside_shell import *
from annenberg_detail import K,entry,asset
from collections import defaultdict
def build(src):
    a=asset(src,K,1)
    parts=defaultdict(list)
    def add(role,i):
        p=a.tri[a.groups[i]]
        if role=='wing':p=p[np.ptp(p[:,:,2],axis=1)>.01]
        if role=='base':p=p[p[:,:,2].max(1)>.01]
        parts[role].append(p)
    add('site',8892)
    for i in (0,24,48):
        if i!=48:add('base',i)
        else:
            # Inset two shoulders of the link below the LOD1 walls, retaining
            # the wider visible projection above the north end of each wing.
            pts=[(-7.85,7.85),(7.85,7.85),(7.85,28.15),(8.15,28.15),(8.15,32.15),
                 (-8.15,32.15),(-8.15,28.15),(-7.85,28.15)]
            parts['base'].append(prism(pts,2,0.,.7,(False,True)))
        add('wing',i+6);add('belt',i+12);add('deck',i+18)
    for i in [88,96]:add('crown',i)
    # Split the same long diagonal as the reference detail. Reopen in raw
    # metres to avoid introducing a T-junction when recomputing float axes.
    h=a.groups[72];p=a.tri[h]
    cut=((p[:,:,2].max(1)<.801)&(p[:,:,1].max(1)<-7.399))|(p[:,:,2].max(1)<.001)|(h==9002)
    parts['tower'].append(p[~cut])
    q=np.vstack([a.tri[9002],a.tri[80,1]])
    parts['tower'].append(q[[[0,1,3],[3,1,2]]])
    for i in (318,324):add('canopy',i)
    for i in (8898,8910):
        add('curb',i)
        g=a.tri[a.groups[i+6]].copy()
        g[:,:,2]=np.maximum(g[:,:,2],.042)
        parts['lawn'].append(g[g[:,:,2].max(1)>.06])
    for role,p in entry(2).items():
        if role=='frame':
            parts[role].append(box(-4.785,4.785,-12.181,-12.059,2.660,2.701))
            for q in p.reshape(-1,12,3,3):
                if abs(q[:,:,2].min()-2.660)<.002:continue
                if np.ptp(q[:,:,2])>1. and q[:,:,2].min()<.81:
                    # Bury both ends in the sill and transom. No plate on hidden ends.
                    q=q[np.ptp(q[:,:,2],axis=1)>.001]
                parts[role].append(q)
            continue
        if role=='tread':
            # Each bottom is in the tread below or in the slab.
            p=p[~((np.ptp(p[:,:,2],axis=1)<.0001)&(p[:,:,2].min(1)%.2>.18))]
            # Against the continuous central landing.
            p=p[np.abs(p[:,:,1]+12.12).max(1)>.00001]
        parts[role].append(p)
    return {k:np.concatenate(v)for k,v in parts.items()}
if __name__=='__main__':
    root,out,src=map(Path,sys.argv[1:4])
    record(root,K,out,build(src))
