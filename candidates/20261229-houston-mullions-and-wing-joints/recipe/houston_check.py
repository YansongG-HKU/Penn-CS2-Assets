"""Audit both approaches, wing bays, roofs and window locations using Blender FBX readback."""
from section_targets import *
from emission_study import evaluate
from window_match import views
from raster_followup import check
K='Penn/HoustonHall'
def entrance(m,l):
    p=grid(np.linspace(-2.51,2.51,79),np.linspace(14.031,18.883,137),[.48])
    slope=exact(m,p,.36-.356*(p[:,1]-14.02)/4.87)
    upper=exact(m,grid(np.linspace(-2.52,2.52,91),np.linspace(11.77,14.01,47),[.49]),.36)
    lower=exact(m,grid(np.linspace(-2.52,2.52,91),np.linspace(18.903,19.33,22),[.075]),.004)
    p=grid(np.linspace(-4.79,4.79,167),np.arange(5),np.linspace(.01,.49,12))
    z=.18*(p[:,1]+1.);p[:,1]=-14.5+.5*p[:,1]+p[:,2];p[:,2]=z+.142
    steps=exact(m,p,z)
    leaves=[]
    for s,y,z0 in [(1,11.43,.36),(-1,-9.70,.90)]:
        p=grid(np.linspace(-.97,.97,69),[y+s*.8],np.linspace(z0+.014,z0+3.19,93))
        i,v=cast(m,p,1,-s)
        assert ((i>=0)&(abs(y-v)<.223)).all()
        leaves.append(dict(normal_y=s,rays=len(i),y_m=np.round([v.min(),v.max()],6).tolist()))
    return dict(north_slope=slope,north_landing=upper,north_toe=lower,doors=leaves,south_steps=steps)
def bays(m,l):
    items=[]
    for x in [-34.,34.]:
        for s,y in [(-1,-15.2),(1,16.2)]:
            p=grid(np.linspace(x-3.53,x+3.53,96),[y+s*.70],np.linspace(.812,9.786,137))
            i,v=cast(m,p,1,-s);offset=s*(v-y)
            good=(i>=0)&(offset>=-.0001)&(offset<.33)
            assert good.all(),(len(i),good.sum(),p[~good][:2],v[~good][:2])
            roof=exact(m,grid(np.linspace(x-3.77,x+3.77,96),y+s*np.linspace(-1.185,.18,26),[10.55]),10.2)
            items.append(dict(measured_plane_y=y,faces=len(i),offset_range_m=np.round([min(offset),max(offset)],6).tolist(),cap=roof))
    return items
def evaluate_ridge(m):
    peak=[]
    for x in [-34.,34.]:
        q=grid([x],np.linspace(-13.22,14.88,248),[22.6])
        peak.append(exact(m,q,21.40))
        peak.append(exact(m,grid(np.linspace(x-.29,x+.29,19),np.linspace(-14.113,-13.603,23),[22.6]),21.5))
    roof=exact(m,grid(np.linspace(-16.8,16.8,776),[2.],[18.19]),17.4)
    stack=exact(m,grid(np.r_[np.linspace(-21.04,-18.96,27),np.linspace(18.96,21.04,27)],np.linspace(.86,2.94,29),[22.]),19.8)
    return dict(wing_ridge_and_crowns=peak,center=roof,chimneys=stack)
def study(prev,root):
    levels=[];layers=[];main=fbx(root,K,0,'_Win')[1]
    for l in range(3):
        m,row=audit(prev,root,K,l)
        q=row['after'];w=fbx(root,K,l,'_Win')[1];f=q['fine_window']
        assert len(w.t)==204 and np.array_equal(w.uv,main.uv) and np.allclose(w.tri,main.tri,atol=.00001,rtol=0)
        assert np.allclose(np.ptp(m.p,axis=0),[88.,40.,21.55],atol=.00005)
        assert not (q['disconnected_groups_above_grade'] or q['exposed_plate_centers'])
        assert not (f['below_1mm'] or f['missed_back'] or f['deep_20cm'])
        assert not any(q['topology'][x] for x in ('wrong_pair','repeated_triangles','collapsed_edges')),q
        if l==2:assert len(m.t)<=500
        row['entrances']=entrance(m,l)
        row['bays']=bays(m,l)
        row['roof']=evaluate_ridge(m)
        x=np.linspace(6.71,24.79,149)
        row['green']=exact(m,grid(np.r_[-x,x],np.linspace(-18.791,-9.714,91),[.198]),.08)
        row['curb']=exact(m,grid(np.r_[-x,x],np.linspace(-18.99,-18.814,5),[.22]),.06)
        layers.append((m,w));levels.append(row);print(l,q['triangles'],f,flush=True)
    alignment=dict(before=evaluate(prev,K),after=evaluate(root,K))
    follow=[]
    for l in [0,1]:
        row=check([m for m,w in layers],az=270,el=8,l=l,supersample=31)
        row.pop('center_hits')
        assert not row['rear']
        follow.append(row)
    return dict(levels=levels,grazing_check=follow,emission=alignment,visible_windows=views(layers,512))
if __name__=='__main__':save(Path(sys.argv[3]),study(Path(sys.argv[1]),Path(sys.argv[2])))
