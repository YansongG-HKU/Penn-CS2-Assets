"""Eight alpha-tested charts, sampled only from actual middle-tier trim."""
from memorial_atlas import *
from scipy.spatial import cKDTree
class Windows(Close):
    sash_weight=3.85
    def customatlas(self):
        # No chart reuse across triangles. Allocate physical texels to the 30 cm deep crown rows.
        model=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key.startswith('sash'):return self.sash_weight
            if c.key.startswith('row'):return 2.56
            if c.key.startswith('onion'):return .69
            if c.key=='paving':return .58
            return 1.14 if c.key=='gate' else 1.
        t=Tiles([model],self.s,5,7,density)
        # Keep continuous coordinates on each connected flat face even
        # if the generic density guard detached a slender arch triangle.
        q=t.q.copy()
        m=self.body;tri=m.tri
        changed=[]
        for ch in t.charts:
            if ch.key!='gate' or len(ch.sel)<2:continue
            first=ch.start+ch.sel[0];n=m.n[first]
            ids=np.where((self.names=='gate')&(m.n@n>.9999999)&(abs((tri[:,0]-tri[first,0])@n)<.00001))[0]
            extra=np.setdiff1d(ids,ch.start+ch.sel)
            if not len(extra):continue
            V=ch.coord
            ch.coord=(tri[ids]-ch.origin)@ch.axis.T
            assert np.min(ch.coord)>-1.e-5 and np.max(ch.coord-ch.size)<1.e-5
            q[ids]=ch.q(self.s).astype('f4').astype('f8')
            ch.coord=V;changed+=extra.tolist()
        faces=sorted(set(changed))
        t.stat['continuous_gate_faces']=faces
        for label,Q in [('actual',q),('half',q.astype('f2').astype('f8'))]:
            info=measure(Q)
            assert not info['small'] and not info['intersections'],(label,info,faces)
            c=np.bincount((texels(Q,1024)+1).ravel(),minlength=len(Q)+1)[1:]
            assert c.min()>1,(label,np.flatnonzero(c<2),faces)
            t.stat[label]=info
            t.stat['gate_texels_'+label]=c[faces].tolist()
        return q,t.stat

    def project(self):
        super().project()
        self.sash=np.char.startswith(self.part,'sash')
        self.bleed=[]
        for label in sorted(set(self.part[self.sash])):
            a=self.part==label;ix=np.flatnonzero(a)
            pos=self.pos[a];n=self.normal[a]
            # Determine the backing afresh for each wall plane.
            plane=np.sign(pos[:,1])*(np.abs(pos[:,1])-.064)
            if abs(plane[0]-10.321)<.001:plane.fill(10.36)
            grad=np.linalg.solve(self.body.uv[:,1:]-self.body.uv[:,:1],self.body.tri[:,1:]-self.body.tri[:,:1])[self.f[a]]/self.s
            def sample(q):
                i,d,w=self.mid.cast(q+n*.32,-n)
                delta=(q[:,1]-plane)*n[:,1]+.32-d
                valid=(i>=0)&(delta>.019)&(delta<.32)&(self.mid.n[i,1]*n[:,1]>.04)
                return i,w,valid
            i,b,ok=sample(pos)
            score=ok.astype('f8')
            for du in (-1,0,1):
                for dv in (-1,0,1):
                    if not(du or dv):continue
                    ii,bb,hit=sample(pos+(du*grad[:,0]+dv*grad[:,1])/3)
                    change=hit&~ok;i[change]=ii[change];b[change]=bb[change]
                    score+=hit;ok|=hit
            self.idx[ix[ok]]=i[ok];self.b[ix[ok]]=b[ok]
            self.alpha[a]=255*(score/9.)**.64
            live=ix[ok];empty=ix[~ok];assert len(live)
            near=cKDTree(pos[ok]).query(pos[~ok])[1]
            self.bleed.append((empty,live[near]))
            self.cfg[label]=dict(pixels=len(ix),samples=int(score.sum()),solid=int(sum(self.alpha[ix]>127.5)))
    def touch(self,role,vals):
        super().touch(role,vals)
        if role=='BaseColor':
            vals[self.sash,3]=np.rint(self.alpha[self.sash]).astype('u1')
            for miss,live in self.bleed:vals[miss,:3]=vals[live,:3]
        elif role=='Normal':vals[self.sash,:3]=[128,128,255]
if __name__=='__main__':
    root,geo,ed,out=map(Path,sys.argv[1:5])
    if len(sys.argv)>5:Windows.sash_weight=float(sys.argv[5])
    apply(Windows,K,root,geo,ed,out,1024,5,None)
