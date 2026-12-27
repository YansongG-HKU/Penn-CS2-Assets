"""Quadrangle distant surfaces in local metres with real mid-tier albedo and room masks.
Do not add internal walls or opaque window faces. Only project trim in front of glazing."""
from morningside_transfer import apply
from mid_surface import *
from panelatlas import Tiles
from types import SimpleNamespace
import sys,re,traceback
class Special(Transfer):
    clip=True
    def customatlas(self):
        body=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            return dict(ground=.48,main=.95,course=1.37,roof=1.85,rake=1.14,
                       dormer=1.55,chimney=1.61,portal=2.82,step=1.92,sash=3.85,tower=1.85,arcade=2.5,hood=6.0).get(c.key,1.)
        t=Tiles([body],self.s,self.pad,4,density)
        return t.q,t.stat
    def project(self):
        p,n=self.pos,self.normal
        self.alpha=np.ones(len(p),bool);self.coverage=np.ones(len(p))
        for tag in ('ground','main','course','roof','rake','dormer','chimney','portal','step','tower','arcade'):
            a=self.part==tag
            self.trace(a,p[a],n[a],.003,.007,.98,2)
        X,Y=self.body.tri[self.names=='main'].max((0,1))[:2]
        mc='QuadMcClelland'in self.key
        for tag in ('sash','hood'):
            a=self.part==tag;pos=p[a]
            f=np.rint(n[a])
            grad=np.linalg.solve(self.body.uv[:,1:]-self.body.uv[:,:1],self.body.tri[:,1:]-self.body.tri[:,:1])[self.f[a]]/self.s
            def trace_detail(q):
                i,d,w=self.mid.cast(q+f*.45,-f)
                # Distance relative to each datum. Glass at +18 mm.
                plane=np.where(abs(f[:,0])>.5,X,Y) if tag=='sash'else Y-.158
                delta=(q*f).sum(1)+.45-d-plane
                ok=(i>=0)&(delta>.019)&(delta<.31)&((self.mid.n[i]*f).sum(1)>.001)
                if tag=='sash':
                    ok&=~((f[:,1]<-.5)&(abs(q[:,0])<np.where(q[:,2]>3.897,1.91,1.507))&(q[:,2]<4.21)&(q[:,2]>.59))
                    if not mc:
                        ok&=~((q[:,0]<-X+2.6)&(q[:,1]<-Y+2.6))

                else:
                    ok&=(q[:,2]<(13.5 if mc else 16.9))|(delta>.059)
                    ok&=abs(self.mid.n[i,2])<.01
                return i,ok,w
            i,m,w=trace_detail(pos);hits=m.astype('f8')
            ns=3
            for du,dv in [(x/ns,y/ns)for x in range(-1,2)for y in range(-1,2)if x or y]:
                ii,good,ww=trace_detail(pos+grad[:,0]*du+grad[:,1]*dv)
                choose=(~m)&good
                i[choose]=ii[choose];w[choose]=ww[choose];m|=good;hits+=good
            self.coverage[a]=np.minimum(1.,(hits/ns**2)**.63)
            self.alpha[a]=m
            live=np.flatnonzero(a)[m]
            self.idx[live]=i[m];self.b[live]=w[m];self.priority[live]=3
            self.cfg['cut_'+tag]=dict(opaque=int(np.sum(self.coverage[a]>.5)),texels=len(m))
        super().project()
        self.shade=np.ones(len(p))
        a=self.alpha & (n[:,2]>-.8)
        t=blend3(self.mid.tri[self.idx[a]],self.b[a]);f=self.mid.n[self.idx[a]]
        x=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y=np.cross(f,x)
        for r in np.arange(8)*np.pi/4:
            i,d,b=self.mid.cast(t+.003*f,unit(.59*f+np.cos(r)*x+np.sin(r)*y))
            self.shade[a]-=np.maximum(0.,1.-d/.47)/23.
        from scipy.spatial import cKDTree
        self.fill=[]
        for tag in ('sash','hood'):
            sel=self.part==tag
            for axis in range(2):
                for sign in [-1,1]:
                    u=sel&(self.normal[:,axis]*sign>.5)
                    live=np.flatnonzero(u&self.alpha);miss=np.flatnonzero(u&~self.alpha)
                    if not len(live) or not len(miss):continue
                    k=cKDTree(self.pos[live]).query(self.pos[miss])[1]
                    self.fill.append((miss,live[k]))
    def touch(self,role,vals):
        if role=='BaseColor':
            vals[:,3]=np.rint(255*self.coverage)
            vals[:,:3]=encode(vals[:,:3]*self.shade[:,None])
            for s,k in self.fill:vals[s,:3]=vals[k,:3]
        if role=='Normal':
            # Preserve the sampled normal field on solid roofs and brick.
            # Quantize minute distant variation, discard false relief on
            # cards and use the actual silhouette of the exterior frame.
            vals[:,:2]=(128+np.rint((vals[:,:2].astype(float)-128)/6)*6).clip(0,255)
            vals[:,2]=np.rint(vals[:,2].astype(float)/3).clip(43,85)*3
            vals[np.isin(self.part,['sash','hood']),:3]=[128,128,255]
if __name__=='__main__':
    root,geo,dest=map(Path,sys.argv[1:4])
    for k in sorted(j(root/'index.json')):
        if not re.search(sys.argv[4],k):continue
        print('MODEL',k,flush=True)
        try:apply(Special,k,root,geo,None,dest,1024,4,win=1)
        except Exception as e:print('ERROR',k,str(e)[:180],flush=True);traceback.print_exc()
