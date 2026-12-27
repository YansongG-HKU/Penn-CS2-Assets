"""College Hall. Measurements on three actual reopened FBXs in site metres.
The stair count is an interpretation of the Penn facilities range.
"""
from section_targets import *
from window_match import views
from components import components
from emission_study import evaluate
K='Penn/CollegeHall'
def approach(m,l):
    v=np.arange(18)[:,None]+np.linspace(.055,.945,11)
    p=grid(np.linspace(-2.775,2.775,149),-26.75+.3*v.ravel(),[3.6])
    f=(p[:,1]+26.75)/.3
    target=(np.floor(f)+1)*.17
    r=exact(m,p,target if l<2 else .085+f/18.*(3.06-.085),eps=.000092)
    h=cast(m,p)[1]
    r['max_delta_vs_treads_m']=round(float(abs(h-target).max()),6)
    r['landing']=exact(m,grid(np.linspace(-2.75,2.75,151),np.linspace(-21.338,-20.615,45),[3.9]),3.06)
    r['vestibule']=exact(m,grid(np.linspace(-1.385,1.385,115),np.linspace(-20.734,-19.812,47),[3.291]),3.06)
    return r
def windows(m,w):
    # Clear the lower unbarred section of all dormers, using their local
    # axes. Read the direction from the imported card, not the roof.
    pts=[];dirs=[]
    for g in components(w.p,w.t,.0001):
        p=w.tri[list(g)];lo=p.min((0,1));hi=p.max((0,1))
        if lo[2]<22.1 or hi[2]-lo[2]>3.:continue
        x,y,z=(lo+hi)/2
        s=grid(x+np.r_[np.linspace(-.49,-.105,21),np.linspace(.105,.49,21)],[y],lo[2]+np.linspace(.036,.444,17))
        pts.extend(s);dirs.extend(np.tile([0,np.sign(y),0.],(len(s),1)))
    assert len(pts)==13*42*17
    pts=np.asarray(pts);dirs=np.asarray(dirs)
    i,t,_=m.cast(pts,dirs);k,d,_=m.cast(pts,-dirs)
    return dict(samples=len(i),front_covered=int(((i>=0)&(t<.85)).sum()),
        no_local_backing=int(((k<0)|(d>.2)).sum()),p0_p50_p100_m=np.percentile(d,[0,50,100]).round(5).tolist())
def roof(m):
    r=[]
    for x,X,y,Y,h in [(-37.,-28.,-13.,9.,27.65),(28.,37.,-13.,9.,27.65),
                    (-23.,-13.,-6.9,6.5,26.85),(13.,23.,-6.9,6.5,26.85),(-7.5,7.5,-15.8,12.8,29.05)]:
        r.append(exact(m,grid(np.linspace(x,X,89),np.linspace(y,Y,127),[39.]),h,eps=.00012))
    tips=[]
    for x,y in [(s*x,y)for s in [-1,1]for x,y in [(40,-16.5),(40,12.5),(10,-19.5)]]:
        p=m.p[np.hypot(m.p[:,0]-x,m.p[:,1]-y)<.16,2]
        assert len(p) and abs(p.max()-(32.4 if abs(x)==10 else 31.8))<.0001
        tips.append(round(float(p.max()),4))
    lights=[]
    for x in [-4.2,4.2]:
        p=m.p[np.hypot(m.p[:,0]-x,m.p[:,1]+21.9)<.38,2]
        assert abs(p.max()-3.63)<.0001
        lights.append(round(float(p.max()),4))
    return dict(plateaus=r,spire_tips=tips,lanterns=lights)
def enclosed(w):
    count=0
    for g in components(w.p,w.t,.0001):
        p=w.tri[list(g)].reshape(-1,3)
        inside=(abs(p[:,0])>10)&(abs(p[:,0])<25.5)&(p[:,1]>-9.5)&(p[:,1]<9)&(p[:,2]>.05)&(p[:,2]<20.68)
        count+=int(inside.all())
    return count
def study(prev,root):
    levels=[];layers=[];main=fbx(root,K,0,'_Win')[1]
    for l in range(3):
        m,row=audit(prev,root,K,l)
        q=row['after'];w=fbx(root,K,l,'_Win')[1];f=q['fine_window']
        assert len(w.t)==2615 and np.array_equal(w.uv,main.uv) and abs(w.tri-main.tri).max()<.00001
        count=len(components(w.p,w.t,.0001));assert count==261
        assert not q['exposed_plate_centers'] and not q['disconnected_groups_above_grade']
        assert not (f['missed_back'] or f['below_1mm'] or f['deep_20cm'])
        if l<2:
            old=fbx(prev,K,l,'_Gls')[1];g=fbx(root,K,l,'_Gls')[1]
            assert np.array_equal(old.tri,g.tri) and np.array_equal(old.uv,g.uv)
        else:assert len(m.t)<=500
        M=fbx(prev,K,l)[1];W=fbx(prev,K,l,'_Win')[1]
        row['buried_before_after']=[enclosed(W),enclosed(w)]
        row['dormers_before']=windows(M,W)
        row['dormers_after']=windows(m,w)
        row['entry']=approach(m,l)
        row['roof']=roof(m);row['openings']=count
        print(l,q['triangles'],row['buried_before_after'],row['dormers_before'],row['dormers_after'],flush=True)
        assert row['buried_before_after']==[56,0]
        assert not row['dormers_after']['front_covered'] and not row['dormers_after']['no_local_backing']
        layers.append((m,w));levels.append(row)
    return dict(levels=levels,visible_windows=views(layers,512),emission=dict(before=evaluate(prev,K),after=evaluate(root,K)))
if __name__=='__main__':save(Path(sys.argv[3]),study(Path(sys.argv[1]),Path(sys.argv[2])))
