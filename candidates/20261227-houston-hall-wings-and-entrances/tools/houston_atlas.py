"""Project the Penn Commons and Spruce Street facades separately onto the 500-triangle tier."""
from morningside_transfer import apply
from mid_surface import *
from panelatlas import Tiles
from types import SimpleNamespace
K='Penn/HoustonHall'
class Houston(Transfer):
    def customatlas(self):
        body=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key in ('door','lintel'):return 2.83
            if c.key in ('wall','gable','bay'):return 1.62
            if c.key in ('roof','crest','tread','plinth'):return 1.01
            if c.key=='site' and c.norm[2]<-.99:return .095
            if c.key=='site':return .58
            return .78
        t=Tiles([body],self.s,self.pad,4,density)
        return t.q,t.stat
    def project(self):
        p,n=self.pos,self.normal
        for name,h,reach in [('wall',.384,.53),('gable',.383,.65),('ridge',.126,.405),('bay',.345,.497),
            ('plinth',.136,.34),('door',.18,.57),('lintel',.064,.299),('cap',.065,.205),('site',.018,.035),
            ('edge',.01,.025),('green',.02,.06),('ramp',.022,.092),('tread',.052,.169),('crest',.106,.32),
            ('roof',.12,.92),('tip',.072,.21),('stack',.082,.292)]:
            u=(self.part==name)
            self.trace(u,p[u],n[u],h,reach,.035,2)
        super().project()
    def touch(self,role,v):
        if role=='Normal':
            v[np.isin(self.part,["crest","roof","tip","ramp","door","ridge","green","edge","tread"]),:3]=[128,128,255]
        if role=='BaseColor':
            sel=np.isin(self.part,["wall","gable","bay","plinth","door","cap","lintel","stack","tread"])
            p=blend3(self.mid.tri[self.idx[sel]],self.b[sel]);f=self.mid.n[self.idx[sel]]
            x=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y=np.cross(f,x)
            shade=np.zeros(len(p))
            for a in np.arange(8)*2*np.pi/8:
                ray=unit(.53*f+np.cos(a)*x+np.sin(a)*y)
                h,d,_=self.mid.cast(p+.003*f,ray)
                shade+=np.maximum(0.,1.-d/.29)
            v[sel,:3]=encode(v[sel,:3]*(1-shade/22)[:,None])

if __name__=='__main__':
    root,geo,dest,edits=map(Path,sys.argv[1:5])
    apply(Houston,K,root,geo,edits,dest,1024,6,win=1)
