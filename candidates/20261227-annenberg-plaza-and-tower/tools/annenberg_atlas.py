"""Project all five body maps, including separate roof seats and a shallow glazed lobby."""
from morningside_transfer import apply
from mid_surface import *
from panelatlas import Tiles
from types import SimpleNamespace
K='Penn/AnnenbergCenter'
class Annenberg(Transfer):
    def customatlas(self):
        body=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key in ('frame','jamb','tower'):return 1.78
            if c.key in ('wing','canopy','tread','ramp'):return 1.47
            if c.key=='site' and c.norm[2]<-.99:return .14
            if c.key in ('site','deck'):return .67
            return .82
        t=Tiles([body],self.s,self.pad,4,density)
        return t.q,t.stat
    def project(self):
        p,n=self.pos,self.normal
        for key,h,r in [('site',.019,.035),('base',.054,.123),('wing',.334,.488),('tower',.36,.45),('belt',.061,.132),
           ('deck',.186,.25),('canopy',.066,.125),('crown',.123,.274),('frame',.012,.05),('jamb',.02,.05),
           ('soffit',.016,.03),('tread',.042,.09),('ramp',.017,.05),('curb',.011,.02),('lawn',.013,.026),('seat',.013,.042)]:
            s=self.part==key
            self.trace(s,p[s],n[s],h,r,.035,2)
        super().project()
    def touch(self,role,v):
        if role=='Normal':
            v[~np.isin(self.part,['wing','deck','base','crown','site']),:3]=[128,128,255]
        if role=='BaseColor':
            sel=np.isin(self.part,['wing','tower','belt','canopy','base','frame','deck'])
            p=blend3(self.mid.tri[self.idx[sel]],self.b[sel]);f=self.mid.n[self.idx[sel]]
            x=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y=np.cross(f,x)
            shade=np.zeros(len(p))
            for a in np.arange(8)*2*np.pi/8:
                ray=unit(.53*f+np.cos(a)*x+np.sin(a)*y)
                h,d,_=self.mid.cast(p+.003*f,ray)
                shade+=np.maximum(0.,1.-d/.34)
            v[sel,:3]=encode(v[sel,:3]*(1-shade/22)[:,None])

if __name__=='__main__':
    root,geo,dest,edits=map(Path,sys.argv[1:5])
    apply(Annenberg,K,root,geo,edits,dest,1024,6,win=1)
