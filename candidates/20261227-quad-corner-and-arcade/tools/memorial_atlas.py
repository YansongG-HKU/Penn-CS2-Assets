"""Reproject a compact tower with six masked crown rows. Preserve separated window traces."""
from morningside_transfer import apply
from mid_surface import *
from memorial_shell import K
from panelatlas import Tiles
from types import SimpleNamespace
from components import components
class Close(Transfer):
    clip=True
    def customatlas(self):
        # No chart reuse across triangles. Allocate physical texels to the 30 cm deep crown rows.
        model=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key.startswith('row'):return 2.56
            if c.key.startswith('onion'):return .69
            if c.key=='paving':return .58
            return 1.14 if c.key=='gate' else 1.
        t=Tiles([model],self.s,5,7,density)
        # The automatic density guard detached five small triangles crossing
        # the ashlar bands. Their neighbouring charts already contain all the
        # same vertices. Restore the continuous mapping at both arch mouths.
        q=t.q.copy()
        faces=[20,75,66,112,115]
        m=self.body;tri=m.tri
        def pt(v):return tuple(v.round(4))
        for f in faces:
            assert self.names[f]=='gate' and abs(m.n[f,1])>.9999
            group=(self.names=='gate')&(m.n@m.n[f]>.999999)&(abs((tri[:,0]-tri[f,0])@m.n[f])<.00004)
            table={pt(v):q[i,k]for i in np.where(group)[0]if i not in faces for k,v in enumerate(tri[i])}
            for k,v in enumerate(tri[f]):q[f,k]=table[pt(v)]
        t.stat['continuous_gate_faces']=faces
        for label,Q in [('actual',q),('half',q.astype('f2').astype('f8'))]:
            info=measure(Q)
            assert not info['small'] and not info['intersections']
            c=np.bincount((texels(Q,1024)+1).ravel(),minlength=len(Q)+1)[1:]
            assert c.min()>1
            t.stat[label]=info
            t.stat['gate_texels_'+label]=c[faces].tolist()
        return q,t.stat
    def project(self):
        named=self.part
        P=self.pos;N=self.normal
        self.rows=np.char.startswith(named,'row')
        self.round=np.char.startswith(named,'onion')
        self.cut=np.zeros(len(P),bool)
        self.alpha=np.full(len(P),255.,float)
        self.patina=np.zeros(len(P),bool)
        intervals=[]
        # Read independent measured front and rear spans from the reimported middle level.
        for g in components(self.mid.p,self.mid.t,1.e-4):
            t=self.mid.tri[g];lo,hi=t.min((0,1)),t.max((0,1))
            if len(g)==12 and min(abs(lo[2]-26.5),abs(lo[2]-30.5))<.0001 and np.allclose(hi-lo,[.5,.30,.80],atol=.0001):
                intervals.append((lo,hi))
        assert len(intervals)==40,len(intervals)
        self.cfg['merlons']=len(intervals)
        for name in np.unique(named[self.rows]):
            mask=named==name;p=P[mask];a,b=p.min(0),p.max(0)
            live=np.zeros(len(p),bool);nrows=0;dist=np.full(len(p),-100.,float)
            for aa,bb in intervals:
                if max(abs((a+b-aa-bb)[1:]))<.1 and bb[0]>=a[0] and aa[0]<=b[0]:
                    live|=(p[:,0]>=aa[0]-.001)&(p[:,0]<=bb[0]+.001)
                    dist=np.maximum(dist,np.minimum(p[:,0]-aa[0],bb[0]-p[:,0]))
                    nrows+=1
            assert nrows in (6,8),(name,a,b,nrows)
            self.cut[mask]=~live
            self.alpha[mask]=np.clip(127.5+dist*2530,0,255)
        for h,(x,y,r,z) in enumerate([(-7.2,-4.6,2.7,26.9),(0.,-5.2,3.6,30.9),(7.2,-4.6,2.7,26.9)]):
            name='onion'+str(h)
            ix=np.where((self.names==name)&(self.body.n[:,2]>-.95))[0]
            t=self.body.tri[ix]
            radial=unit(t[:,:,:2]-[x,y])
            dz=np.interp(t[:,:,2],[z-.4,z+.55*r,z+1.1*r,z+2*r,z+2.3*r,z+2.9*r],[-.36,-.045,.47,.67,.22,.08])
            normals=unit(np.concatenate([radial*np.sqrt(1-dz*dz)[:,:,None],dz[:,:,None]],axis=2))
            bad=(normals*self.body.n[ix,None,:]).sum(2)<.04
            normals[bad]=self.smooth[ix][bad]
            self.smooth[ix]=normals
            sel=(named==name)&(N[:,2]>-.95)
            p=P[sel];radial=unit(p[:,:2]-[x,y])
            direction=np.column_stack([radial,np.zeros(len(p))])
            self.trace(sel,p,direction,.874,1.62,.02,2)
            self.patina[sel]=p[:,2]>=z
        for label in ['paving','roof','cap0','cap1','cap2']:
            sel=named==label
            self.trace(sel,P[sel],N[sel],.039,.121,.26,1)
        # Take the uppermost surface of both real sloping edge bands. A perpendicular
        # short ray would bake just an isolated cross section of their intersection.
        side=(named=='roof')&(abs(P[:,0])>10.65)&(N[:,2]>.3)
        self.trace(side,P[side],np.array([0.,0.,1.]),.36,.655,.15,3)
        sel=(named=='gate')&(abs(N[:,0])>.97)&(abs(P[:,0])<2.106)
        self.trace(sel,P[sel],N[sel],.11,.22,.9,2)
        super().project()
    def touch(self,role,vals):
        rows=self.rows;cap=np.char.startswith(self.part,'cap')
        if role=='BaseColor':
            vals[:,3]=255
            vals[rows,3]=np.rint(self.alpha[rows]).astype('u1')
            vals[rows&(abs(self.normal[:,0])>.9),3]=255
            # Constant fallback swatches taken from existing material medians. No external textures.
            vals[rows,:3]=[171,162,141]
            bad=(vals[:,1]<vals[:,0]+8)|(vals[:,1]<47)|(vals[:,1]>134)
            vals[self.patina&bad,:3]=[45,88,71]
            vals[self.round&~self.patina,:3]=[89,44,36]
            vals[cap&(vals[:,0]<110),:3]=[164,155,137]
            for i,x in enumerate((-7.2,0.,7.2)):
                a=self.pos
                top=(self.part=='cap'+str(i))&(self.normal[:,2]>.9)
                base=top&(abs(a[:,0]-x)<(4 if i==1 else 2.8))&(a[:,1]<.2)&(a[:,1]>(-10.6 if i==1 else -9.4))
                vals[base,:3]=[90,45,35]
            # A real cornice has been restored over the through path. Keep it clean at walking height.
            vals[(self.part=="lintel")&(vals[:,0]<118),:3]=[166,158,139]
        elif role=='Normal':
            vals[rows|self.round|cap,:3]=[128,128,255]
            bad=vals[:,2]<127;vals[bad,:3]=[128,128,255]
        elif role=='Emissive':
            assert not np.any(vals[:,:3])
        elif role=='ControlMask':
            vals[rows|cap]=[255,0,0,255]
        elif role=='MaskMap':
            vals[rows|cap]=[0,0,0,51]
if __name__=='__main__':apply(Close,K,*map(Path,sys.argv[1:5]),*map(int,sys.argv[5:]))
