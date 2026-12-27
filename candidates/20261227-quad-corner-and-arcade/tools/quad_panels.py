"""Read the Penn Quadrangle modules from the exact staged files in metres.
Bind parts by their measured coordinates, never by a name-only template."""
from pathlib import Path
from surface import Asset,flat,normal,components,topology
from anchor_faces import fbx,shift,j,save,rewrite
from collections import Counter,defaultdict
from guard8 import unsafe
from rays import Mesh
import numpy as np, sys,re
def asset(root,k,l,s=''):
    return Asset(root/'staged',root/'cache',k,j(root/'index.json')[k]['base'],l,s)
def quat(m):
    return {int(i):r for i,r in sorted(m.groups.items())}
def box(t):return np.r_[t.min((0,1)),t.max((0,1))]
def axval(v,coord):
    return v[...,coord%3]
def seats(v):
    out=[]
    for i,g in quat(v).items():
        t=v.tri[g];n=normal(t)
        h=box(t)
        axis=abs(n[0]).argmax()
        assert axis in (0,1) and len(g)==2 and np.all(np.abs(n[:,axis])>.99999),(i,len(g),h)
        sign=np.sign(n[0,axis]);N=np.eye(3)[axis]*sign
        s=1-axis
        assert abs(h[axis]-h[axis+3])<1e-4
        low,high=np.round(h[[2,5]],4)
        x,X=np.round(h[[s,s+3]],4)
        d=round(float(sign*t[:,:,axis].mean()),4)
        out.append(dict(i=i,g=g,ax=axis,s=s,sign=sign,N=N,x=x,X=X,low=low,high=high,d=d))
    return out
def bind(m,v,ws,full=True):
    parts=quat(m)
    keys=np.array(list(parts));counts=np.array([len(r)for r in parts.values()])
    bounds=np.array([box(m.tri[r])for r in parts.values()])
    front=set()
    for w in ws:
        u,a=w['s'],w['ax']
        x,X,z,Z=w['x'],w['X'],w['low'],w['high']
        d=w['d'];sign=w['sign']
        c=(x+X)*.5
        A=bounds[:,[a,a+3]]*sign
        lo=A.min(1);hi=A.max(1)
        mid=bounds[:,[u,3+u]].mean(1)
        selected=(abs(mid-c)<.003)&(abs(hi-d-.11)<.002)&(abs(bounds[:,5]-Z)<.002)&(counts==36)
        if not selected.any():
            w['missing']=True;continue
        tid,=np.flatnonzero(selected)
        assert keys[tid] not in front
        front.add(keys[tid])
        frame=keys[tid]
        # Parse the jamb, sill projection, vertical bars, transom,
        # lintel and keystone with an independent dimensional check.
        base=(lo>d-.09)&(hi<d+.31)&(counts==12)
        bars=base&(abs(bounds[:,2]-z)<.003)&(abs(bounds[:,5]-Z)<.003)&(mid>x+.01)&(mid<X-.01)
        rail=base&(abs(bounds[:,u]-x)<.003)&(abs(bounds[:,3+u]-X)<.003)&(bounds[:,2]>z)&(bounds[:,5]<Z)
        lintel=base&(abs(mid-c)<.003)&(abs(bounds[:,2]-Z)<.003)&(bounds[:,5]<Z+.63)&(bounds[:,u]<x)
        cap=base&(abs(mid-c)<.003)&(abs(bounds[:,2]-(Z+.45))<.003)
        sill=base&(abs(mid-c)<.003)&(abs(bounds[:,5]-(z-.12))<.003)&(bounds[:,u]<=x)
        w.update(frame=[frame],bars=keys[bars].tolist(),rail=keys[rail].tolist(),lintel=keys[lintel].tolist(),cap=keys[cap].tolist(),sill=keys[sill].tolist())
    return dict(frames=len(front),missing=len(ws)-len(front),unbound=int((counts==36).sum()-len(front)),
        kinds=dict(Counter(str(tuple(len(w.get(f,[]))for f in ['bars','rail','lintel','cap','sill']))for w in ws if 'frame'in w)))
def dormers(m,ws,z0=14.6):
    out=[]
    p=quat(m)
    bounds=np.array([box(m.tri[r])for r in p.values()])
    keys=np.array(list(p))
    lengths=np.array(list(map(len,p.values())))
    t=m.tri;n=normal(t)
    for w in ws:
        if abs(w['low']-z0)>.001:continue
        a=w['ax'];u=w['s'];x=(w['x']+w['X'])*.5;d=w['d'];z=w['low']
        h=bounds[:,[a,a+3]]*w['sign'];mid=bounds[:,[u,3+u]].mean(1)
        main=(abs(mid-x)<.001)&(bounds[:,u]<=w['x']-.15)&(bounds[:,2]<=z)&(bounds[:,5]>w['high']+.18)&(abs(h.max(1)-d)<.38)
        cards=(lengths==2)&(abs(mid-x)<.003)&(abs(h.max(1)-d)<.35)&(abs(bounds[:,2]-z)<.1)&(abs(bounds[:,5]-w['high'])<.1)
        if main.sum()!=1:
            out.append(('unbound',w['i'],keys[main].tolist()))
            continue
        ix,=np.flatnonzero(main)
        w['core']=int(keys[ix]);w['card']=keys[cards].tolist()
        w['core_d']=round(float(h[ix].max()),4)
        w['core_z']=round(float(bounds[ix,5]),5)
        planes=(n[:,2]>.38)&(n[:,2]<.97)&(n[:,a]*w['sign']>.34)&(t[:,:,u].min(1)<x)&(t[:,:,u].max(1)>x)
        midaxis=(t[:,:,a]*w['sign'])
        plane=planes&(midaxis.max(1)>d-.08)&(midaxis.min(1)<d+.08)
        hts=t[plane,0,2]+(t[plane,0,a]-d*w['sign'])*n[plane,a]/n[plane,2]
        if not len(hts):
            out.append(('no_roof',w['i']));continue
        idx=np.argmin(abs(hts-z))
        w['surface']=round(float(hts[idx]),5)
        w['pitch']=round(float(abs(n[plane][idx,a]/n[plane][idx,2])),5)
        out.append((w['core_d']-d,w['core_z'],len(w['card']),w['surface'],w['pitch']))
    return out
def analyze(root,k):
    print(k.split('/')[1][4:],end=' ')
    for l in range(3):
        m=asset(root,k,l)
        v=asset(root,k,0,'_Win')
        ws=seats(v)
        report=bind(m,v,ws)if l<2 else {}
        top=dormers(m,ws,11.2 if k.endswith("McClelland")else 14.6)
        if l<2:print(report['missing'],report['unbound'],report['kinds'],end=' ')
        if l!=1:print(set(map(str,top))if len(top)<2 else str(top[0])+'/'+str(len(top))+'n='+str(len(set(top)))if all(isinstance(r[0],float)for r in top)else str(top[:1]),end=' ')
    print(flush=True)
if __name__=='__main__':
    import traceback
    root=Path(sys.argv[1])
    for k in j(root/'index.json'):
        if k.startswith('Penn/Quad'):
            try:analyze(root,k)
            except Exception as e:
                print('ERROR',repr(e),flush=True)
                traceback.print_exc()
