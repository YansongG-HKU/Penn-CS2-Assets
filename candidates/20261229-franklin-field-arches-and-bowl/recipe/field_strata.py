"""Compare the visible pitch, the track skin and the underside from both sides. Respect the first 50% alpha boundary."""
from geo import *
from stadium_fit import opaque,texture_a
from grade_witness import xy
K='Penn/FranklinField'
def scan(d):
    p=xy(-108,100,-66,70,49.,n=1040,m=680)
    h=np.broadcast_to([0.,0.,1.],p.shape)
    data=[];pairs=[];seen=[]
    for l in range(3):
        a=readmesh(d,K,l)
        tex=texture_a(d,K,l)
        f,w=opaque(a,tex,p,-h,60.,side=False);top=49.-w
        f2,h2=opaque(a,tex,p-51.*h,h,60.,side=False);bot=h2-2.
        good=(f>=0)&(f2>=0)
        isfield=good&(abs(top-.013)<.00005)
        v=np.c_[p[:,0],p[:,1],np.full(len(p),.5)]
        k,t=opaque(a,tex,v,-h,60.,side=False)
        small=.5-t
        layers=[]
        for at in [-.017,.013,-.127]:
            hit=good&(abs(bot-at)<.00005)
            q=top[hit]
            accum=Counter(q.round(4).tolist())
            layers.append(dict(first_from_below=at,area=round(float(hit.sum())*.04,3),
                top_heights_m=accum.most_common(5),skin_013=int(sum(hit&isfield)),surface_013_under_50cm=int(sum(hit&(abs(small-.013)<.00004))),
                upward=int(((a.n[f2[hit],2])>.5).sum())))
        reads=Counter(top[good].round(4).tolist())
        data.append(dict(ceiling_top=reads.most_common(5),visible_013_m2=int(sum(isfield))*.04,total=len(p),layers=layers))
        seen.append((top,bot,good,isfield,small,k))
    for i,tier in [(0,1),(1,2),(0,2)]:
        top,bot,g,s,w,k=seen[i];T,B,G,S,W,K0=seen[tier]
        same=g&G
        mask=same&(abs(bot+.017)<.00005)&(abs(B-.013)<.00005)
        old=mask&s
        field=mask&(abs(top)<=.05001)&(abs(T)<=.05001)
        difference=T[field]-top[field]
        assert not len(difference)or abs(difference).max()<.03005,(i,tier,abs(difference).max())
        pairs.append(dict(pair=[i,tier],moved_underside_30mm=int(mask.sum()),old_013=int(old.sum()),remain_at_013=int((old&S).sum()),joint_top_5cm=int(field.sum()),
            joint_field_limit_mm=(round(float(max(abs(difference))*1000.),5)if len(difference)else None),
            above_5cm=int((abs(difference)>.05).sum()),visible_band_pairs=Counter('%.3f|%.3f'%(a,b)for a,b in zip(top[field],T[field])).most_common(9),
            changes=int((old&~S).sum()),over_25mm=int(((abs(top[mask]-T[mask])>.025)).sum()),
            common_field_m2=round(.04*float(np.sum(s&S)),4),departed_m2=round(.04*float(np.sum(s&~S)),4),entered_m2=round(.04*float(np.sum(~s&S)),4),
            change_under_50cm=int((abs(w[mask]-W[mask])>.02501).sum())))
    return dict(files=j(d/'index.json')[K]['final'],rectangle_m=[-108,100,-66,70],spacing_m=.20,levels=data,comparison=pairs)
if __name__=='__main__':
    res=scan(P(sys.argv[1]));savej(sys.argv[2],res)
    for L in res['levels']:print(L['visible_013_m2'],L['ceiling_top'],L['layers'][0])
    for q in res['comparison']:print(q)
