"""Irvine: read the six post-export meshes. Compare the whole plan and seven fitted roofs.
The first is an interpolated reference. The second is an implementation check on inputs,
not a second field survey or new assessment of withheld point returns.
"""
from penn_detail import *
from irvine_detail import frame,K,REFERENCE,read_controls,readobj,geometry,sh,filehash
def heights(m,xy):
    _,d,_=shoot(m,np.c_[xy,np.full(len(xy),100.)],[0,0,-1])
    return 100.-d
def field(root):
    poly,roof,s=read_controls(root)
    def path(name):return root/('20261120-irvine-'+name)
    env=path('closed-survey-envelope')
    src=next(env.glob('*.obj'))
    assert filehash(src)=='4f842b3f094d4a3cfa7b0c118ee803140c035e0a4038120c1815cada5e579095'
    ref=geometry(readobj(src))
    assert len(ref.t)==10964
    y,x=np.mgrid[26:-26:-.25,-26:26:.25].reshape(2,-1)
    p=np.c_[x,y][sh.contains_xy(poly,x,y)]
    z=heights(ref,p)
    assert np.isfinite(z).all() and len(p)==31067
    regions={'envelope_25cm':(p,z)}
    sec=next(path('secondary-roof-surfaces').glob('*.obj'))
    assert filehash(sec)=='7bfe08c8c19386027536ececf6245df149f3014c118a371e5bcc1f149c38a303'
    main=next(path('main-roof-blockout').glob('*.obj'))
    assert filehash(main)=='ef5facb019b8ebf9a0c2eb1008764cd592a6f6bc53c06253d1e363099f99c44d'
    tri=readobj(sec);groups={}
    for line in sec.read_text().splitlines():
        if line.startswith('o '):
            name=line[2:]
            groups[name]=[]
        if line.startswith('f '):groups[name].append(sum(map(len,groups.values())))
    assert len(groups)==6 and len(tri)==sum(map(len,groups.values()))
    for k,T in [('upper_main',roof)]+[(name,tri[g])for name,g in groups.items()]:
        y,x=np.mgrid[26:-26:-.13,-26:26:.13].reshape(2,-1)
        v=np.c_[x,y];u=heights(geometry(T),v)
        sel=np.isfinite(u)
        assert sel.sum()>100
        regions[k]=(v[sel],u[sel])
    fit=j(path('lidar-roof-controls')/'irvine-roof-plane-fit.json')
    origin=np.array(fit['body_center_local_origin_utm'])
    M=np.array([fit['local_east_axis_utm'],fit['local_north_axis_utm']])
    assert abs(np.linalg.det(M)-1)<1e-6
    sample=j(path('roof-registration-controls')/'irvine-ground-control.json')
    ground={}
    for name,a in sample['samples'].items():
        loc=(np.array(a['utm18_m'])-origin)@M.T
        ground[name]=dict(local_xy_m=loc.round(4).tolist(),inside_56m_trial=bool(np.max(abs(loc))<28),
              elevation_navd88_m=round(a['median_navd88_m'],4),above_model_datum_m=round(a['median_navd88_m']-REFERENCE,4))
    return poly,regions,dict(origin_utm18_m=origin.tolist(),local_to_utm18=M.tolist(),zero_navd88_m=REFERENCE,
        city_area_m2=round(float(poly.area),4),provisional_top_m=round(fit['highest_central_observed_m_navd88']-REFERENCE,3),
        pavement_samples=ground)
def stats(m,xy,z):
    a=heights(m,xy)
    assert np.isfinite(a).all()
    d=a-z;u=abs(d)
    return dict(probes=len(z),absolute_p50_p90_p95_p99_m=np.quantile(u,[.5,.9,.95,.99]).round(5).tolist(),
         within_05m=int((u<=.5).sum()),over_2m=int((u>2).sum()),below_by_2m=int((d< -2).sum()),max_m=round(float(u.max()),5),
         max_local_xy_m=xy[u.argmax()].round(4).tolist(),signed_mean_m=round(float(d.mean()),5))
def entrances(m,poly):
    a=np.asarray(poly.exterior.coords)
    items={}
    for i,label in [(19,'SE'),(3,'NW'),(7,'west'),(27,'NE'),(0,'north')]:
        move,w=frame(a[i:i+2])
        x,z=np.meshgrid(np.linspace(-.81,.81,32),np.linspace(.315,2.755,45))
        n=move([0,1,0])-move([0,0,0])
        _,y,_=shoot(m,move(np.stack([x,x*0-.673,z],2)),n)
        xx,yy=np.meshgrid(np.linspace(-.853,.853,33),np.linspace(-.626,-.222,25))
        # From below the lintel. A top-down shot from above the roof would
        # report a correctly projecting architrave as a blocked walking path.
        _,g,_=shoot(m,move(np.stack([xx,yy,xx*0+.55],2)),[0,0,-1])
        handles=(abs(y-.485)<.00006)&(abs(abs(x.ravel())-.197)<.032)&(z.ravel()>.897)&(z.ravel()<1.374)
        # Verify that the expected leaf is also present under each handle.
        _,d,_=shoot(m,move(np.stack([x,x*0-.121,z],2)),n)
        _,s,_=shoot(m,move(np.stack([xx,xx*0-.626,xx*0+np.linspace(.02,.293,len(xx))[:,None]],2)),n)
        items[label]=dict(front_hits=[int(((abs(y-.61)<.086)|handles).sum()),len(y)],handles=int(handles.sum()),
              door_backed=[int(((d>=.002)&(d<=.122)).sum()),len(d)],low_clearance=[int((s>=.507).sum()),len(s)],
              level_lot=[int((abs(g-.55)<.0001).sum()),len(g)],
               outer_wall_xy=move([0,0,0])[:2].round(4).tolist())
    return items
def main(old,new,root,out):
    poly,regions,site=field(root)
    result=dict(site=site,scope='The flat site is nominal. No door sill is surveyed. Envelope and fitted surfaces are existing model inputs, not a new field or holdout test.')
    for tag,R in [('baseline',old),('candidate',new)]:
        result[tag]=checks(R,K,tag=='candidate')
        for l,r in enumerate(result[tag]):
            m=fbx(R,K,l)[1]
            r['regions']={k:stats(m,xy,z)for k,(xy,z)in regions.items()}
            print(tag,l,r['regions']['envelope_25cm']['absolute_p50_p90_p95_p99_m'],
                [v['absolute_p50_p90_p95_p99_m'][0]for v in list(r['regions'].values())[1:]],flush=True)
            if tag=='candidate':r['openings']=entrances(m,poly)
    save(out,result)
    for l,r in enumerate(result['candidate']):
        assert not r['clusters_clear_of_structure'] and not r['overlap']['centers_exposed']
        assert not any(r['body_topology'].values())
        assert np.allclose(r['base_and_summit_m'],[-.05,62.28],rtol=0,atol=.00004) and r['tris']==[16640,9032,500][l]
        assert r['windows']==339 and r['backing']['groups']==75
        assert r['backing']['within_51mm']==r['backing']['samples'] and not r['backing']['fully_obscured']
        for x in r['win_uv']+r['body_uv']:assert not(x['small'] or x['intersections'])
        for _,a in r['openings'].items():
            for k in ['front_hits','door_backed','level_lot','low_clearance']:assert a[k][0]==a[k][1],(l,k,a)
        for k,v in r['regions'].items():
            med=v['absolute_p50_p90_p95_p99_m'][0]
            assert med<(.2 if k=='envelope_25cm' else .075), (l,k,med)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
