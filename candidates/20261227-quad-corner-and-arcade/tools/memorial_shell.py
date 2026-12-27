"""Retain the existing north through arch and centreline. Sample the native tier for all six crown rows."""
from morningside_shell import *
from memorial_anchor import K
from surface import normal
import manifold3d as md
def cub(x,X,y,Y,z,Z):return md.Manifold.cube((X-x,Y-y,Z-z)).translate((x,y,z))
def squeeze(a):
    a=a.as_original().simplify(.00001)
    assert a.status()==md.Error.NoError
    q=a.to_mesh64()
    return q.vert_properties[q.tri_verts].round(6)
def volume(t):
    v,f=weld(t.reshape(-1,3),np.arange(t.size//3).reshape(-1,3),1.e-6)
    return md.Manifold(md.Mesh64(v.copy(),f.astype('u8')))
def survey():
    # Exact 12-sided rise from native split points, not an estimate from the distant impostor.
    a=np.linspace(0,np.pi,13)
    return np.c_[2.1*np.cos(a),3.14+2.28*np.sin(a)]
def door():
    sec=np.concatenate([[[-2.1,-.12],[2.1,-.12]],survey()])[:,::-1]
    return volume(prism(sec,1,-11.6,11.6))
def station(r,n,h,x,y):
    t=np.arange(n)*(2*pi/n)
    return np.column_stack([x+np.cos(t)*r,y+np.sin(t)*r,np.full(n,h)])
def crown(x,n):
    central=(x==0)
    y=-5.2 if central else -4.6
    rise=30.9 if central else 26.9
    r=3.6 if central else 2.7
    seq=[(1,0),(1.18,.55),(1.05,1.10),(.6,1.65),(.18,2.),(.12/r,2.30)]
    a=[station(R*r*factor,i,rise+Z*r,x,y)for (R,Z),i,factor in zip(seq,n,[1.06,1.011 if central else 1.02,1.045,1.,1.08,1.])if i]
    a[0][:,2]-=.4
    out=[fill_ring(a[0],False)]
    for old,new in zip(a,a[1:]):out.append(weave(old,new))
    out.append(finish(a[-1],np.array([x,y,rise+2.9*r])))
    return np.concatenate(out)
def design(n=(6,10,7,0,4,3),c=(6,12,8,0,4,3)):
    t={}
    t['paving']=box(-12,12,-12,12,-.05,0.)
    body=cub(-11,11,0,10.6,0,14.3)+cub(-10.2,10.2,-9.6,.4,0,26)+cub(-4.2,4.2,-10.8,.4,0,30)
    t['gate']=squeeze(body-door())
    # The 4.2 m clear opening and the 5.42 m crown are retained through the central arch.
    t['lintel']=box(-2.7,2.7,-11.5,-10.80,5.7,6.)
    t['roof']=prism([(-.5,14.3),(11.1,14.3),(5.3,18.275)],0,-11.35,11.35)
    for i,x in enumerate([-5.,5.]):
        t['dormer'+str(i)]=prism([(14.31,x-1.732),(14.31,x+1.732),(16.9,x+1.732),(18.8,x),(16.9,x-1.732)],1,8.08,10.36)
        # Move only the rear apex of the hood to the outer eave. Keep the window plane on its own vertical backing.
        d=t['dormer'+str(i)]
        side=np.all(abs(d[:,:,1]-10.36)<.00001,axis=1)
        lower=panel([[x+1.732,10.36,14.31],[x-1.732,10.36,14.31],[x-1.732,10.36,16.9],[x+1.732,10.36,16.9]])
        top=np.array([[[x+1.732,10.36,16.9],[x-1.732,10.36,16.9],[x,10.36,18.8]]])
        d=np.concatenate([d[~side],lower,top])
        d[:,:,1][(d[:,:,1]>10.34)&(d[:,:,2]>18.7)]=10.50
        t['dormer'+str(i)]=d
        X=x*1.6
        t['chimney'+str(i)]=box(X-1.05,X+1.05,4.55,6.05,17.25,21.175)
    for i,x in enumerate([-7.2,0.,7.2]):
        central=x==0
        h=30. if central else 26.
        w=4.50 if central else 3.30
        y=-11.1 if central else -9.9
        t['cap'+str(i)]=box(x-w,x+w,y,.7,h,h+.5)
        for s,D in enumerate((y,.4)):
            t['row'+str(i)+str(s)]=box(x-w+.05,x+w-.05,D,D+.3,h+.5,h+1.3)
        t['onion'+str(i)]=crown(x,c if central else n)
    return t
if __name__=='__main__':
    root,dest=map(Path,sys.argv[1:3])
    m=design()
    record(root,K,dest,m)
