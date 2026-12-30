"""Seat Memorial Tower's existing window sets and masonry arch without changing their x / z sections."""
from anchor_faces import *
from morningside_shell import groups
K="Penn/QuadMemorialTower"
def fit(m,l):
    p=m.p.copy()
    covered=np.zeros(len(p),bool)
    D={}
    for i,g in groups(m).items():
        T=m.tri[g];a=T.min((0,1));b=T.max((0,1));dx,dy,dz=b-a
        q=np.unique(m.t[g].ravel());v=m.p[q]
        use=None
        def change(dx=0,dy=0,dz=0):
            nonlocal use
            use=v+[dx,dy,dz]
        if (i==[6145,5001][l] or i==[6266,5109][l]):
            assert abs(b[1]+10.9)<.001
            use=v.copy()
            use[np.abs(v[:,1]+10.9)<1.e-4,1]=-10.79
        elif a[1]>10.699 and b[2]<14.31 and dx<4.5:
            # Anchor the entire cut window including its 4.5 mm opaque backplate.
            change(dy=-.142-(.014 if dx>1.48 and dz<.083 else 0.))
        elif b[1]<-9.70 and b[1]>-10.1 and a[1]>=-10.01 and dx<2.51 and a[2]<24.025:
            change(dy=.142+(.014 if dx>1.44 and dz<.083 else 0.))
        elif b[1]<-10.9 and b[1]>-11.02 and dx<2.5 and a[2]<27.6 and a[2]>6.36:
            change(dy=.142+(.014 if dx>1.44 and dz<.083 else 0.))
        elif a[1]>=10.41-.001 and a[1]<10.61 and b[1]<10.71 and a[2]>=14.29 and b[2]<17.31 and dx<2.51:
            # Two dormers retain their existing nearby plane, with a true window reveal back to y=10.3.
            change(dy=-.075-(.014 if dx>1.44 and dz<.083 else 0.),dz=.241)
        elif a[1]<-9.62 and abs(b[1]-.45)<.001 and 6.<dx<6.2:
            # Stop at the adjacent central bands, with no hidden 100 mm cross-over.
            use=v.copy()
            i0=abs(abs(v[:,0])-4.15)<1.e-4
            use[i0,0]=np.sign(v[i0,0])*4.25
            use[v[:,1]>.44,1]-=.006
        elif abs(dz-.50)<.001 and abs(dx-.50)<.001 and abs(dy-.06)<.001 and np.isclose(b[2],(14.1),atol=.00005):
            # Top skin of this quoin coincides with the horizontal belt.
            use=v.copy();use[v[:,2]>14.,2]-=.012
        if use is None:use=v.copy()
        if abs(dz-.5)<.001 and abs(dy-.06)<.001 and min(abs(a[2]-s)for s in (3.6,20.6))<.001:
            use[v[:,2]<a[2]+.01,2]+=.012
        # Set buried faces inside the contacting cap, keeping eaves, summit and visible roofs.
        if len(T)==12 and abs(dz-.9)<.001 and min(abs(dy-10.8),abs(dy-9.6))<.01:
            if min(abs(a[2]-s)for s in (26.,30.))<.001:use[v[:,2]<a[2]+.01,2]+=.015
        if abs(dx-3)<.001 and abs(a[2]-13.9)<.001:use[v[:,2]<14.,2]+=.021
        if abs(a[2]-16.9)<.001 and abs(dx-2.8)<.001:use[v[:,2]<17.,2]-=.012
        if abs(a[2]-14.3)<.001 and abs(dx-.70)<.001:use[v[:,2]<14.31,2]-=.012
        if abs(a[2]-14.3)<.001 and abs(dx-2.0)<.001 and dy<.31:use[v[:,2]<14.31,2]-=.007
        if np.max(abs(use-v))>1e-7:
            assert not covered[q].any()
            covered[q]=True;p[q]=use
            D[str(i)]=len(q)
    return p,D
def fitwin(w):
    p=w.p.copy()
    p[(p[:,1]>10.4)&(p[:,1]<10.6),2]+=.241
    p[:,1]+=np.select([p[:,1]<0,p[:,1]>10.7],[.142,-.142],default=-.075)
    return p
def main(root,out):
    book={}
    for l in range(2):
        f,m=fbx(root,K,l)
        fw,w=fbx(root,K,l,'_Win')
        p,d=fit(m,l)
        stem=out/'edits'/K
        book[l]=dict(affected=d,window=shift(fw,w,stem/fw.name,fitwin(w),True),body=shift(f,m,stem/f.name,p))
        print(l,len(d),book[l]['body'])
    save(out/'records'/(K+'.json'),book)
if __name__=='__main__':
    import sys
    main(*map(Path,sys.argv[1:3]))
