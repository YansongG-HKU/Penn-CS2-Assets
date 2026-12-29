"""Transfer the five visible gables to the far drum. Keep the crown, all merlons, original angular breaks and heights."""
from geo import *
from building_parts import soup,oriented
from surface import Asset
from full_layers import delta
from planeaudit import test
from support_scan import clusters
from visibility import Wgrid
from collections import OrderedDict
from vertex_move import relocate
F='Penn/FisherFineArts'
def drum(orig,r0=13.26,r1=13.7,r2=12.3,expand=0.):
    seq=orig.reshape(-1,3);c=np.array([-14.,2.])
    xy=np.unique(seq[abs(seq[:,2])<.0001,:2],axis=0)-c
    ang=np.arctan2(xy[:,1],xy[:,0])
    ang0=np.sort(np.round(np.rad2deg(ang)%360.,2))
    assert len(ang0)==20 and np.allclose(ang0[[0,-1]],[35,325])
    d=np.c_[np.cos(np.deg2rad(ang0)),np.sin(np.deg2rad(ang0))]
    levels=[(r0,0.),(r1,6.95),(11.8,6.95),(11.8,17.),(r2,17.5)]
    ext=np.zeros(len(d))
    ext[[0,1,-2,-1]]=expand
    R=[np.c_[c+d*(r+ext[:,None]if z in (0.,17.5)or r==r1 else r),np.full(len(d),z)]for r,z in levels]
    # The +/-35 degree chord remains entirely in the nave, on all four strips.
    bands=[]
    for a,b in zip(R,R[1:]):
        bands.append(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1)[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3))
    top=np.stack([R[-1],np.roll(R[-1],-1,axis=0),np.tile([-14.,2.,25.1],(20,1))],1)
    return np.vstack(bands),top
