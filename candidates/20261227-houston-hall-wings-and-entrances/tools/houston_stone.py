"""Penn Commons panelled wooden leaves. Independent UV tiles for the two existing panel arrangements."""
from guard8 import *
from houston_detail import K
from scipy.ndimage import maximum_filter
from PIL import ImageDraw
from surface import tangent_data,tangent_basis,field,ids_array,normals,replace
import shutil
def masks(W,H):
    im=Image.new('L',(4*W,4*H));d=ImageDraw.Draw(im)
    for i in range(2):
        for j in range(3):
            x=(.5*i+.0875)*4*W;y=(.0625+.293*j)*4*H
            d.rectangle([x,y,x+4*W*.325,y+4*H*.168],fill=153,outline=42,width=5)
            d.rectangle([x+8,y+8,x+4*W*.325-8,y+4*H*.168-8],outline=41,width=7)
    d.line([(2*W,0),(2*W,4*H)],fill=252,width=15)
    return np.asarray(im.resize((W,H),Image.Resampling.LANCZOS)).astype('f8')/255.
def stamp(root,guard,detail,out):
    S=4096
    dst=out/'edits'/K;dst.mkdir(parents=True)
    for f in (detail/'edits'/K).glob('*_*.fbx'):
        if f.name.endswith(('_Gls.fbx','_Win.fbx')):shutil.copyfile(f,dst/f.name)
    body=guard/'edits'/K
    charts={};uv=[]
    for l in [0,1]:
        src,m=fbx(root,K,l);raw=body/src.name
        t,v=parse_fbx.parse(str(raw));g=node(t,'Objects/Geometry');q=map_uv(g)
        assert np.array_equal(ids_array(g),m.t)
        charts[l]=src,m,t,v,g,q;uv.append(q)
    Q=np.concatenate(uv)
    occ=footprint(np.concatenate([Q,Q.astype('f2')]),S,4,10)
    jobs={};book={}
    revisions={0:[],1:[]}
    for role,W,H,depth,sign,z0 in [('north',124,192,11.43,1,.36),('south',124,192,-9.7,-1,.9)]:
        pad=10
        du,dv=(W+pad*2)//4,(H+pad*2)//4
        free=~maximum_filter(occ,size=(dv,du),mode='constant',cval=True)
        assert free.any(),role
        X,Y=np.argwhere(free)[0][::-1]
        x0,y0=X-du//2,Y-dv//2
        assert not occ[y0:y0+dv,x0:x0+du].any()
        occ[y0:y0+dv,x0:x0+du]=True
        x,y=x0*4+pad,y0*4+pad
        book[role]=dict(x=int(x),y=int(y),W=W,H=H)
        for l,(src,m,t,v,g,q) in charts.items():
            P=m.tri
            front=(m.n[:,1]*sign>.999)&(abs(P[:,:,0]).max(1)<1.03)
            loc=(abs(P[:,:,1]-depth)<.00004).all(1)&front
            assert loc.sum()==2,(role,l,loc.sum())
            if not l:jobs[role]=(q[loc].mean(1),x,y,W,H,pad,masks(W,H))
            if not l:
                inside=front&(abs(P[:,:,1]-(depth+sign*.045))<.00004).all(1)
                assert inside.sum()==12,inside.sum()
                loc|=inside
            Z=P[loc][:,:,[0,2]]
            A=(Z*[-sign,1]+[1.,-z0])/[2.,3.2]
            assert A.min()>-.0001 and A.max()<1.0001
            q[loc]=(A*[W,H]+[x,y])/S
            revisions[l].extend(np.flatnonzero(loc))
    for l,(src,m,t,v,g,q) in charts.items():
        assert not unsafe(q).any()
        indexed(g,'LayerElementUV/UV','LayerElementUV/UVIndex',q)
        ii=revisions[l]
        b=tangent_basis(field(g,'Vertices',3)[ids_array(g)[ii]],q[ii],normals(g)[ii])
        for (name,data),a in zip(tangent_data(g),b):
            data[ii]=a
            replace(g,name,data)
        write(t,v,dst/src.name)
    for key in ROLES:
        f=body/(charts[0][0].stem+'_'+key+'.png')
        rgb=np.array(Image.open(f))
        for label,(pts,x,y,W,H,pad,mask)in jobs.items():
            bg=np.median(sample(rgb,pts,key),axis=0)
            color=np.broadcast_to(bg,(H,W,len(bg))).copy()
            if key=='BaseColor':
                part,trim=np.array([105,71,46]),np.array([46,32,20])
                color[:,:,:3]=part+(trim-part)*mask[:,:,None]
                if label in ('north','south'):
                    c=abs(np.arange(W)+.5-W/2.)/W
                    knobs=(c[None,:]>.035)&(c[None,:]<.059)&(np.abs(np.arange(H)[:,None]/H-.62)<.055)
                    color[knobs,:3]=[187,157,103]
            if key=='Normal':
                dy,dx=np.gradient(mask)
                color[:,:,:3]=encode(128+np.stack([dx,-dy,np.ones_like(dx)*2],2)/np.sqrt(4+dx[:,:,None]**2+dy[:,:,None]**2)*127)
            rgb[S-y-H-pad:S-y+pad,x-pad:x+W+pad]=np.pad(encode(color),((pad,pad),(pad,pad),(0,0)),mode='edge')
        (dst/f.name).write_bytes(encode_png(f.read_bytes(),rgb))
    save(out/'stone.json',book)
if __name__=='__main__':stamp(*map(Path,sys.argv[1:5]))
