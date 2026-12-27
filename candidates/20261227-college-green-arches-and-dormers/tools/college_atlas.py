"""Bake the College Green elevation, twin wings and dormers from the same corrected middle tier."""
from morningside_transfer import apply
from mid_surface import *
from panelatlas import Tiles
from types import SimpleNamespace
K='Penn/CollegeHall'
class College(Transfer):
    def customatlas(self):
        body=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key in ('lamp','door','post','steps'):return 3.25
            if c.key=='wall' and c.norm[1]<-.95 and c.t[:,:,1].min()<-19.:return 2.27
            if c.key=='gable':return 1.99
            if c.key in ('wall','tower','ridge','slate'):return 1.56
            if c.key=='site' and c.norm[2]<-.99:return .12
            if c.key in ('beds','site','cap'):return .63
            return .94
        t=Tiles([body],self.s,self.pad,4,density)
        return t.q,t.stat
    def project(self):
        p,n=self.pos,self.normal
        portal=(self.part=='wall')&(n[:,1]<-.99)&(p[:,1]<-19.)&(abs(p[:,0])<2.36)&(p[:,2]>5.9)&(p[:,2]<10.52)
        self.trace(portal,p[portal],n[portal],1.12,1.24,.035,4)
        for key,h,r in [('site',.021,.051),('wall',.454,.624),('gable',.441,.958),('tower',.12,.326),
             ('slate',.25,.425),('belt',.65,1.24),('cap',.06,.135),('lip',.16,.35),('ridge',.419,.873),
             ('post',.246,.551),('steps',.206,.46),('beds',.041,.096),('door',.072,.15)]:
            s=self.part==key
            self.trace(s,p[s],n[s],h,r,.033,2)
        super().project()
    def touch(self,role,v):
        if role=='Normal':
            v[~np.isin(self.part,['wall','cap','site','door']),:3]=[128,128,255]
        if role=='BaseColor':
            lamps=(self.part=='lamp')
            v[lamps,:3]=[50,51,49]
            v[lamps&(self.pos[:,2]>2.93)&(self.pos[:,2]<3.36),:3]=[153,170,165]
            sel=np.isin(self.part,['gable','wall','belt','tower','post','door','steps'])
            p=blend3(self.mid.tri[self.idx[sel]],self.b[sel]);f=self.mid.n[self.idx[sel]]
            x=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y=np.cross(f,x)
            shade=np.zeros(len(p))
            for a in np.arange(10)*2*np.pi/10:
                ray=unit(.53*f+np.cos(a)*x+np.sin(a)*y)
                h,d,_=self.mid.cast(p+.003*f,ray)
                shade+=np.maximum(0.,1.-d/.40)
            v[sel,:3]=encode(v[sel,:3]*(1-shade/26)[:,None])

if __name__=='__main__':
    root,geo,dest,edits=map(Path,sys.argv[1:5])
    apply(College,K,root,geo,edits,dest,1024,6,win=1)