def fronts(m,width=1.90,front=12.31,inside=9.5,lip=22.55):
    group(m);result=[]
    for i,s in m.groups.items():
        T=m.tri[s]
        if len(T)!=8 or abs(T[:,:,2].max()-22.4)>.0001:continue
        ridge=np.unique(T[T[:,:,2]>22.39].round(4),axis=0)
        assert len(ridge)==2
        c=np.array([-14.,2.]);direction=ridge[:,:2].mean(0)-c
        rad=np.round(np.rad2deg(np.arctan2(direction[1],direction[0]))%360.,2)
        assert rad in (108.,144.,180.,216.,252.)
        n=np.array([np.cos(np.deg2rad(rad)),np.sin(np.deg2rad(rad)),0.])
        h=np.array([-n[1],n[0],0.]);up=np.array([0.,0.,1.]);orig=np.r_[c,0.]
        def at(r,u,z):return orig+n*r+h*u+up*z
        def section(rr,d,t,f,w):return np.stack([at(d,-1.60,17.48),at(d,1.6,17.48),at(rr,w,t),at(rr,0.,f),at(rr,-w,t)])
        fa=section(front,11.98,19.95,lip,width)
        ba=section(inside,9.7,20.,22.40,1.9)
        ba[0]=ba[1]=at(9.7,0.,16.1)
        # A pentagon at the front and a shortened rear end. The lower edge and omitted underside lie
        # inside the circular shoulder. Preserve three upper sloping ridges.
        A=np.array([[0,1,2],[2,4,0],[2,3,4]])
        sides=np.stack([fa,np.roll(fa,-1,axis=0),np.roll(ba,-1,axis=0),ba],1)[1:]
        sides=sides[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
        net=oriented(np.vstack([fa[A],ba[A[1:]],sides]),(fa+ba).mean(0)*.5)
        assert len(net)==13
        result.append((rad,net))
    assert len(result)==5
    return np.vstack([t for _,t in sorted(result,key=lambda row:row[0])])
def form(d,r0=13.26,r1=13.7,w=1.9,front=12.31,inside=9.5,lip=22.55,r2=12.3,expand=0.):
    a=asset(d,F,2);mid=readmesh(d,F,1);assert len(a.t)==500
    t=a.tri
    ring,roof=drum(t[12:244],r0,r1,r2,expand)
    gables=fronts(mid,w,front,inside,lip)
    # Two end walls blocked by the drum/west wing. The tower's internal
    # shaft retains its exterior. One continuous roof beneath it.
    omit=[244,245,492,493]+list(range(252,258))+list(range(316,324))+list(range(332,340))
    upper=np.array([[5.65,-12.30,33.6],[14.35,-12.30,33.6],[14.35,-3.70,33.6],[5.65,-3.70,33.6]])
    lower=np.array([[6.,-12.,33.],[14.,-12.,33.],[14.,-4.,33.],[6.,-4.,33.]])
    a0=np.stack([lower,np.roll(lower,-1,axis=0),np.roll(upper,-1,axis=0),upper],1)
    ledge=a0[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
    cap=np.vstack([upper[[[0,1,2],[0,2,3]]],ledge])
    assert np.max(abs(t[316:324,:,2]-33.6))<.000025
    i=np.arange(244,len(t));i=i[~np.isin(i,omit)]
    old=t[i].copy()
    # Registered long roof and east return, including the under-eave.
    group(mid)
    shape=[s for s in mid.groups.values()if len(s)==8 and np.max(abs(np.r_[bounds(mid.tri[s])]-[-14.4,-6.4,18,8.4,10.4,25]))<.0001]
    assert len(shape)==1
    long=mid.tri[shape[0]].round(4)
    bodyflag=np.isin(i,np.arange(246,252))
    old[:,:,2][bodyflag[:,None]&(abs(old[:,:,2]-18.3)<.00005)]=18.
    merlons=np.isin(i,np.r_[258:308,350:370,392:482])
    # Seat all 16 merlons on the same 33.60 m course as the middle tier.
    old[:,:,2][merlons[:,None]&(abs(old[:,:,2]-33.51)<.00006)]=33.6
    q=np.isin(i,range(308,316));old[:,:,2][q[:,None]&(abs(old[:,:,2]-33.6)<.00006)]=33.
    # Upper small projecting cap is one bevel between its original stops.
    q=np.isin(i,range(340,348))[:,None]&(abs(old[:,:,2]-37.5)<.00006)
    old[:,:,:2][q]=np.array([7.5,-10.5])+np.sign(old[:,:,:2][q]-[7.5,-10.5])*.9
    old=old.round(4)
    roofmask=(abs(normal(old)[:,2])>.05)
    body=old[(~merlons)&(~roofmask)];roofs=np.vstack([old[(~merlons)&roofmask],cap,long])
    parts=OrderedDict(foot=t[:12].round(4),facade=body,merlon=old[merlons],roof=roofs,drum=ring,cone=roof,dormer=gables)
    assert sum(map(len,parts.values()))==497
    return parts
def pane(d,shell):
    a=Asset(d/'staged',d/'cache',F,j(d/'index.json')[F]['base'],2,'_Win')
    p=a.p.copy();lifts=[];normal1=normal(a.tri)
    for i,s in a.groups.items():
        lo,hi=bounds(a.tri[s])
        if lo[0]>-15 or abs(lo[2]-1.4)>.0001 or abs(hi[2]-3)>.0001:continue
        pos=np.unique(a.t[s])
        f=normal1[s].mean(0);f[2]=0;f/=np.linalg.norm(f)
        coords=a.p[pos]
        idx,dist,y=shell.cast(coords+f*.35,np.broadcast_to(-f,coords.shape))
        assert (idx>=0).all()and np.max(abs(dist-.35))<.18 and (shell.n[idx]@f>.99).all()
        n=shell.n[idx]
        surf=(shell.tri[idx,0]*n).sum(1)
        shift=(.018+surf-(coords*n).sum(1))/(n@f)
        p[pos]+=shift[:,None]*f
        lifts.append((i,float(shift.min()),float(shift.max())))
    assert len(lifts)==7
    return a,p,lifts
def scan(d,parts):
    T=np.vstack(list(parts.values()));m=soup(T);r=test(m)
    a=readmesh(d,F,1);b=readmesh(d,F,2)
    print('triangles',len(T),'same',r['same']['count'],'opposed',r['opposed']['count'],'free',len(looseT(m)))
    f,p,lifts=pane(d,m)
    w=Mesh(p,f.t)
    print('lifts',lifts[0],flush=True)
    q=(Wgrid(14)@w.tri).reshape(-1,3);n=np.repeat(w.n,len(Wgrid(14)),0)
    i,s,_=m.cast(q+n*.0001,-n)
    print('behind',[int((s>v).sum())for v in [.025,.095,1]],float(s.min()),float(s.max()),flush=True)
    for az,el,N in [(0.,90.,1760),(0.,7.,832),(90.,7.,832),(180.,7.,832),(270.,7.,832)]:
        ps,step,o=project([(x.p,x.t)for x in (a,b,m)],az,el,N)
        dep=[raster(p,x.t,N)[0]for p,x in zip(ps,[a,b,m])]
        x,y=[delta(dep[0],other,step)for other in dep[1:]]
        print(az,el,[(s['iou'],s['over_1m_m2'],s['jump_integral'])for s in [x,y]],flush=True)
def looseT(m):
    L=tags(m.tri,(.001,))[0]
    return set(L)-set(L[m.tri[:,:,2].min(1)<.001])
if __name__=='__main__':
    d=P(sys.argv[1]);parts=form(d,*map(float,sys.argv[2:]));scan(d,parts)
