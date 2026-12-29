"""Check the original local frame after real Blender import. No field survey implied."""
from section_targets import *
from window_match import views
from components import components
from emission_study import evaluate
K='Penn/AnnenbergCenter'
def lobby(m,g):
    dx=.0123
    p=grid(np.arange(-4.897,4.897,dx),[-12.5],np.arange(.805,7.297,dx))
    i,y=cast(m,p,1,1);j,d=cast(g,p,1,1)
    valid=(i>=0)&(y<-11.90)
    z=tags(np.r_[m.tri,g.tri],[.001])[0]
    unseated=set(z[len(m.t):])-set(z[:len(m.t)][m.tri[:,:,2].min(1)<.01])
    return dict(grid_m=dx,samples=len(p),frame=int(valid.sum()),clear_glass=int(((j>=0)&~valid).sum()),
        uncovered=int(((~valid)&(j<0)).sum()),unseated_glass_groups=len(unseated))
def step(m):
    p=grid(np.linspace(-4.88,4.88,149),np.arange(4),np.linspace(.009,.629,23))
    h=.2*(p[:,1]+1);p[:,1]=-15.+p[:,1]*.64+p[:,2];p[:,2]=h+.096
    steps=exact(m,p,h)
    seam=exact(m,grid(-4.891+np.r_[-.03,-.01,-.003,-.00013,.00013,.003,.01,.03],
                    np.linspace(-13.076,-12.24,281),[.891]),.8)
    p=grid(np.linspace(-7.23,-4.90,52),np.linspace(-24.585,-13.415,389),[.91])
    slope=exact(m,p,.006+(p[:,1]+24.6)*.794/11.20)
    lo=exact(m,grid(np.linspace(-7.23,-4.90,52),np.linspace(-25.594,-24.62,36),[.128]),.006)
    hi=exact(m,grid(np.linspace(-7.23,-4.94,52),np.linspace(-13.392,-12.20,55),[.866]),.80)
    return dict(steps=steps,landing_seam=seam,left_slope=slope,lo=lo,hi=hi)
def top(m):
    canopy=exact(m,grid(np.linspace(-7.18,7.18,163),np.linspace(-15.647,-13.6,59),[9.43]),9.20)
    x=np.linspace(10.75,37.65,211)
    wings=exact(m,grid(np.r_[-x,x],np.linspace(-29.67,27.67,281),[15.2]),14.35)
    link=exact(m,grid(np.linspace(-7.65,7.65,135),np.linspace(10.075,31.665,187),[15.]),12.35)
    roof=exact(m,grid(np.linspace(-5.42,5.42,113),np.linspace(-5.135,1.13,93),[32.]),31.20)
    x=np.linspace(10.32,35.68,158)
    lawn=exact(m,grid(np.r_[-x,x],np.linspace(-34.698,-31.304,58),[.135]),.08)
    curb=exact(m,grid(np.r_[-x,x],np.linspace(-34.995,-34.705,9),[.135]),.06)
    return dict(canopy=canopy,wing_roofs=wings,rear_link=link,tower=roof,green=lawn,edge=curb)
def study(prev,root):
    levels=[];layers=[];main=fbx(root,K,0,'_Win')[1]
    for l in range(3):
        m,row=audit(prev,root,K,l)
        q=row['after'];w=fbx(root,K,l,'_Win')[1];f=q['fine_window']
        assert len(w.t)==402 and np.array_equal(w.uv,main.uv) and abs(w.tri-main.tri).max()<.00001
        count=len(components(w.p,w.t,.0001));assert count==200
        assert not q['exposed_plate_centers'] and not q['disconnected_groups_above_grade']
        assert not (f['missed_back'] or f['below_1mm'] or f['deep_20cm'])
        assert not any(q['topology'][x]for x in ['wrong_pair','repeated_triangles','collapsed_edges'])
        assert np.allclose(np.ptp(m.p,axis=0),[80.,72.,31.25],atol=.00005)
        if l==2:assert len(m.t)<=500
        g=fbx(root,K,l,'_Gls')[1];old=fbx(prev,K,l,'_Gls')[1]
        assert np.array_equal(old.tri,g.tri) and np.array_equal(old.uv,g.uv)
        row['old_entry']=lobby(fbx(prev,K,l)[1],old)
        row['entry']=lobby(m,g)
        assert not row['entry']['uncovered'] and not row['entry']['unseated_glass_groups']
        row['through_glass']=pane_check(m,g,12)
        assert not row['through_glass']['missed_back']
        assert np.allclose(row['through_glass']['backing_distance_m_p0_p50_p100'],4.72,atol=.00004)
        row['entrance']=step(m)
        row['heights']=top(m)
        row['openings']=count
        layers.append((m,w));levels.append(row)
        print(l,q['triangles'],row['old_entry'],row['entry'],flush=True)
    return dict(levels=levels,visible_windows=views(layers,512),emission=dict(before=evaluate(prev,K),after=evaluate(root,K)))
if __name__=='__main__':save(Path(sys.argv[3]),study(Path(sys.argv[1]),Path(sys.argv[2])))
