from penn_detail import *
from cohen_shell import K,ENTRY,START,RUN,FLIGHT
from palette import sample
from PIL import Image
def entrance(root,l):
    f,m=fbx(root,K,l)
    x,y=np.meshgrid(np.r_[np.linspace(-1.69,-.18,32),np.linspace(.18,1.69,32)],np.arange(FLIGHT))
    levels=(y+1)*ENTRY/FLIGHT
    points=np.stack([x,START+RUN*(y+.5),levels+.095],-1)
    ids,d,w=shoot(m,points,[0,0,-1])
    close=abs(d-.095)<.00005
    land=np.linspace(-17.45,-16.62,55)
    x,y=np.meshgrid(np.linspace(-1.70,1.70,32),land)
    _,d,w=shoot(m,np.stack([x,y,x*0+ENTRY+.06],-1),[0,0,-1])
    at=abs(d-.06)<.00005
    x,z=np.meshgrid(np.linspace(-1.68,1.68,72),np.linspace(ENTRY+.03,5.63,84))
    p=np.stack([x,x*0-18.4,z],-1)
    _,r,w=shoot(m,p,[0,1,0])
    street=abs(r-1.885)<.125
    second=p.copy();second[:,:,1]=-17.395
    _,D,W=shoot(m,second,[0,1,0])
    door=abs(D-.88)<.125
    rail=(~street)&(abs(x.ravel())<=.038)&(z.ravel()<=ENTRY+1.)&(r<.905)
    out=dict(treads=[int(close.sum()),close.size],landing=[int(at.sum()),at.size],door=[int(door.sum()),door.size],street=int(street.sum()),rail_hits=int(rail.sum()))
    if l==2:
        path=f.with_name(f.stem+'_BaseColor.png')
        x,z=np.meshgrid(np.linspace(-1.28,1.28,71),np.linspace(6.59,6.84,10))
        p=np.stack([x,x*0-18.4,z],-1)
        a,b,w=shoot(m,p,[0,1,0])
        rgb=sample(np.asarray(Image.open(path)),m.sample(a,w),'BaseColor')[:,:3]
        out['above_arch_p01_rgb']=np.percentile(rgb,1,axis=0).round(1).tolist()
        out['dark_point_count']=int((rgb.max(1)<111).sum())
        I,D,W=shoot(m,points,[0,0,-1])
        tx=sample(np.asarray(Image.open(path)),m.sample(I,W),'BaseColor')[:,:3]
        out['step_rail_bleed']=int((tx.max(1)<95).sum())
    return out
def main(old,new,out):
    z={}
    for side,R in [('baseline',old),('candidate',new)]:
        a=checks(R,K,side=='candidate')
        for l,item in enumerate(a):
            item['entrance']=entrance(R,l)
            print(side,l,item['entrance'],item['backing'],item['overlap']['centers_exposed'],flush=True)
        z[side]=a
    save(out,z)
    for l,item in enumerate(z['candidate']):
        assert not item['clusters_clear_of_structure'] and not item['overlap']['centers_exposed']
        assert not any(item['body_topology'].values())
        for v in item['win_uv']+item['body_uv']:assert not(v['small'] or v['intersections'])
        a=item['entrance']
        for k in ['treads','door','landing']:assert a[k][0]==a[k][1]
        assert a['street']+a['rail_hits']==a['door'][1]
        assert not item['backing']['unbacked_visible'] and not item['backing']['fully_obscured']
        if l==2:assert not (a['dark_point_count'] or a['step_rail_bleed'])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
