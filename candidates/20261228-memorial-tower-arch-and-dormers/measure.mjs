// Local FBX measurements in metres. Inputs must match the recorded complete file hashes.
// Read-only. Run on the reference tree and the extracted trial tree.
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {inflateSync} from 'node:zlib'
const shaFile=d=>createHash('sha256').update(d).digest('hex')
const zblock=(d,n)=>new Uint8Array(inflateSync(d,{maxOutputLength:n}))
const loadData=file=>new Uint8Array(readFileSync(file))
const assert=(x,t="invalid FBX")=>{if(!x)throw Error(String(t))}
const root=process.argv.slice(2)
if(root.length!==3||!/^[a-zA-Z0-9_]+$/.test(root[2]))throw Error('node measure.mjs ORIGINAL_ROOT TRIAL_ROOT ASSET')
const report=JSON.parse(readFileSync(new URL('./evidence/'+root[2]+'.json',import.meta.url),'utf8'))
const u16=(d,i)=>d[i]|d[i+1]<<8
const u32=(d,i)=>(u16(d,i)|u16(d,i+2)<<16)>>>0
const str=(d,i,n)=>String.fromCharCode(...d.subarray(i,i+n))

function readFBX(d,fields=null){let outfields=[];
  assert(str(d,0,18)==="Kaydara FBX Binary","not an FBX")
  const version=u32(d,23),wide=version>=7500,nt=wide?25:13
  let view=new DataView(d.buffer,d.byteOffset,d.byteLength),pos=27
  function word(){let q=u32(d,pos);pos+=4;return q}
  function big(){let l=word();return wide?l+word()*4294967296:l}
  function advance(n){let h=pos;pos+=n;assert(pos<=d.length);return h}
  function prop(){
    const k=String.fromCharCode(d[pos++]);
    switch(k){
     case 'Y':return view.getInt16(advance(2),true)
     case 'I':return view.getInt32(advance(4),true)
     case 'F':return view.getFloat32(advance(4),true)
     case 'D':return view.getFloat64(advance(8),true)
     case 'C':return d[pos++]
     case 'L':return view.getBigInt64(advance(8),true).toString()
     case 'R':case 'S':{
      let n=word(),at=advance(n);return k==='S'&&n<64000?str(d,at,n):d.subarray(at,at+n)
     }
     default:{
       let width={f:4,i:4,d:8,l:8,b:1,c:1}[k];assert(width,'unsupported FBX type '+k)
       let n=word(),method=word(),size=word(),at=advance(size),data=d.subarray(at,at+size)
       assert(method===0||method===1)
       let r=method?(fields?fields.get(at):zblock(data,n*width)):data.slice()
       if(method)outfields.push({begin:at,end:at+size,bytes:r})
       assert(r.length===n*width)
       return new ({f:Float32Array,d:Float64Array,i:Int32Array,l:BigInt64Array,b:Uint8Array,c:Uint8Array}[k])(r.buffer)
     }
    }
  }
  function parse(depth){
    assert(depth<45)
    let begin=pos,end=big(),count=big(),bytes=big(),ln=d[pos++]
    if(!end)return
    assert(end<=d.length&&end>=begin+nt&&count<1500000)
    let name=str(d,advance(ln),ln),p=pos,props=[],nodes=[]
    for(let i=0;i<count;i++)props.push(prop())
    assert(pos===p+bytes,'property bytes')
    while(pos<end){let node=parse(depth+1);if(!node)break;nodes.push(node)}
    assert(pos===end,'node size')
    return {name,nodes,props,begin,end}
  }
  let nodes=[];while(pos+nt<=d.length){let x=parse(0);if(!x)break;nodes.push(x)}
  if(fields)assert(outfields.length===fields.size);return {version,nodes,outfields}
}
const node=(root,path)=>path.split('/').reduce((z,n)=>z?.nodes.find(t=>t.name===n),root)
const val=(root,path)=>node(root,path)?.props[0]
function readMesh(data,fields=null){
 const doc=readFBX(data,fields),ob=node(doc,'Objects'),G=ob.nodes.filter(q=>q.name==='Geometry'&&q.props[2]==='Mesh')
 assert(G.length>0,'no mesh')
 return G.map(g=>{
  let p=val(g,'Vertices'),t=val(g,'PolygonVertexIndex').slice()
  const spacing=3
  assert((t.length%3)===0&&p.length%3===0,'not a triangle mesh')
  for(let i=0;i<t.length;i++){
   assert((t[i]<0)===(i%3===2),'nontriangle')
   t[i]=t[i]<0?~t[i]:t[i];assert(t[i]*3<p.length)
  }
  let uv=node(g,'LayerElementUV'),coord=val(uv,'UV'),idx=val(uv,'UVIndex')
  assert(val(uv,'MappingInformationType')==='ByPolygonVertex'&&idx?.length===t.length,'UV domain')
  let q=new Float64Array(t.length*2);for(let i=0;i<idx.length;i++){q[2*i]=coord[2*idx[i]];q[2*i+1]=coord[2*idx[i]+1]}
  let m=ob.nodes.find(v=>v.name==='Model'&&v.props[2]==='Mesh')
  const props=x=>Object.fromEntries((node(x,'Properties70')?.nodes||[]).filter(n=>n.name==='P').map(v=>[v.props[0],v.props.slice(4)]))
  let tr=props(m),settings=props(node(doc,'GlobalSettings'))
  return {doc,g,p,t,q,tr,settings,idx}
 })
}

function limits(p,stride=3){
 let lo=new Array(stride).fill(Infinity),hi=new Array(stride).fill(-Infinity)
 for(let i=0;i<p.length;i++) {
   const j=i%stride,v=p[i];if(v<lo[j])lo[j]=v;if(v>hi[j])hi[j]=v
 }return [lo,hi]
}
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),plus=(a,b,s)=>a.map((v,i)=>v+b[i]*s)
const mul=(a,u)=>a.map(v=>v*u),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
const unit=a=>mul(a,1/Math.max(1e-30,Math.hypot(...a))),nd=(a,n=5)=>a.map(v=>+v.toFixed(n))
const idx3=(p,i)=>[p[3*i],p[3*i+1],p[3*i+2]]
const tableF=(input,step)=>Array.from({length:input.length/step},(_,i)=>Array.from(input.slice(i*step,i*step+step)))
function planes(m){
 if(m.faces)return m.faces
 let {p,t,q}=m
 let faces=[]
 for(let i=0;i<t.length;i+=3){
  let v=idx3(t,i/3),xyz=v.map(x=>idx3(p,x)),[a,b,c]=xyz,d=cross(sub(b,a),sub(c,a)),N=unit(d)
  faces.push({f:i/3,v,xyz,n:N,area:Math.hypot(...d)*.5,w:dot(N,a),uv:tableF(q.subarray(i*2,i*2+6),2)})
 }
 m.faces=faces;return faces
}
function aggregates(input,f,dec=4){
 let bins={}
 for(let el of input){let k=f(el),key=k instanceof Array?nd(k,dec).join(','):k;(bins[key]??=[]).push(el)}
 return Object.entries(bins).map(([k,arr])=>({k,arr,area:arr.reduce((s,w)=>s+w.area,0),count:arr.length,first:arr[0].f}))
}
function groupFaces(m,eps=.00005,byPosition=true){
 const mp=new Map,connections=[],parent=[]
 function root(i){let x=i;while(parent[x]!==x)x=parent[x];while(i!==x){let a=parent[i];parent[i]=x;i=a}return x}
 const data=planes(m)
 for(let {f,v,xyz}of data){
   parent[f]=f
   for(let i=0;i<3;i++){
    let k=byPosition?xyz[i].map(v=>Math.round(v/eps)).join(','):v[i]
    if(!mp.has(k))mp.set(k,f)
    else {let a=root(f),b=root(mp.get(k));if(a!==b)parent[Math.max(a,b)]=Math.min(a,b)}
   }
 }
 return aggregates(data,a=>root(a.f)).sort((a,b)=>a.first-b.first)
}
function bbox(group){return limits(group.arr.flatMap(f=>f.xyz.flat())).map(v=>nd(v,4))}

function quant(a,prob=[0,.05,.5,.95,1],dec=5){
 let p=Array.from(a).filter(x=>Number.isFinite(x)).sort((a,b)=>a-b)
 return p.length?nd(prob.map(x=>p[Math.min(p.length-1,Math.round((p.length-1)*x))]),dec):[]
}
function scene32(m,leaf=8){
 if(m.scene32)return m.scene32
 const all=planes(m),N=all.length
 if(!N)throw Error("empty mesh")
 const C=new Float64Array(N*3),T=new Float64Array(N*12)
 for(let [i,f]of all.entries()){
    let [a,b,c]=f.xyz
    for(let k=0;k<3;k++){
      C[3*i+k]=(a[k]+b[k]+c[k])/3
      T[12*i+k]=a[k];T[12*i+k+3]=b[k]-a[k];T[12*i+k+6]=c[k]-a[k];T[12*i+k+9]=f.n[k]
    }
 }
 let lo=new Float64Array(N*6),hi=new Float64Array(N*6)
 let perm=Int32Array.from({length:N},(_,i)=>i),bounds=new Int32Array(N*4),kids=new Int32Array(N*4)
 let serial=0
 function construct(a,b){
    let root=serial++,base=3*root
    let axis=0,max=-1
    for(let k=0;k<3;k++){
      let u=Infinity,v=-Infinity,m=Infinity,p=-Infinity
      for(let i=a;i<b;i++){
        let j=perm[i]*12+k,d=T[j],x=C[3*perm[i]+k]
        u=Math.min(d,d+T[j+3],d+T[j+6],u)
        v=Math.max(d,d+T[j+3],d+T[j+6],v)
        if(x<m)m=x;if(x>p)p=x
      }
      lo[base+k]=u-1e-8;hi[base+k]=v+1e-8
      if(p-m>max){axis=k;max=p-m}
    }
    bounds[root*2]=a;bounds[root*2+1]=b
    if(b-a>leaf&&max>1e-8){
       perm.subarray(a,b).sort((i,j)=>C[3*i+axis]-C[3*j+axis])
       const mid=(a+b)>>1
       kids[root*2]=construct(a,mid)
       kids[root*2+1]=construct(mid,b)
    }
    return root
 }
 construct(0,N)
 const stack=new Int32Array(64)
 function intersect(p,n,cap=Infinity,test=null,lb=0){
   const [x,y,z]=p,[dx,dy,dz]=n
   const X=dx?1/dx:1e30,Y=dy?1/dy:1e30,Z=dz?1/dz:1e30
   let end=1;stack[0]=0
   let d=cap,sel=-1,u=0,v=0
   while(end){
     let root=stack[--end],b=3*root
     let a=(lo[b]-x)*X,s=(hi[b]-x)*X,r=(lo[b+1]-y)*Y,h=(hi[b+1]-y)*Y,c=(lo[b+2]-z)*Z,j=(hi[b+2]-z)*Z
     let enter=Math.max(lb,Math.min(a,s),Math.min(r,h),Math.min(c,j))
     if(enter>Math.min(d,Math.max(a,s),Math.max(r,h),Math.max(c,j)))continue
     if(kids[root*2]){
        stack[end++]=kids[root*2];stack[end++]=kids[root*2+1];continue
     }
     const lim=bounds[2*root+1]
     for(let ii=bounds[2*root];ii<lim;ii++){
        let i=perm[ii],t=12*i
        let A=T[t+3],B=T[t+4],C=T[t+5],U=T[t+6],V=T[t+7],W=T[t+8]
        let e=dy*W-dz*V,f=dz*U-dx*W,g=dx*V-dy*U
        let det=A*e+B*f+C*g
        if(Math.abs(det)<1e-14)continue
        let px=x-T[t],py=y-T[t+1],pz=z-T[t+2]
        let aa=(px*e+py*f+pz*g)/det
        if(aa< -1e-9||aa>1+1e-9)continue
        let qx=py*C-pz*B,qy=pz*A-px*C,qz=px*B-py*A
        let bb=(dx*qx+dy*qy+dz*qz)/det
        if(bb< -1e-9||aa+bb>1+1e-9)continue
        let dd=(U*qx+V*qy+W*qz)/det
        if(dd>=lb&&dd<d&&(!test||test(all[i],aa,bb,dd))){
          d=dd;u=aa;v=bb;sel=i
        }
     }
   }
   return sel===-1?{i:-1,d:Infinity}:{i:sel,d,u,v,f:all[sel]}
 }
 function closest(p,n,cap=2.,angle=.85,eps=.00015){
   let best={i:-1,d:Infinity}
   for(let sign of [1,-1]){
      let h=intersect(plus(p,n,-eps*sign),mul(n,sign),cap+eps)
      if(h.i<0||dot(h.f.n,n)<=angle)continue
      let d=(h.d-eps)*sign;if(Math.abs(d)<Math.min(Math.abs(best.d),cap))best={...h,d}
   }
   return best
 }
 return m.scene32={intersect,closest}
}

function oriented33(m) {
 let [a,b]=limits(m.p),[A,B]=m.ref.bounds,pa=[0,1,2]
 let angles=m.tr['Lcl Rotation']||[0,0,0],units=m.settings.UnitScaleFactor[0]
 let S=m.tr['Lcl Scaling']||[1,1,1]
 assert(Math.abs(angles[1])+Math.abs(angles[2])<.00005&&Math.abs(angles[0]/90-Math.round(angles[0]/90))<.000005,'rotation')
 assert(S.every(r=>Math.abs(r*units/100-1)<1e-5)&&(!m.tr['Lcl Translation']||m.tr['Lcl Translation'].every(x=>Math.abs(x)<1e-5)),'scale or offset')
 assert([m.settings.UpAxis,m.settings.FrontAxis,m.settings.CoordAxis,m.settings.UpAxisSign,m.settings.FrontAxisSign,m.settings.CoordAxisSign].join(',')==='1,2,0,1,1,1','axis')
 let goal=([[0,1,2,1,1,1],[0,2,1,1,-1,1],[0,1,2,1,-1,-1],[0,2,1,1,1,-1]])[(Math.round(angles[0]/90)+5)%4]
 let best,score=Infinity,N=0;for(let p of [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]]){
   let o=p.indexOf(0),parity=p[(o+1)%3]===1?1:-1
   for(let x of [1,-1])for(let y of [1,-1]){
     let sign=[x,y,x*y*parity],err=Math.max(...pa.flatMap(i=>[Math.abs((sign[i]<0?-b[p[i]]:a[p[i]])-A[i]),Math.abs((sign[i]<0?-a[p[i]]:b[p[i]])-B[i])]))
     if(err<.00008)N++
     if(String([...p,...sign])===String(goal)){best={p,sign,err};score=err}
   }
 }
 assert(score<.00008,'axes '+m.f+' '+[a,b,A,B,score]);
 let {p,sign}=best
 let trans=a=>[sign[0]*a[p[0]],sign[1]*a[p[1]],sign[2]*a[p[2]]]
 best.N=N;best.tr=[m.tr['Lcl Rotation'],m.tr['Lcl Scaling'],m.settings.UnitScaleFactor]
 m.axis=best
 if(String(p)!=='0,1,2'||String(sign)!=='1,1,1'){
   let pos=new Float64Array(m.p.length)
   for(let j=0;j<pos.length;j+=3)pos.set(trans([m.p[j],m.p[j+1],m.p[j+2]]),j)
   m.raw=m.p;m.p=pos;delete m.faces
 }
 return m
}

function forward33(m,p){let a=m.axis;return [0,1,2].map(j=>p[a.p[j]]*a.sign[j])}

const ar=([a,b,c])=>(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
const rayBlend32=(p,u,v)=>p[0].map((t,j)=>t+u*(p[1][j]-t)+v*(p[2][j]-t))
function geoaudit33(m){
 let fs=planes(m),a=val(m.g,'LayerElementNormal/Normals'),b=val(m.g,'LayerElementNormal/NormalsIndex'),t=val(m.g,'LayerElementTangent/Tangents'),w=val(m.g,'LayerElementBinormal/Binormals')
 let areas=[],dnormal=[],used=new Set(),duplicates=0,edge=new Map(),edges=new Map(),z=0,flat=0,prec=[{zero:0,tiny:0,flips:0},{zero:0,tiny:0,flips:0}]
 let err=0,ndiff=0
 for(let g of fs){
  let id=g.xyz.map(p=>nd(p,6).join(',')).sort().join('~');if(used.has(id))duplicates++;used.add(id)
  areas.push(g.area)
  for(let k=0;k<3;k++){
    let j=g.f*3+k,n=idx3(a,b[j]);dnormal.push(dot(g.n,forward33(m,n)))
    if(t){
      let h=idx3(t,j),y=idx3(w,j)
      let max=Math.max(...[n,h,y].map(p=>Math.abs(Math.hypot(...p)-1)),Math.abs(dot(h,n)),Math.abs(dot(y,n)),Math.abs(dot(h,y)))
      err=Math.max(max,err);if(max>.001)ndiff++
    }
    let x=g.v[k],v=g.v[(k+1)%3],key=x<v?x+'/'+v:v+'/'+x
    if(!edge.has(key))edge.set(key,[])
    edge.get(key).push(x<v?1:-1)
    let c=nd(g.xyz[k],5).join(','),d=nd(g.xyz[(k+1)%3],5).join(','),key2=c<d?c+'/'+d:d+'/'+c
    if(!edges.has(key2))edges.set(key2,[])
    edges.get(key2).push(c<d?1:-1)
  }
  let s=ar(g.uv)
  ;[Math.fround,Math.f16round].forEach((fn,i)=>{let p=prec[i],x=ar(g.uv.map(q=>q.map(fn)));if(x===0)p.zero++;if(Math.abs(x)<=2e-9)p.tiny++;if(x*s<0)p.flips++})
 }
 let topo=d=>{let v=[...d.values()];return [d.size,v.filter(r=>r.length===1).length,v.filter(r=>r.length>2).length,v.filter(r=>r.length===2&&r[0]===r[1]).length]}
 assert(edge.size===val(m.g,'Edges').length)
 return {name:m.f,sha256:m.sha,bytes:m.bytes.length,version:m.doc.version,units_cm:m.settings.UnitScaleFactor[0],triangles:fs.length,vertices:m.p.length/3,bounds_m:limits(m.p).map(r=>nd(r,6)),area_m2:quant(areas,[0,.5,1],9),normal_dot:quant(dnormal,[0,.05,.5,1],6),duplicates,edges:topo(edge),geometric_edges:topo(edges),uv:prec,uv_sha256:shaFile(new Uint8Array(new Float32Array(m.q).buffer)),basis_1e3:ndiff,basis_max:+err.toFixed(8)}
}

function face33(m,f){
 let r=typeof f==='number'?planes(m)[f]:f,a=val(m.g,'LayerElementNormal/Normals'),b=val(m.g,'LayerElementNormal/NormalsIndex')
 return {xyz:r.xyz,uv:r.uv,v:r.v,nrm:[0,1,2].map(i=>forward33(m,idx3(a,b[r.f*3+i]))),orig:r.f}
}

function camera34({az=0,el=0,origin,w,h,W=460,H=310}){
 let a=az*Math.PI/180,e=el*Math.PI/180,view=[Math.sin(a)*Math.cos(e),-Math.cos(a)*Math.cos(e),Math.sin(e)],x=[Math.cos(a),Math.sin(a),0],y=cross(view,x)
 return {az,el,origin,w,h:h||w*H/W,W,H,x,y,view}
}
function raster34(m,camera,opt={}){
 let {W,H,origin,x,y,view,w,h}=camera,off=opt.off||[.421,.637],count=W*H,depth=opt.depth||new Float64Array(count).fill(-Infinity),ids=opt.ids||new Int32Array(count).fill(-1)
 let U=opt.uv&&new Float32Array(count),V=opt.uv&&new Float32Array(count),dir=opt.front?1:-1
 for(let f of planes(m)){
    if(opt.keep&&!opt.keep(f)||dir>0&&dot(f.n,view)<=1.e-9)continue
    let [p,q,r]=f.xyz,loc=sub(p,origin),e1=sub(q,p),e2=sub(r,p)
    let ox=(dot(loc,x)/w+.5)*W-off[0],oy=(dot(loc,y)/h+.5)*H-off[1],ax=dot(e1,x)*W/w,ay=dot(e1,y)*H/h,bx=dot(e2,x)*W/w,by=dot(e2,y)*H/h,det=ax*by-ay*bx
    if(Math.abs(det)<1.e-10)continue
    let z0=dot(loc,view),az=dot(e1,view),bz=dot(e2,view)
    let i0=Math.max(0,Math.ceil(ox+Math.min(0,ax,bx)-1.e-7)),i1=Math.min(W-1,Math.floor(ox+Math.max(0,ax,bx)+1.e-7)),j0=Math.max(0,Math.ceil(oy+Math.min(0,ay,by)-1.e-7)),j1=Math.min(H-1,Math.floor(oy+Math.max(0,ay,by)+1.e-7))
    let id=f.f,u0=f.uv[0][0],v0=f.uv[0][1],du=f.uv[1][0]-u0,dv=f.uv[1][1]-v0,eu=f.uv[2][0]-u0,ev=f.uv[2][1]-v0
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){
      let u=((i-ox)*by-(j-oy)*bx)/det,v=(ax*(j-oy)-ay*(i-ox))/det
      if(u< -1.e-8||v< -1.e-8||u+v>1.00000001)continue
      let z=z0+u*az+v*bz,k=i+W*j
      if(z<=depth[k])continue
      depth[k]=z;ids[k]=id
      if(U){U[k]=u0+u*du+v*eu;V[k]=v0+u*dv+v*ev}
    }
 }
 return {depth,ids,U,V,W,H}
}

function clipSigned34(t){
 let s=0;for(let i=0,j=t.length-1;i<t.length;j=i++)s+=t[j][0]*t[i][1]-t[j][1]*t[i][0]
 return s*.5
}
function overlap34(f,g){
 let p=f,sign=Math.sign(ar(g))
 for(let i=0;i<3;i++){
   let a=g[i],b=g[(i+1)%3],out=[]
   for(let j=0;j<p.length;j++){
    let x=p[j],y=p[(j+1)%p.length],dx=ar([a,b,x])*sign,dy=ar([a,b,y])*sign
    if(dx>=0)out.push(x)
    if((dx<0)!==(dy<0))out.push(plus(x,sub(y,x),dx/(dx-dy)))
   }
   p=out
 }
 return Math.abs(clipSigned34(p))
}
function overlapReport34(m,start=0){
 let report={}
 for(let [k,fn]of [['f32',Math.fround],['f16',Math.f16round]]){
  let faces=planes(m).map(g=>{let q=g.uv.map(p=>p.map(fn)),[a,b]=limits(q.flat(),2);return {id:g.f,q,a,b}}).sort((a,b)=>a.a[0]-b.a[0])
  let count=0,max=0,pairs=[]
  for(let i=0;i<faces.length;i++){
    let a=faces[i]
    for(let j=i+1;j<faces.length&&faces[j].a[0]<a.b[0];j++){
       let b=faces[j];if(b.a[1]>=a.b[1]||a.a[1]>=b.b[1]||Math.max(a.id,b.id)<start)continue
       let v=overlap34(a.q,b.q)
       if(v>1e-9){count++;if(v>max)max=v;if(pairs.length<6)pairs.push([a.id,b.id,+v.toFixed(10)])}
    }
  }
  report[k]={count,largest:max,pairs}
 }
 return report
}

function images34(m) {
 let refs=new Set()
 function walk(n){
   for(let s of n.props||[])if(typeof s==='string'&&s.toLowerCase().endsWith('.png')){assert(!s.includes('\\')&&!s.includes('/'),'absolute image');refs.add(s)}
   for(let v of n.nodes||[])walk(v)
 }
 walk(m.doc);return [...refs].sort()
}

function check35(x,y,where='comparison'){
 if(typeof x==='number'&&typeof y==='number'){
    assert(Number.isFinite(x)&&Number.isFinite(y)&&Math.abs(x-y)<=1e-7,where)
 }else if(x&&typeof x==='object'){
    assert(y&&Object.keys(x).length===Object.keys(y).length,where)
    for(let [k,v]of Object.entries(x))check35(v,y[k],where+'/'+k)
 }else assert(x===y,where)
}
function compute35(m,w,cam){
 let r=raster34(m,cam,{front:true}),b=raster34(w,cam,{front:true})
 return {body:r,windows:b}
}
function screen35(a,b,window){
 let ca=0,cb=0,both=0,depth=0,n=0,area=0
 let p=a.body.depth,q=b.body.depth,r=a.windows.depth,s=b.windows.depth
 for(let j=0;j<p.length;j++){
    let x=window?r[j]>p[j]+.00075:p[j]>-Infinity
    let y=window?s[j]>q[j]+.00075:q[j]>-Infinity
    if(x)ca++
    if(y)cb++
    if(x&&y){
       both++;let d=Math.abs(window?r[j]-s[j]:p[j]-q[j])
       depth+=d;if(d>.05)n++;if(d>1)area++
    }
 }
 return {ref:ca,other:cb,common:both,iou:ca+cb?+(both/(ca+cb-both)).toFixed(7):null,
     mean_abs_m:both?+(depth/both).toFixed(6):null,gt_5cm:n,gt_1m:area}
}
function compareViews35(mid,prior,trial,mw,pw,tw,cams){
 let rows=[]
 for(let c of cams){
   let cam=camera34(c),x=compute35(mid,mw,cam),y=compute35(prior,pw,cam),z=compute35(trial,tw,cam)
   let diffs=layer=>[screen35(x,y,layer),screen35(x,z,layer)]
   rows.push({cam:c,body:diffs(false),window:diffs(true),window_repeat:screen35(y,z,true)})
 }
 return rows
}
function p35(s){return {lo:s.length?Math.min(...s):null,median:quant(s,[.5])[0]??null,mean:s.length?+(s.reduce((x,y)=>x+y,0)/s.length).toFixed(6):null}}
function summarizeViews35(rows){
 return Object.fromEntries(['body','window'].map(k=>[k,[0,1].map(j=>p35(rows.map(v=>v[k][j].iou).filter(x=>x!=null)))]))
}
function views35(config,mid,prior,trial,mw,pw,tw){
 let {origin,w,W,H,rings,locals}=config
 let standard=rings.flatMap(el=>Array.from({length:8},(_,j)=>({az:j*45,el,origin,w,W,H})))
 let data=compareViews35(mid,prior,trial,mw,pw,tw,[...standard,...locals])
 return {standard:summarizeViews35(data.slice(0,standard.length)),locals:summarizeViews35(data.slice(standard.length)),rows:data}
}
function link32(xs){let out=new Uint8Array(xs.reduce((s,x)=>s+x.length,0)),n=0;for(let x of xs){out.set(x,n);n+=x.length}return out}

function crc32(d){let q=0xffffffff,b=new Uint32Array(256);for(let i=0;i<256;i++){let x=i;for(let k=0;k<8;k++)x=x&1?(x>>>1)^0xedb88320:x>>>1;b[i]=x}for(let i=0;i<d.length;i++)q=(q>>>8)^b[(q^d[i])&255];return (q^0xffffffff)>>>0}

function chunks34(d){
 let view=new DataView(d.buffer,d.byteOffset,d.byteLength),v=[],beg=d.length,end=0
 for(let i=8;i<d.length;){
   let n=view.getUint32(i),k=str(d,i+4,4);assert(n+i+12<=d.length&&view.getUint32(i+8+n)===crc32(d.subarray(i+4,i+8+n)))
   if(k==='IDAT'){if(!v.length)beg=i;end=i+12+n;v.push(d.slice(i+8,i+8+n))}
   i+=12+n
 }
 return {a:d.subarray(0,beg),b:d.subarray(end),z:link32(v),W:view.getUint32(16),H:view.getUint32(20),c:({2:3,6:4})[d[25]]}
}

function png34(d){
 let {W,H,c,z}=chunks34(d)
 assert(c&&d[24]===8&&!d[26]&&!d[27]&&!d[28]&&W*H<3.4e7)
 let w=W*c,v=zblock(z,(w+1)*H),colors=new Uint8Array(H*w),j=0
 for(let i=0;i<H;i++){
   let t=v[j++];assert(t<5)
   for(let k=0;k<w;k++){
    let o=i*w+k,a=k>=c?colors[o-c]:0,b=i?colors[o-w]:0,f=i&&k>=c?colors[o-w-c]:0,p=v[j++]
    if(t===1)p+=a;if(t===2)p+=b;if(t===3)p+=(a+b)>>>1
    if(t===4){let r=a+b-f,x=Math.abs(r-a),y=Math.abs(r-b),z=Math.abs(r-f);p+=x<=y&&x<=z?a:y<=z?b:f}
    colors[o]=p
   }
 }
 const pixel=(x,y)=>Array.from(colors.subarray((y*W+x)*c,(y*W+x+1)*c))
 const sample=(u,v)=>{let a=W*u-.5,b=(1-v)*H-.5,i=Math.floor(a),j=Math.floor(b),p=a-i,q=b-j
   function wrap(x,y){return pixel((x+W)%W,(y+H)%H)}
   let low=add(mul(wrap(i,j),1-p),mul(wrap(i+1,j),p)),high=add(mul(wrap(i,j+1),1-p),mul(wrap(i+1,j+1),p));return add(mul(low,1-q),mul(high,q))
 }
 return {W,H,c,colors,pixel,sample}
}


function commonPlanes39(m,eps=.00002,start=0){
 let fs=planes(m),r={same_count:0,same_m2:0,opposite_count:0,opposite_m2:0,added_same:0,added_opposite:0,examples:[]}
 for(let [i,f] of fs.entries()){
  let [a,b,c]=f.xyz,u=f.n.map(Math.abs),k=u.indexOf(Math.max(...u)),p=t=>t.map(v=>[v[(k+1)%3],v[(k+2)%3]]),set=p(f.xyz)
  for(let j=0;j<i;j++){
    let g=fs[j],h=dot(g.n,f.n)
    if(Math.abs(h)<.99999995||!g.xyz.every(x=>Math.abs(dot(x,f.n)-f.w)<eps)||!f.xyz.every(x=>Math.abs(dot(x,g.n)-g.w)<eps))continue
    let area=overlap34(set,p(g.xyz))/u[k]
    if(area<=.0000001)continue
    let tag=h>0?'same':'opposite'
    r[tag+'_count']++;r[tag+'_m2']+=area
    if(i>=start){r['added_'+tag]++;if(r.examples.length<8)r.examples.push([j,i,tag,area])}
  }
 }
 return r
}
function newTopology39(m,first){
 let fs=planes(m).slice(first),d=new Map,parts=[],vis=new Set,queue=[]
 for(let f of fs)for(let i=0;i<3;i++){
   let a=f.v[i],b=f.v[(i+1)%3],k=a<b?a+'/'+b:b+'/'+a
   if(!d.has(k))d.set(k,[])
   d.get(k).push([f,a<b?1:-1])
 }
 let tally=[0,0,0,0]
 let neighbors=new Map()
 for(let [k,v]of d){
   tally[0]++
   if(v.length===1)tally[1]++;else if(v.length>2)tally[2]++;else if(v[0][1]===v[1][1])tally[3]++
   for(let [f]of v){
     if(!neighbors.has(f.f))neighbors.set(f.f,[])
     neighbors.get(f.f).push(...v.map(([q])=>q))
   }
 }
 for(let g of fs){
   if(vis.has(g.f))continue
   queue=[g];let group=[]
   while(queue.length){
     let q=queue.pop();if(vis.has(q.f))continue;vis.add(q.f)
     group.push(q);queue.push(...neighbors.get(q.f))
   }
   let [a,b]=limits(group.flatMap(f=>f.xyz.flat())),v=0
   for(let f of group){let t=f.xyz.map(p=>sub(p,a));v+=dot(t[0],cross(t[1],t[2]))/6}
   parts.push({first:g.f,triangles:group.length,box:[a,b],relative_signed_sum_m3:+v.toFixed(6)})
 }
 return {edges:tally,components:parts}
}
function space38(m,W,margin=0){
 let used=new Uint8Array(W*W),arr=planes(m)
 for(let f of arr){
   let [a,b,c]=f.uv.map(p=>p.map(z=>z*W)),d=Math.sign(ar([a,b,c]))
   let points=[a,b,c],l=points.map((p,i)=>{
      let r=points[(i+1)%3],x=(p[1]-r[1])*d,y=(r[0]-p[0])*d
      return [x,y,x*p[0]+y*p[1]-(Math.abs(x)+Math.abs(y))*(.509+margin)]
   })
   let left=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0])-1-margin)),right=Math.min(W-1,Math.ceil(Math.max(a[0],b[0],c[0])+margin)),
     down=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1])-1-margin)),up=Math.min(W-1,Math.ceil(Math.max(a[1],b[1],c[1])+margin))
   for(let j=down;j<=up;j++){
     let lo=left,hi=right
     for(let k=0;k<3;k++){
        let [x,y,t]=l[k],q=t-y*(j+.5)
        if(x>0)lo=Math.max(lo,Math.ceil(q/x-.5))
        else if(x<0)hi=Math.min(hi,Math.floor(q/x-.5))
        else if(q>0)hi=-1
     }
     if(lo<=hi)used.fill(1,j*W+lo,j*W+hi+1)
   }
 }
 return {used}
}


function sample52(tex,u,v,c=3){
 const {W,H,colors,c:C}=tex
 if(c>=C)return c===3?255:0
 let a=u*W-.5,b=(1-v)*H-.5,i=Math.floor(a),j=Math.floor(b),x=a-i,y=b-j
 let x0=(i+W)%W,x1=(i+1+W)%W,y0=(j+H)%H*W,y1=(j+H+1)%H*W
 return (1-y)*((1-x)*colors[(x0+y0)*C+c]+x*colors[(x1+y0)*C+c])+y*((1-x)*colors[(x0+y1)*C+c]+x*colors[(x1+y1)*C+c])
}

function collisions53(m,first,eps=.00002){
 let all=planes(m),boxes=all.map(q=>limits(q.xyz.flat())),pairs=[]
 let IDs=boxes.map((v,i)=>i).sort((a,b)=>boxes[a][0][0]-boxes[b][0][0])
 for(let i=first;i<all.length;i++){
    let [a,b]=boxes[i],p=all[i],r=p.n.map(Math.abs),k=r.indexOf(Math.max(...r))
    let project=x=>x.xyz.map(v=>[v[(k+1)%3],v[(k+2)%3]])
    for(let j of IDs){
       let [c,d]=boxes[j]
       if(c[0]>b[0]+eps)break
       if(i<=j||d[0]<a[0]-eps||c[1]>b[1]+eps||c[2]>b[2]+eps||d[1]<a[1]-eps||d[2]<a[2]-eps)continue
       let q=all[j],h=dot(p.n,q.n)
       if(Math.abs(h)<.99999995||!p.xyz.every(x=>Math.abs(dot(x,q.n)-q.w)<eps)||!q.xyz.every(x=>Math.abs(dot(x,p.n)-p.w)<eps))continue
       let area=overlap34(project(p),project(q))/r[k]
       if(area>1e-7)pairs.push({i,j,area,dot:h})
    }
 }
 return pairs
}
function screen52(m,camera,opt={}){
 let {W,H,origin,x,y,view,w,h}=camera,off=opt.off||[.421,.637],count=W*H,depth=opt.depth||new Float64Array(count).fill(-Infinity),ids=opt.ids||new Int32Array(count).fill(-1)
 let U=opt.uv&&new Float32Array(count),V=opt.uv&&new Float32Array(count),dir=opt.front?1:-1
 for(let f of planes(m)){
    if(opt.keep&&!opt.keep(f)||dir>0&&dot(f.n,view)<=1.e-9)continue
    let [p,q,r]=f.xyz,loc=sub(p,origin),e1=sub(q,p),e2=sub(r,p)
    let ox=(dot(loc,x)/w+.5)*W-off[0],oy=(dot(loc,y)/h+.5)*H-off[1],ax=dot(e1,x)*W/w,ay=dot(e1,y)*H/h,bx=dot(e2,x)*W/w,by=dot(e2,y)*H/h,det=ax*by-ay*bx
    if(Math.abs(det)<1.e-10)continue
    let z0=dot(loc,view),az=dot(e1,view),bz=dot(e2,view)
    let i0=Math.max(0,Math.ceil(ox+Math.min(0,ax,bx)-1.e-7)),i1=Math.min(W-1,Math.floor(ox+Math.max(0,ax,bx)+1.e-7)),j0=Math.max(0,Math.ceil(oy+Math.min(0,ay,by)-1.e-7)),j1=Math.min(H-1,Math.floor(oy+Math.max(0,ay,by)+1.e-7))
    let id=f.f,u0=f.uv[0][0],v0=f.uv[0][1],du=f.uv[1][0]-u0,dv=f.uv[1][1]-v0,eu=f.uv[2][0]-u0,ev=f.uv[2][1]-v0
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){
      let u=((i-ox)*by-(j-oy)*bx)/det,v=(ax*(j-oy)-ay*(i-ox))/det
      if(u< -1.e-8||v< -1.e-8||u+v>1.00000001)continue
      let z=z0+u*az+v*bz,k=i+W*j
      if(z<=depth[k])continue
      if(opt.cut&&opt.cut(u0+u*du+v*eu,v0+u*dv+v*ev))continue
      depth[k]=z;ids[k]=id
      if(U){U[k]=u0+u*du+v*eu;V[k]=v0+u*dv+v*ev}
    }
 }
 return {depth,ids,U,V,W,H}
}

function lit52(m,w,shot,tex,nmap,options={}){
 let ratio=options.scale??2,W=shot.W,H=shot.H,cam=camera34({...shot,W:W*ratio,H:H*ratio}),count=cam.W*cam.H
 let cut=(u,v)=>sample52(tex,u,v)<127.5
 let body=screen52(m,cam,{front:true,uv:true,cut}),windows=w&&!shot.bare?screen52(w,cam,{front:true}):null
 let list=planes(m),sky=unit(options.sun||[.31,-.53,.77]),views=[],pixels=new Uint8Array(3*W*H),z=body.depth
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
    let rgb=[0,0,0]
    for(let k=0;k<ratio;k++)for(let l=0;l<ratio;l++){
       let ix=i*ratio+l,iy=j*ratio+k,g=ix+cam.W*iy,id=body.ids[g],a=body.U[g],b=body.V[g]
       if(windows&&windows.depth[g]>body.depth[g]+.0007){rgb[0]+=50;rgb[1]+=91;rgb[2]+=114;continue}
       if(id<0){rgb[0]+=231;rgb[1]+=236;rgb[2]+=239;continue}
       let t=list[id],n=t.n
       let intensity=.52+.54*Math.max(0,dot(n,sky))+.096*Math.max(0,n[2])+.06*Math.max(0,dot(cam.view,n))
       let d0=7*shot.w/cam.W
       if(ix>0&&z[g-1]-z[g]>d0)intensity*=.93
       if(iy+1<cam.H&&z[g+cam.W]-z[g]>d0)intensity*=.93
       for(let c=0;c<3;c++)rgb[c]+=sample52(tex,a,b,c)*intensity
    }
    let k=3*(i+W*(H-1-j));for(let c=0;c<3;c++)pixels[k+c]=Math.min(255,Math.max(0,Math.round(rgb[c]/ratio**2)))
 }
 return {pixels,W,H}
}

function verifyViews55(info,get,texture,sheet){
 let views=info.view_files.map(sheet),count=0,max=0,bad=0,total=0
 for(let l of [0,1,2])for(let trial of [0,1]){
    let m=get(l,'',trial),win=get(l,'_Win',trial),base=texture('BaseColor',trial,l!==2)
    for(let [i,list]of info.combinations.entries())for(let [j,[layer,changed]]of list.entries()){
       if(l!==layer||trial!==changed)continue
       let pic=views[i]
       for(let [y,cam]of info.cameras[i].entries()){
          let image=lit52(m,win,cam,base,null,{scale:2,sun:[-.54,-.52,.71]})
          assert(pic.c===3&&pic.W===3*(image.W+6)-6&&pic.H===3*(image.H+6)-6)
          for(let r=0;r<image.H;r++){
             let o=3*((y*(image.H+6)+r)*pic.W+j*(image.W+6)),p=3*image.W*r
             for(let t=0;t<3*image.W;t++){
                let v=Math.abs(image.pixels[p+t]-pic.colors[o+t]);total++;if(v){bad++;max=Math.max(max,v)}
             }
          }
          count++
       }
    }
 }
 assert(count===info.view_files.length*9&&bad<=total*.00001,'view drift')
 return {count,total,bad,max}
}


function iq72(flat,u=1){
 let totals={faces:flat.length,zeros:0,small:0,inv:0,intersections:0,max_area:0},bad=new Set,pairs=[]
 let list=[]
 for(let i=0;i<flat.length;i++){
   let f=flat[i],q=f.q||f.uv,area=ar(q)
   if(Math.abs(area)<=2.0e-9*u*u){bad.add(i);totals.small++}
   if(area===0)totals.zeros++
   if(area*f.sign<0){totals.inv++;bad.add(i)}
   let [a,b]=limits(q.flat(),2);list.push({i,q,a,b,l:f.l})
 }
 list.sort((a,b)=>a.a[0]-b.a[0])
 for(let i=0;i<list.length;i++){
   let a=list[i]
   for(let j=i+1;j<list.length&&list[j].a[0]<a.b[0];j++){
       let b=list[j];if(a.l!==b.l||b.a[1]>=a.b[1]||a.a[1]>=b.b[1])continue
       if(!ar(a.q)||!ar(b.q))continue
       let v=overlap34(a.q,b.q)/(u*u)
       if(v>1.e-9){totals.intersections++;totals.max_area=Math.max(totals.max_area,v);bad.add(a.i);bad.add(b.i);pairs.push([a.i,b.i])}
   }
 }
 return {totals,bad,pairs}
}
function aq72(m){
 let faces=planes(m).map(g=>({sign:Math.sign(ar(g.uv)),l:0,uv:g.uv.map(p=>p.map(Math.fround))}))
 return {raw:iq72(faces).totals,half:iq72(faces.map(g=>({...g,q:g.uv.map(v=>v.map(Math.f16round))}))).totals}
}
function contact11(m,eps=.00002,start=0){
 let fs=planes(m),r={same_count:0,same_m2:0,opposite_count:0,opposite_m2:0,added_same:0,added_opposite:0,examples:[]}
 let L=fs.map(f=>({f,b:limits(f.xyz.flat())})).sort((a,b)=>a.b[0][0]-b.b[0][0])
 for(let i=0;i<L.length;i++){
   let {f,b}=L[i],A=f.f,u=f.n.map(Math.abs),k=u.indexOf(Math.max(...u)),p=t=>t.map(v=>[v[(k+1)%3],v[(k+2)%3]]),set=null
   for(let j=i+1;j<L.length;j++){
      let {f:g,b:c}=L[j]
      if(c[0][0]>b[1][0]+eps)break
      if(c[0][1]>b[1][1]+eps||b[0][1]>c[1][1]+eps||c[0][2]>b[1][2]+eps||b[0][2]>c[1][2]+eps)continue
      let h=dot(g.n,f.n)
      if(Math.abs(h)<.99999995||!g.xyz.every(x=>Math.abs(dot(x,f.n)-f.w)<eps)||!f.xyz.every(x=>Math.abs(dot(x,g.n)-g.w)<eps))continue
      let first=A>g.f?p(g.xyz):(set??=p(f.xyz)),second=A>g.f?(set??=p(f.xyz)):p(g.xyz)
      let area=overlap34(first,second)/u[k]
      if(area<=.0000001)continue
      let tag=h>0?'same':'opposite'
      r[tag+'_count']++;r[tag+'_m2']+=area
      if(A>=start||g.f>=start){r['added_'+tag]++;r.examples.push([Math.min(A,g.f),Math.max(A,g.f),tag,area])}
   }
 }
 return r
}
// Preserve the perimeter, every corner pair and the mapping on planar, affine charts.
function chart8(group,strip=false){
 let nodes=[],ids=new Map(),edges=new Map()
 for(let f of group){
    const face=f.xyz.map((p,j)=>{
      let v=f.v?.[j],uv=f.uv[j],k=p.join(',')+'/'+uv.join(',')
      if(!ids.has(k)){ids.set(k,nodes.length);nodes.push({v,p,uv})}
      return ids.get(k)
    })
    for(let j=0;j<3;j++){
      let a=face[j],b=face[(j+1)%3]
      if(!edges.delete(b+'/'+a)){assert(!edges.has(a+'/'+b));edges.set(a+'/'+b,[a,b])}
    }
 }
 let e=new Map(edges.values()),P=[]
 if(e.size!==edges.size||nodes.length!==e.size||e.size<3)return null
 let v=edges.values().next().value[0],initial=v
 while(e.has(v)){P.push(nodes[v]);let t=e.get(v);e.delete(v);v=t}
 if(e.size||v!==initial)return null
 return P
}
function tri8(P,normal,sign,section='tri',force=null){
 const N=P.length,d=normal.map(Math.abs),k=d.indexOf(Math.max(...d))
 const spaces=[P.map(o=>[o.p[(k+1)%3],o.p[(k+2)%3]]),P.map(o=>o.uv.map(Math.fround)),P.map(o=>o.uv.map(Math.f16round))]
 const signs=[Math.sign(normal[k]),sign,sign]
 const score=(a,b,c)=>{
   let q=1
   for(let i=0;i<3;i++){
     let s=spaces[i],x=s[a],y=s[b],z=s[c],A=ar([x,y,z])*signs[i]
     if(A<=(i===0?2e-10:2.01e-9))return -1
     let E=0;for(let j of [0,1])E+=(x[j]-y[j])**2+(x[j]-z[j])**2+(y[j]-z[j])**2
     q=Math.min(q,A/E)
   }
   return q
 }
 let R=Array.from({length:N},()=>new Float64Array(N)),E=Array.from({length:N},()=>new Int32Array(N))
 for(let i=0;i<N-1;i++)R[i][i+1]=1
 for(let step=2;step<N;step++)for(let a=0;a+step<N;a++){
   let c=a+step,best=0
   for(let b=a+1;b<c;b++){
     let val=Math.min(R[a][b],R[b][c]);if(val<=best)continue
     let q=Math.min(val,score(a,b,c))
     if(q>best){E[a][c]=b;best=q}
   }
   R[a][c]=best
 }
 if(!R[0][N-1])return null
 let out=[],topology=[]
 function add(a,b,c){
   let r=[P[a],P[b],P[c]]
   assert(score(a,b,c)>0,'retile triangle')
   out.push({xyz:r.map(x=>x.p),uv:r.map(x=>x.uv),section});topology.push([a,b,c])
 }
 function fill(a,c){
   if(a+1===c)return
   let b=E[a][c];add(a,b,c);fill(a,b);fill(b,c)
 }
 if(force){for(let f of force)add(...f)}else fill(0,N-1)
 return {out,topology,score:R[0][N-1]}
}
function segments52(body,win,tolerance=.0001){
 let M=planes(body),W=planes(win),keys=new Map()
 let each=(f,cb)=>{
   let [a,b]=limits(f.xyz.flat()),lo=a.map(x=>Math.floor((x-.001)*.5)),hi=b.map(x=>Math.floor((x+.001)*.5))
   for(let x=lo[0];x<=hi[0];x++)for(let y=lo[1];y<=hi[1];y++)for(let z=lo[2];z<=hi[2];z++)cb((x*2048+y)*2048+z)
 }
 for(let f of M)each(f,k=>{if(!keys.has(k))keys.set(k,[]);keys.get(k).push(f.f)})
 let reports=[]
 for(let g of W){
   let [a,b]=limits(g.xyz.flat()),h=g.w,n=g.n
   let walls=new Set()
   each(g,k=>{for(let i of keys.get(k)||[])walls.add(i)})
   let cuts=g.xyz.map((p,j)=>{let v=unit(cross(n,sub(g.xyz[(j+1)%3],p)));return [v,dot(v,p)]})
   for(let i of walls){
     let f=M[i],Q=f.xyz
     if(!f||Math.abs(dot(f.n,n))>.99999999)continue
     if(a.some((l,j)=>Q.every(p=>p[j]<l-tolerance)||Q.every(p=>p[j]>b[j]+tolerance)))continue
     let zd=Q.map(p=>dot(n,p)-h)
     if(Math.max(...zd)<=tolerance||Math.min(...zd)>=-tolerance)continue
     let xd=g.xyz.map(p=>dot(f.n,p)-f.w)
     if(Math.max(...xd)<=tolerance||Math.min(...xd)>=-tolerance)continue
     let P=[]
     for(let j=0;j<3;j++){
        let k=(j+1)%3,z=zd[j]
        if(z===0)P.push(Q[j])
        if(z*zd[k]<0)P.push(plus(Q[j],sub(Q[k],Q[j]),z/(z-zd[k])))
     }
     if(P.length!==2)continue
     let [p,q]=P,ok=true
     for(let [u,d]of cuts){
        let x=dot(p,u)-d,y=dot(q,u)-d
        if(x<tolerance&&y<tolerance){ok=false;break}
        if(x*y<0){
            let t=plus(p,sub(q,p),x/(x-y))
            if(x<0)p=t;else q=t
        }
     }
     if(ok&&Math.hypot(...sub(p,q))>tolerance){
       let type=Math.abs(f.n[2])<.001?'side':Math.abs(f.n[2])>.99999?'flat':'slope'
       reports.push({body:f.f,win:g.f,p,q,type,length:Math.hypot(...sub(p,q))})
     }
   }
 }
 return reports
}
function recheck67(F,m){
 let V=planes(m),r={faces:V.length,errors:0,geometry:0,uv:0}
 assert(V.length===F.length,'number of triangles '+m.f+' '+V.length+' '+F.length)
 for(let [i,f]of V.entries())for(let j=0;j<3;j++){
    let a=Math.hypot(...sub(f.xyz[j],F[i].xyz[j])),b=Math.hypot(...sub(f.uv[j],F[i].uv[j]))
    r.geometry=Math.max(r.geometry,a);r.uv=Math.max(r.uv,b)
    if(a>1e-6||b>1e-7)r.errors++
 }
 assert(r.errors===0,'surface drift '+m.f)
 return r
}
function compactContact67(m){
 let {examples,...stats}=contact11(m)
 return {...stats,examples:examples.slice(0,4)}
}

function profile(m,g,z){
 let {step,W,H,origin,off}=g
 let P=[W,H].map(n=>[new Float64Array(n).fill(Infinity),new Float64Array(n).fill(-Infinity)])
 let length=0,edges=0
 for(let f of planes(m)){
   let s=[],paint=m.mask?.marked.has(f.f)
   for(let j=0;j<3;j++){
     let p=f.xyz[j],q=f.xyz[(j+1)%3]
     if((p[2]<z)===(q[2]<z))continue
     let t=(z-p[2])/(q[2]-p[2]),D=plus(p,sub(q,p),t)
     if(paint){let u=f.uv[j],v=f.uv[(j+1)%3];D.push(...plus(u,sub(v,u),t))}
     s.push(D)
   }
   if(s.length!==2)continue
   edges++;length+=Math.hypot(s[0][0]-s[1][0],s[0][1]-s[1][1])
   for(let i=0;i<2;i++){
     let n=i?H:W,x0=origin[i]+(off[i]-n/2)*step,a=s[0],b=s[1]
     if(a[i]>b[i]){a=s[1];b=s[0]}
     if(b[i]-a[i]<1e-10)continue
     let left=Math.max(0,Math.ceil((a[i]-x0)/step)),right=Math.min(n-1,Math.floor((b[i]-x0)/step))
     for(let k=left;k<=right;k++){
        let t=(x0+k*step-a[i])/(b[i]-a[i]),y=a[1-i]+(b[1-i]-a[1-i])*t
        if(paint&&m.mask.masked(a[3]+(b[3]-a[3])*t,a[4]+(b[4]-a[4])*t))continue
        if(y<P[i][0][k])P[i][0][k]=y
        if(y>P[i][1][k])P[i][1][k]=y
     }
   }
 }
 return {P,edges,length:+length.toFixed(4)}
}
function contourStats(ms,grid,pairs=[[0,1],[1,2]],levels=[.0157,.0751,.2503,1.2001]){
 return levels.map(z=>{
    let data=ms.map(m=>profile(m,grid,z))
    let stats=pairs.map(([i,j])=>{
      let p=data[i].P,q=data[j].P,matched=0,absent=0,extra=0,diff=[],gt02=0,gt05=0,peak=-1,at=null,sum=0
      for(let axis of [0,1])for(let side of [0,1])for(let [k,a]of p[axis][side].entries()){
        let b=q[axis][side][k]
        if(!isFinite(a)&&!isFinite(b))continue
        if(!isFinite(a)){extra++;continue}
        if(!isFinite(b)){absent++;continue}
        matched++
        let d=Math.abs(a-b)
        diff.push(d);sum+=d
        if(d>.02)gt02++
        if(d>.05)gt05++
        if(d>peak){
          let n=p[axis][side].length
          peak=d;at={axis,side,along:+(grid.origin[axis]+grid.step*(k+grid.off[axis]-n/2)).toFixed(5),extreme:nd([a,b],5)}
        }
      }
      return {pair:''+i+j,matched,absent,extra,gt02,gt05,mean:matched?+(sum/matched).toFixed(6):null,abs_m:quant(diff,[.5,.95,.99,1],6),at}
    })
    return {z,edges:data.map(v=>v.edges),length:data.map(v=>v.length),stats}
 })
}
function gridSpec(ms,off=[.321752,.64196]){
 let [p,q]=limits(ms.flatMap(m=>limits(m.p).flat()))
 let w=q[0]-p[0],h=q[1]-p[1],step=Math.max(.036,Math.ceil(1000*Math.max(Math.sqrt(w*h/520000),Math.max(w,h)/1340))/1000)
 let W=Math.ceil(w/step)+4,H=Math.ceil(h/step)+4,origin=[(q[0]+p[0])/2,(q[1]+p[1])/2,0]
 return {W,H,origin,w:W*step,h:H*step,step,off}
}
function topAndBottom(m,grid){
 let {W,H,w,h,origin,step,off}=grid
 let u=new Float64Array(W*H).fill(-Infinity),d=new Float64Array(W*H).fill(Infinity)
 let uf=new Int32Array(W*H).fill(-1),df=new Int32Array(W*H).fill(-1)
 let x0=origin[0]+step*(off[0]-W/2),y0=origin[1]+step*(off[1]-H/2)
 for(let f of planes(m)){
    let paint=m.mask?.marked.has(f.f)
    let [a,b,c]=f.xyz,X=(a[0]-x0)/step,Y=(a[1]-y0)/step
    let x=(b[0]-a[0])/step,y=(b[1]-a[1])/step,p=(c[0]-a[0])/step,q=(c[1]-a[1])/step
    let det=x*q-y*p,dx=b[2]-a[2],dy=c[2]-a[2]
    if(Math.abs(det)<1.e-10)continue
    let x1=Math.max(0,Math.ceil(X+Math.min(0,x,p)-1e-7)),x2=Math.min(W-1,Math.floor(X+Math.max(0,x,p)+1e-7))
    let y1=Math.max(0,Math.ceil(Y+Math.min(0,y,q)-1e-7)),y2=Math.min(H-1,Math.floor(Y+Math.max(0,y,q)+1e-7))
    for(let j=y1;j<=y2;j++)for(let i=x1;i<=x2;i++){
       let A=((i-X)*q-(j-Y)*p)/det,B=(x*(j-Y)-y*(i-X))/det
       if(A< -1.e-8||B< -1.e-8||A+B>1.00000001)continue
       if(paint){
         let [L,T,R]=f.uv
         if(m.mask.masked(L[0]+A*(T[0]-L[0])+B*(R[0]-L[0]),L[1]+A*(T[1]-L[1])+B*(R[1]-L[1])))continue
       }
       let z=a[2]+A*dx+B*dy,k=i+W*j
       if(z>u[k]){u[k]=z;uf[k]=f.f}
       if(z<d[k]){d[k]=z;df[k]=f.f}
    }
 }
 return {u,d,df,uf}
}
function summarizePatches(mask,kinds,g,A,B,L,R){
 let {W,H,origin,off,step}=g,results=[],seen={},queue=new Int32Array(mask.length)
 let pos=(x,y)=>[origin[0]+(x+off[0]-W/2)*step,origin[1]+(y+off[1]-H/2)*step]
 for(let p=0;p<mask.length;p++){
    let mark=mask[p];if(!mark)continue
    let first=0,last=1,left=W,right=-1,low=H,top=-1,gap=-1,at=p
    queue[0]=p;mask[p]=0
    while(first<last){
       let k=queue[first++],x=k%W,y=(k/W)|0
       if(x<left)left=x;if(x>right)right=x;if(y<low)low=y;if(y>top)top=y
       let delta=isFinite(A[k])&&isFinite(B[k])?Math.abs(A[k]-B[k]):0
       if(delta>gap+1e-9){gap=delta;at=k}
       if(x>0&&mask[k-1]===mark){queue[last++]=k-1;mask[k-1]=0}
       if(x+1<W&&mask[k+1]===mark){queue[last++]=k+1;mask[k+1]=0}
       if(y>0&&mask[k-W]===mark){queue[last++]=k-W;mask[k-W]=0}
       if(y+1<H&&mask[k+W]===mark){queue[last++]=k+W;mask[k+W]=0}
    }
    let key=kinds[mark],group=seen[key]??={parts:0,big:[]}
    group.parts++
    if(group.big.length===3&&group.big[2].cells>=last)continue
    let w={cells:last,m2:+(last*step*step).toFixed(5),extent:[nd(pos(left,low),4),nd(pos(right,top),4)],probe:nd(pos(at%W,Math.floor(at/W)),7),z:[A[at],B[at]].map(q=>isFinite(q)?+q.toFixed(6):null),faces:[L[at],R[at]]}
    group.big.push(w);group.big.sort((a,b)=>b.cells-a.cells);group.big.length=Math.min(group.big.length,3)
 }
 return seen
}
function gridSurvey(ms,grid,full=true){
 const types=['quiet','threshold','elevated','base','lostFoot','newFoot','lostAbove','newAbove']
 let sections=ms.map(m=>topAndBottom(m,grid)),rows=[]
 for(let [i,j]of [[0,1],[1,2]]){
   let a=sections[i],b=sections[j],N=grid.W*grid.H
   let codes=new Uint8Array(N),roof=new Uint8Array(N)
   let counts=Object.fromEntries(types.map(k=>[k,0]))
   let common=0,contactA=0,contactB=0,lowChanges=0,top_gt_1m=0,roof_gt_1m=0,roofRise=0,lowerPeak=0,topPeak=0
   for(let k=0;k<N;k++){
      let x=a.d[k],y=b.d[k],A=a.u[k],B=b.u[k],m=x<=.05,n=y<=.05
      if(m)contactA++
      if(n)contactB++
      if(!isFinite(A)&&!isFinite(B))continue
      if(!isFinite(A))codes[k]=n?5:7
      else if(!isFinite(B))codes[k]=m?4:6
      else{
         common++
         let d=Math.abs(x-y),t=Math.abs(A-B)
         lowerPeak=Math.max(lowerPeak,d);topPeak=Math.max(topPeak,t)
         if(m!==n)lowChanges++
         if(d>.05)codes[k]=m!==n?1:m?3:2
         if(t>1){
            top_gt_1m++
            if(Math.min(A,B)>2){roof_gt_1m++;if(B>A)roofRise++;roof[k]=B>A?2:1}
         }
      }
      counts[types[codes[k]]]++
   }
   assert(common===counts.quiet+counts.threshold+counts.elevated+counts.base)
   let cases=contactB-contactA-counts.newFoot+counts.lostFoot
   assert(Math.abs(cases)<=lowChanges&&(lowChanges+cases)%2===0)
   let cells={...counts,common,contactA,contactB,lowChanges,contactGain:(lowChanges+cases)/2,contactLoss:(lowChanges-cases)/2,lower_gt_5cm:counts.threshold+counts.elevated+counts.base,top_gt_1m,roof_gt_1m,roofRise}
   let m2=Object.fromEntries(Object.entries(cells).map(([k,v])=>[k,+(v*grid.step**2).toFixed(5)]))
   let q={pair:''+i+j,m2}
   if(full)Object.assign(q,{cells,lowerPeak:+lowerPeak.toFixed(6),topPeak:+topPeak.toFixed(6),ground:summarizePatches(codes,types,grid,a.d,b.d,a.df,b.df),roof:summarizePatches(roof,[null,'roofLoss','roofGain'],grid,a.u,b.u,a.uf,b.uf)})
   rows.push(q)
 }
 return rows
}


function prepareMask(m,atlas){
 const {W,H,colors,c}=atlas
 assert(W*H<17000000)
 let marked=new Set(),pixels=0
 if(c===4){
   let sum=new Uint32Array((W+1)*(H+1))
   for(let j=0;j<H;j++){
      let cnt=0
      for(let i=0;i<W;i++){
         let k=i+j*W
         if(colors[4*k+3]<128){pixels++;cnt++}
         sum[(j+1)*(W+1)+i+1]=cnt+sum[j*(W+1)+i+1]
      }
   }
   for(let f of planes(m)){
      let [a,b]=limits(f.uv.flat(),2),x0=Math.floor(a[0]*W-.5),x1=Math.ceil(b[0]*W+.5),y0=Math.floor((1-b[1])*H-.5),y1=Math.ceil((1-a[1])*H+.5)
      if(x0<0||x1>W||y0<0||y1>H||sum[y1*(W+1)+x1]-sum[y1*(W+1)+x0]-sum[y0*(W+1)+x1]+sum[y0*(W+1)+x0]>0)marked.add(f.f)
   }
 }
 const masked=(u,v)=>sample52(atlas,u,v,3)<127.5
 return {marked,masked,pixels}
}

function segments(m,z) {
 let spans=[]
 for(let f of planes(m)){
   let s=[]
   for(let j=0;j<3;j++){
     let k=(j+1)%3,p=f.xyz[j],q=f.xyz[k]
     if((p[2]<z)===(q[2]<z))continue
     let t=(z-p[2])/(q[2]-p[2]),a=plus(p,sub(q,p),t)
     s.push([a[0],a[1],...plus(f.uv[j],sub(f.uv[k],f.uv[j]),t)])
   }
   if(s.length!==2)continue
   let [a,b]=s,d=sub(b,a),dist=Math.hypot(d[0],d[1])
   if(dist<1e-9)continue
   function emit(t,h){
      if(h<=t) return
      let v=d[0]*(h-t),w=d[1]*(h-t)
      spans.push({x:a[0]+d[0]*t,y:a[1]+d[1]*t,v,w,l:v*v+w*w,f:f.f})
   }
   if(!m.mask?.marked.has(f.f)){emit(0,1);continue}
   let steps=Math.ceil(dist/.0025),start=null
   for(let j=0;j<steps;j++){
      let t=(j+.5)/steps,open=!m.mask.masked(a[2]+t*d[2],a[3]+t*d[3])
      if(open&&start===null)start=j/steps
      if(!open&&start!==null){emit(start,j/steps);start=null}
   }
   if(start!==null)emit(start,1)
 }
 return spans
}
function directionalDistance(S,T,spacing=.018,cb=null){
 let peak=-1,worst=null,A=[],over5=0,over15=0
 assert(S.length>0&&T.length>0)
 // AABB tree over target segments. Split deterministically at the median segment centre.
 function bvh(v){
   let l=Infinity,b=l,r=-l,t=-l
   for(let f of v){
      l=Math.min(l,f.x,f.x+f.v);r=Math.max(r,f.x,f.x+f.v)
      b=Math.min(b,f.y,f.y+f.w);t=Math.max(t,f.y,f.y+f.w)
   }
   if(v.length<10)return {l,b,r,t,v}
   v.sort(r-l>t-b?(a,c)=>2*(a.x-c.x)+a.v-c.v:(a,c)=>2*(a.y-c.y)+a.w-c.w)
   let h=v.length>>1
   return {l,b,r,t,L:bvh(v.slice(0,h)),R:bvh(v.slice(h))}
 }
 let tree=bvh(T.slice()),near=null,d,x,y
 function lower(n){return Math.max(0,n.l-x,x-n.r)**2+Math.max(0,n.b-y,y-n.t)**2}
 function search(n){
   if(n.v){
     for(let q of n.v){
       let X=x-q.x,Y=y-q.y,k=Math.max(0,Math.min(1,(X*q.v+Y*q.w)/q.l))
       let delta=(X-k*q.v)**2+(Y-k*q.w)**2
       if(delta<d){d=delta;near=q.f}
     }
   }else{
     let a=lower(n.L),b=lower(n.R)
     if(a<b){if(a<d)search(n.L);if(b<d)search(n.R)}
     else {if(b<d)search(n.R);if(a<d)search(n.L)}
   }
 }
 for(let f of S){
    let n=Math.ceil(Math.sqrt(f.l)/spacing)
    for(let i=0;i<=n;i++){
       x=f.x+f.v*(i/n);y=f.y+f.w*(i/n);d=Infinity;search(tree)
       let h=Math.sqrt(d);if(cb)cb(x,y,h,f.f,near)
       if(h>peak){peak=h;worst={from:f.f,to:near,xy:nd([x,y],6)}}
       A.push(h);if(h>.05)over5++;if(h>.15)over15++
    }
 }
 return {samples:A.length,over5,over15,metres:quant(A,[.5,.95,.99,1],6),worst}
}

function contour108(){
 let path=[[2.1,-10.8],[4.2,-10.8],[4.2,-9.6],[10.2,-9.6],[10.2,0],[11,0],[11,10.6],[2.1,10.6]]
 let L=[]
 for(let side of [-1,1]){
    let P=path.map(([x,y])=>[x*side,y]);if(side<0)P.reverse()
    for(let j=0;j<P.length;j++){
       let [x,y]=P[j],[X,Y]=P[(j+1)%P.length],v=X-x,w=Y-y,l=v*v+w*w
       L.push({x,y,v,w,l,f:L.length,n:[w/Math.sqrt(l),-v/Math.sqrt(l)]})
    }
 }
 return L
}
function exterior108(a,b,z){
 let A=segments(a,z),B=segments(b,z),boundary=contour108(),shell=[a,b]
 function certified(m,edges){
   let F=planes(m),record=[]
   for(let e of boundary){
      let lengths=[],l=Math.sqrt(e.l)
      for(let v of edges){
         let f=F[v.f],D=[v.x-e.x,v.y-e.y]
         if(dot(f.n,[...e.n,0])<.99999||Math.abs(dot(D,e.n))>.000015||Math.abs(dot([v.v,v.w],e.n))>.00001)continue
         let t=(D[0]*e.v+D[1]*e.w)/l,u=t+(v.v*e.v+v.w*e.w)/l
         if(Math.max(t,u)<0||Math.min(t,u)>l)continue
         lengths.push([Math.max(0,Math.min(t,u)),Math.min(l,Math.max(t,u)),v.f])
      }
      lengths.sort((a,b)=>a[0]-b[0])
      let cur=0,holes=[]
      for(let [x,y]of lengths){if(x>cur+.00004)holes.push([cur,x]);cur=Math.max(cur,y)}
      if(l>cur+.00004)holes.push([cur,l])
      record.push([e.f,l,cur,holes])
   }
   return record
 }
 function classify(S,T){
   let bins={},list=[]
   let d=directionalDistance(S,T,.018,(x,y,h,i,j)=>{
     let r=Math.abs(x)
     let inside=(r>2.100015&&y<10.599985&&(
       r<4.199985&&y> -10.799985||
       r<10.199985&&y> -9.599985||
       r<10.999985&&y>.000015))
     let key=inside?'within':y>10.600015?'masked':r>10.200015&&y>-.0601&&y<1?'corner':'other'
     let v=bins[key]??={n:0,over05:0,over15:0,max:0,peak:[],faces:{}}
     v.n++
     if(h>.05){v.over05++;v.faces[i]=(v.faces[i]||0)+1}
     if(h>.15)v.over15++
     if(h>v.max){v.max=h;v.peak=[x,y,i,j]}
   })
   return {d,bins}
 }
 return {edges:[A.length,B.length],medium:classify(A,B),far:classify(B,A),wall:[certified(a,A),certified(b,B)]}
}
function height109(x){
 let u=Math.acos(Math.min(1,Math.abs(x)/2.1))/(Math.PI/12),i=Math.min(5,Math.floor(u)),a=Math.PI/12*i,b=Math.PI/12*(i+1)
 let t=(Math.cos(a)-Math.abs(x)/2.1)/(Math.cos(a)-Math.cos(b))
 return 3.14+2.28*(Math.sin(a)+t*(Math.sin(b)-Math.sin(a)))
}
// Recover the street archivolt, side pockets and tunnel from the measured near/middle planes.
// The support caps are present in the stock mesh. Do not remove any unsupported triangle.
function portal109(m) {
 const F=planes(m),cut=new Set(),newFaces=[],proof=[],mix=[],active=new Map()
 assert(F.length===500)
 let ident=p=>p.map(q=>Math.round(q*1e7)).join(',')
 for(let f of F)f.xyz.forEach((p,j)=>active.set(ident(p),f.v[j]))
 let count=m.p.length/3,id=p=>{let k=ident(p);if(!active.has(k))active.set(k,count++);return active.get(k)}
 function drop(v){for(let j of v){assert(!cut.has(j),'double '+j);cut.add(j)}}
 function support(body,back){
    const a=F[back[0]],b=F[back[1]], corners=[...a.xyz,...b.xyz], [p,q]=limits(corners.flat())
    assert(Math.abs(a.n[2])>.999999&&Math.abs(b.n[2])>.999999&&a.n[2]===b.n[2]&&p[2]===q[2])
    assert(new Set(corners.map(ident)).size===4&&corners.every(v=>[p[0],q[0]].includes(v[0])&&[p[1],q[1]].includes(v[1])))
    assert(Math.abs((q[0]-p[0])*(q[1]-p[1])-a.area-b.area)<1e-5&&overlap34(a.xyz.map(v=>v.slice(0,2)),b.xyz.map(v=>v.slice(0,2)))<1e-7)
    let d=Infinity
    for(let i of body){
       let f=F[i];assert(f.n[2]*a.n[2]<-.99999)
       for(let v of f.xyz){
         assert(Math.abs(v[2]-p[2])<.000001)
         d=Math.min(d,v[0]-p[0],v[1]-p[1],q[0]-v[0],q[1]-v[1])
       }
    }
    assert(d>0)
    drop(body);proof.push({body,back,range:[p,q],edge_clearance_m:d})
 }
 support([12,15,17,46,48,54,87,88,89,119,121,127],[10,11])
 support([240,241,242,243],[218,219])
 support([330,331,332,333],[308,309])
 support([426,427,428,429],[404,405])
 support([40,41],[216,217])
 support([44,96],[306,307])
 support([99,101],[402,403])
 support([50,52,68,109,123,125,126],[146,147])
 // The pitched roof's closed convex prism contains the full lower caps of both
 // stacks and both dormers. Test the eight outward planes at every vertex.
 for(let i of [152,176,180,204]){
    let gap=Infinity
    for(let f of F.slice(144,152))for(let v of [...F[i].xyz,...F[i+1].xyz])gap=Math.min(gap,f.w-dot(f.n,v))
    assert(gap>.00999,'roof gap '+gap);drop([i,i+1]);proof.push({body:[i,i+1],back:[144,145,146,147,148,149,150,151],clearance_m:gap})
 }
 assert(cut.size===45)
 // One collinear vertex on the original attic line has no other incident exposed surface.
 const rear=[71,72,73,74,130,131,132],loop=chart8(rear.map(i=>F[i])).filter(e=>e.v!==154)
 let R=tri8(loop,[0,1,0],Math.sign(ar(F[71].uv)))
 assert(R&&R.out.length===6);drop(rear)
 function add(f){newFaces.push({...f,v:f.xyz.map(id)})}
 R.out.forEach(add)
 let left=[18,19,20,22,23,24,25,26,27,28,29,30,75,76,77,78,93]
 assert(left.every(i=>F[i].n[1]<-.999999))
 drop(left)
 function front([x,y,z]){return [(.359375-.205078125*z/30),(.60205078125+.0576171875*x/8.4)].map(Math.fround)}
 for(let i of left)F[i].xyz.forEach((p,j)=>assert(Math.hypot(...sub(front(p),F[i].uv[j]))<.0000001,'projection'))
 function panel(k,A,n,uv){
    let dir=dot(n,A.reduce((v,p,j)=>plus(v,cross(p,A[(j+1)%A.length]),1),[0,0,0]))
    assert(Math.abs(dir)>1e-9,k)
    let P=(dir>0?A:A.slice().reverse()).map(p=>({p,uv:uv(p)}))
    let sg=Math.sign(P.reduce((s,a,j)=>{let b=P[(j+1)%P.length].uv;return s+a.uv[0]*b[1]-a.uv[1]*b[0]},0))
    let Q=tri8(P,n,sg)
    if(!Q)throw Error(k+' UV polygon '+JSON.stringify(P))
    for(let f of Q.out)add(f)
    mix.push([k,Q.out.length,nd([Q.score],8)[0]])
 }
 let zface=(y)=>q=>[q[0],y,q[1]],behind=zface(-10.8),at=zface(-11.2),inset=zface(-10.98),end=zface(10.6)
 let basic=[[-4.2,0],[-2.1,0],[-2.1,.6],[-2.3,.6],[-2.3,5.7],[2.3,5.7],[2.3,.6],[2.1,.6],[2.1,0],[4.2,0],[4.2,30],[-4.2,30]]
 panel('back',basic.map(behind),[0,-1,0],front)
 let path=[],arc=[[2.1,3.14],[2.028444,3.730107],[1.818653,4.28],[1.484924,4.752203],[1.05,5.114538],[.54352,5.342311],[0,5.42]]
 for(let s of [-1,1]){
   let p=arc.map(([x,z])=>[s*x,z]),inter=(j,k,t)=>plus(p[j],sub(p[j+1],p[j]),(t-p[j][k])/(p[j+1][k]-p[j][k]))
   let A=inter(2,0,1.8*s),B=inter(3,1,5),C=[1.8*s,5]
   const L=[[s*2.3,5.7],[s*2.3,.6],[s*2.1,.6],p[0],p[1],p[2],A,C,B,p[4],p[5],p[6]]
   path.push(...(s<0?L:L.slice(0,-1).reverse()))
   panel('pocket'+s,[A,p[3],B,C].map(inset),[0,-1,0],front)
   const u=s<0?881:798
   panel('outer'+s,[at(L[0]),at(L[1]),behind(L[1]),behind(L[0])],[s,0,0],
      ([x,y,z])=>[(u+(y+11.2)*15)/1024,(20+(z-.6)*8)/1024])
   panel('bottom'+s,[at(L[1]),at(L[2]),behind(L[2]),behind(L[1])],[0,0,-1],
      ([x,y,z])=>[(u+(y+11.2)*15)/1024,(78+(Math.abs(x)-2.1)*20)/1024])
   panel('notch_side'+s,[at(A),at(C),inset(C),inset(A)],[-s,0,0],
      ([x,y,z])=>[(u+(y+11.2)*16)/1024,(94+(z-4.3)*13)/1024])
   panel('notch_top'+s,[at(B),at(C),inset(C),inset(B)],[0,0,-1],
      ([x,y,z])=>[(u+(y+11.2)*16)/1024,(115+(Math.abs(x)-1.18)*14)/1024])
   let uprights=s<0?[31,55]:[80,102],vh=F[uprights[0]]
   let side=[behind([s*2.1,0]),behind(L[2]),at(L[2]),at(p[0]),end(p[0]),end([s*2.1,0])]
   panel('wall'+s,side,vh.n,([x,y,z])=>[(s<0?165+150*(y+11.2)/21.8:155-150*(y+11.2)/21.8)/1024,(793+22*z/3.14)/1024])
   drop(uprights)
   for(let j=0;j<6;j++){
      let g=s<0?[32+j,56+j]:[[81,103],[86,108],[85,107],[84,106],[83,105],[82,104]][j]
      let tri=F[g[0]],points=g.flatMap(i=>F[i].xyz.map((v,h)=>({v,uv:F[i].uv[h]})))
      function lookup(x){let r=points.find(v=>ident(x)===ident(v.v));assert(r,'corner '+x);return r.uv}
      let origin=lookup(behind(p[j])),du=sub(lookup(end(p[j])),origin),dv=sub(lookup(behind(p[j+1])),origin)
      let frontEdge=j===2?[at(p[2]),at(A),inset(A),inset(p[3])]:j===3?[inset(p[3]),inset(B),at(B),at(p[4])]:[at(p[j]),at(p[j+1])]
      panel('vault'+s+'/'+j,[...frontEdge,end(p[j+1]),end(p[j])],tri.n,([x,y,z])=>plus(plus(origin,du,(y+11.2)/21.8),dv,(z-p[j][1])/(p[j+1][1]-p[j][1])))
      drop(g)
   }
 }
 panel('projecting_arch',path.map(at),[0,-1,0],front)
 let out=F.filter(f=>!cut.has(f.f)).map(f=>face33(m,f.f)).concat(newFaces)
 assert(out.length===500,'total '+out.length)
 return {out,summary:{proof,new_faces:newFaces.length,cut:[...cut].sort((a,b)=>a-b),mix}}
}
function mip109(tex,k){
 if(k===1)return tex
 let {W,H,c,colors}=tex,d=new Uint8ClampedArray(colors.length/(k*k))
 for(let y=0;y<H;y+=k)for(let x=0;x<W;x+=k){
   let i=c*(x/k+y/k*(W/k))
   for(let j=0;j<c;j++){
     let q=0
     for(let dx=0;dx<k;dx++)for(let dy=0;dy<k;dy++)q+=colors[(x+dx+(y+dy)*W)*c+j]
     d[i+j]=q/(k*k)
   }
 }
 return {colors:d,W:W/k,H:H/k,c}
}
function filter109(tex){
 return (f,a,b)=>{let x=f.uv[0],y=f.uv[1],z=f.uv[2];return sample52(tex,x[0]*(1-a-b)+y[0]*a+z[0]*b,x[1]*(1-a-b)+y[1]*a+z[1]*b,3)>127.5}
}
function win109(m,w,t){
 let B=scene32(m),test=t?filter109(t):null,n=0,visible=0,over=0,back=0,clear=0,fractions=[],D=[]
 for(let g of groupFaces(w)){
    let count=0,k=0
    for(let f of g.arr)for(let i=0;i<18;i++)for(let j=0;j<18-i;j++){
       let a=(i+.231)/18,b=(j+.416)/18
       let p=rayBlend32(f.xyz,b,1-a-b)
       let d=B.intersect(p,mul(f.n,-1),.202,test).d,h=B.intersect(p,f.n,.395,test).i<0
       if(d>.0009&&d<=.201){back++;if(d<.051)clear++}
       else if(h)over++
       n++;count++;D.push(d)
       if(h){visible++;k++}
    }
    fractions.push(k/count)
 }
 return {panes:fractions.length,n,visible,over,back,clear,min:Math.min(...fractions),hidden:fractions.filter(x=>!x).length,depth_m:quant(D,[0,.5,.95,1],7)}
}
function boundaries109(A,B,texture){
 function edges(m){
    let count=new Map()
    for(let f of planes(m))for(let j=0;j<3;j++){
       let a=f.xyz[j],b=f.xyz[(j+1)%3],key=[a,b].map(v=>v.map(x=>Math.round(x*1e5)).join('/')).sort().join('~')
       if(!count.has(key))count.set(key,[])
       count.get(key).push({a,b,i:f.f})
    }
    return new Map([...count].filter(([k,v])=>v.length===1).map(([k,v])=>[k,v[0]]))
 }
 let base=edges(A),trial=edges(B),old=[...base].filter(([k])=>trial.has(k)),newList=[...trial].filter(([k])=>!base.has(k))
 let G=scene32(B),groups={},levels=[1,2,4].map(k=>mip109(texture,k)),errors=[]
 for(let [key,{a,b,i}] of newList){
    let [x,y,z]=a,xAbs=Math.abs(x),L=Math.hypot(...sub(b,a))
    assert(Math.abs(z-b[2])<.00001,'side open '+key)
    let normal=[0,0,1],offset=0,tag='';let lo=0
    if(z===0)tag='base'
    if(z===14.3)tag='roof',normal[2]=-1
    if(z===26||z===30)tag='overhang',normal[2]=-1
    if(z===26.5||z===30.5)tag='turret'
    if(z===14.31||z===17.25){tag=z===14.31?'dormer':'chimney';normal[2]=-1;offset=z-14.3}
    if(z===5.7)tag='shelf',normal[2]=-1
    assert(tag,'unsupported '+key)
    let q=groups[tag]??={edges:0,length_m:0,samples:0,bad:0,max_m:0,masked:[0,0,0]}
    q.edges++;q.length_m+=L
    let steps=Math.ceil(L/.015)
    for(let j=0;j<=steps;j++){
       let p=plus(a,sub(b,a),j/steps)
       let hit=G.intersect(plus(p,normal,.00019),mul(normal,-1),.00027,(f,u,v,d)=>dot(f.n,normal)>.999999&&f.f!==i&&Math.abs(d-.00019)<.00001)
       if(offset>0)hit=G.intersect(plus(p,normal,offset+.00019),mul(normal,-1),.00027,(f,u,v,d)=>dot(f.n,normal)>.999999&&Math.abs(d-.00019)<.00001)
       q.samples++
       if(hit.i<0){q.bad++;if(errors.length<5)errors.push([tag,i,nd(p,4)])}
       else{
         q.max_m=Math.max(q.max_m,Math.abs(hit.d-.00019))
         for(let [l,t]of levels.entries())if(!filter109(t)(hit.f,hit.u,hit.v))q.masked[l]++
       }
    }
 }
 return {base:base.size,trial:trial.size,preserved:old.length,added:newList.length,groups,errors}
}
function eaves109(faces,y=8,peak=8,half=1.75){
 return faces.map(f=>{
    if(!(f.orig>=152&&f.orig<168||f.orig>=180&&f.orig<196))return f
    let xyz=f.xyz.map(([a,b,c])=>{
      let q=Math.sign(a)*5,x=a===q?a:q+Math.sign(a-q)*half
      return [x,b===8.08?(c===18.8?peak:y):b,c]
    })
    return {xyz,v:f.v,uv:f.uv}
 })
}
function design110(A,M,N){
 let d=portal109(A),q=[...d.summary.proof]
 let out=eaves109(d.out)
 let raised=[]
 for(let model of [M,N]){
    let rings=groupFaces(model),groups=[]
    for(let side of [1,-1]){
       let item=rings.find(g=>{
         let [a,b]=bbox(g),c=5*side
         return g.arr.length===8&&Math.abs(a[0]-c+1.75)<.00002&&Math.abs(b[0]-c-1.75)<.00002&&Math.abs(a[1]-8)<.00002&&Math.abs(a[2]-16.9)<.00002
       })
       assert(item,'dormer reference')
       let [lo,hi]=bbox(item)
       assert(Math.abs(hi[2]-18.8)<.00002)
       groups.push({first:item.first,lo,hi})
    }
    raised.push(groups)
 }
 let under=0,minimum=Infinity,F=planes(A).slice(144,152)
 for(let p of out.slice(0,d.out.length-d.summary.new_faces))for(let v of p.xyz)if(v[2]===14.31){
    under++
    for(let f of F)minimum=Math.min(minimum,f.w-dot(f.n,v))
 }
 assert(minimum>.00999&&under>0)
 return {out,summary:{...d.summary,raised,under,minimum}}
}
function grade109(M,A,B){
 let g=gridSpec([M,A,B]),models=[M,A,B],rows=[]
 for(let off of [[.321752,.64196],[.098,.7655],[.748,.3048],[.656,.073]]){
   let spec={...g,off},[a,b,c]=models.map(m=>topAndBottom(m,spec))
   let stats=[b,c].map(d=>{
     let count=0,diff=0,peak=0,spread=0,over=0,extra=0,loss=0,cuts=0,maxgain=0
     for(let i=0;i<a.u.length;i++){
       let x=spec.step*(i%g.W+off[0]-g.W/2),y=spec.step*(Math.floor(i/g.W)+off[1]-g.H/2)
       if(Math.abs(Math.abs(x)-5)>2.25||y<7.6||y>10.8)continue
       let r=d.u[i]-a.u[i],v=Math.abs(r)
       diff+=v;count++;peak=Math.max(peak,v);spread+=r
       if(v>1){over++;if(r>0)extra++;else loss++}
       if(v>.05)cuts++
       maxgain=Math.max(maxgain,r)
     }
     return {count,peak,maxgain,mean:diff/count,bias:spread/count,over_m2:over*g.step**2,extra,loss,cuts}
   })
   rows.push(stats)
 }
 return rows
}
function passage109(m,w){
 let B=scene32(m),V=scene32(w),test=0,glass=0,body=0,side=[],floor=[],vault=[],vaultError=[],roof=[],peaks=[]
 for(let i=0;i<79;i++){
    let x=-2.046+4.092*i/78,h=height109(x)
    for(let j=0;j<26;j++)for(let s of [1,-1]){
       let p=[x,-11.85*s,.09+j*(h-.155)/25],d=[0,s,0]
       if(B.intersect(p,d,23.7).i!==-1)body++
       if(V.intersect(p,d,23.7).i!==-1)glass++
       test++
    }
 }
 for(let i=0;i<41;i++)for(let j=0;j<19;j++)for(let s of [1,-1])side.push(B.intersect([0,-10.69+21.245*i/40,.221+j*2.844/18],[s,0,0],2.5).d)
 for(let i=0;i<6;i++)for(let j=0;j<9;j++)floor.push(1-B.intersect([-1.96+3.92*i/5,-10.64+21.115*j/8,1],[0,0,-1],2).d)
 for(let x of [-2.04,-1.6,-.72,0,.72,1.6,2.04])for(let j=0;j<8;j++){
    let z=1+B.intersect([x,-10.71+21.2*j/7,1],[0,0,1],6).d
    vaultError.push(Math.abs(z-height109(x)));if(x===0)vault.push(z)
 }
 for(let [x,y]of [[-7.2,-4.6],[0,-5.2],[7.2,-4.6],[-8.,5.3],[8.,5.3],[-5.,9.1],[5.,9.1]])peaks.push(46-B.intersect([x,y,46],[0,0,-1]).d)
 for(let j=0;j<578;j++)roof.push(43-B.intersect([-10.568+21.136*j/577,5.3,43],[0,0,-1]).d)
 let through=0,depth=0,missing=0,post=0
 for(let i=0;i<41;i++)for(let j=0;j<127;j++)for(let s of [-1,1]){
    let q=[s*(2.10025+.1995*i/40),-11.387,.60032+(3.1396-.60032)*j/126]
    let a=B.intersect(q,[0,1,0],1),b=B.intersect([q[0],-10.80017,q[2]],[0,-1,0],1)
    through++
    if(a.i<0||b.i<0)missing++
    if(a.i>=0&&b.i>=0)depth=Math.max(depth,Math.abs(a.d-.187),Math.abs(b.d-.39983))
    if(Math.abs(a.d-.187)<.00006&&Math.abs(b.d-.39983)<.00006)post++
 }
 let rng=a=>[a.length,Math.min(...a),Math.max(...a)]
 return {test,body,glass,side:rng(side),floor:rng(floor),vault:rng(vault),vaultError:rng(vaultError),peaks,roof:[roof.length,...quant(roof,[.5],7)],posts:{through,post,missing,depth}}
}
function prominence109(models){
 let [N,M,A,B]=models.map(v=>scene32(v))
 function match(r,side){
    let errors=[[],[],[]],miss=[0,0,0,0],points=0,recess=0,normal=0,prom=0,at=[],same=0
    let max=0
    for(let i=0;i<=r[0];i++)for(let j=0;j<=r[1];j++){
      let [x,z]=[r[2]+i*(r[3]-r[2])/r[0],r[4]+j*(r[5]-r[4])/r[1]]
      if(!side&&Math.abs(x)<2.1&&z<height109(x))continue
      let p=side?[2.413*side,x,z]:[x,-11.61,z],d=side?[-side,0,0]:[0,1,0]
      let h=[N,M,A,B].map((T,i)=>{
         let a=T.intersect(p,d,side?1.6:1.5,f=>dot(f.n,d)<-.00001)
         if(a.i<0){miss[i]++;return null}
         return a.d
      })
      points++
      if(h[1]===null)continue
      if(Math.abs(h[1]-(side?.113:.41))<.00004)normal++
      if(Math.abs(h[1]-.63)<.00004)recess++
      if(h[1]>.47&&h[0]!==null&&h[1]-h[0]>.02)prom++
      for(let [k,l]of [0,2,3].entries())if(h[l]!=null)errors[k].push(Math.abs(h[l]-h[1]))
      if(h[3]!=null&&Math.abs(h[3]-h[1])>max){max=Math.abs(h[3]-h[1]);at=[x,z,...h]}
    }
    return {side,points,miss,normal,recess,prom,trial_peak:at,near_prior_trial:errors.map(v=>({count:v.length,over_40um:v.filter(d=>d>.00004).length,over_15cm:v.filter(d=>d>.15).length,q:v.length?quant(v,[0,.5,.95,1],8):[],mean:v.length?v.reduce((a,b)=>a+b,0)/v.length:null}))}
 }
 return [match([452,160,-2.29973,2.29965,.60042,5.69953],0),...[1,-1].map(s=>match([39,124,-11.19977,-10.80021,.60101,5.69916],s))]
}
function battlements109(M,F,tex){
 let R=[],a=scene32(M),b=scene32(F),test=filter109(tex)
 for(let [c,y,z,n]of [[-7.2,-9.9,26.5,6],[0,-11.1,30.5,8],[7.2,-9.9,26.5,6]]){
   for(let t of [y,.4]){
      let blocks=Array.from({length:n},(_,i)=>c+(i-(n-1)/2)*1.2),gaps=blocks.slice(1).map((v,i)=>(v+blocks[i])/2),scan=[]
      for(let j=0;blocks[0]-.297+j*.035<blocks.at(-1)+.292;j++)scan.push(blocks[0]-.297+j*.035)
      let summary={c,t,z}
      for(let [k,list] of Object.entries({blocks,gaps,scan})){
       let q=[]
       for(let [Y,Z,d] of [[t-.027,z+.623,[0,1,0]],[t+.327,z+.626,[0,-1,0]],[t+.15,z+.83,[0,0,-1]]]){
         let D=list.map(x=>[a.intersect([x,Y,Z],d,.13).i>=0,b.intersect([x,Y,Z],d,.13,test).i>=0])
         q.push({N:D.length,solid:D.filter(v=>v[1]).length,agree:D.filter(v=>v[0]===v[1]).length,runs:[0,1].map(j=>D.filter((v,i)=>v[j]&&(i===0||!D[i-1][j])).length)})
       }
       summary[k]=q
      }
      R.push(summary)
   }
 }
 return R
}
function audit109(models,win,base,local){
 let [N,M,A,B]=models
 let ring=[-35,-12,0,7,19,37,62,84].flatMap(el=>Array.from({length:12},(_,j)=>({az:j*30,el,origin:[0,0,20],w:58,W:366,H:345})))
 let cut=(u,v)=>sample52(base,u,v,3)<=127.5
 let tally={pixels:0,delta:0,portal:0,away:0,lost:0,gained:0,nearer:0,farther:0,
   window:0,back:[0,0],leak:[0,0],dormers:0,lossInside:0}
 let alt=[],examples=[]
 function add(back,screen,j,cam){
   let n=0,lost=0
   for(let i=0;i<screen.depth.length;i++)if(back.depth[i]>screen.depth[i]+.0002){n++;if(screen.ids[i]<0)lost++}
   tally.back[j]+=n;tally.leak[j]+=lost
   return [n,lost]
 }
 let rows=[]
 for(let [k,c] of ring.concat(local).entries()){
    let cam=camera34(c),W=screen52(win,cam,{front:true})
    let raw=m=>screen52(m,cam,{front:true,cut})
    let a=raw(A),b=raw(B)
    let occlusion=[add(screen52(A,cam,{cut}),a,0,cam),add(screen52(B,cam,{cut}),b,1,cam)]
    let row={az:c.az,el:c.el,occlusion,changed:0,away:0}
    for(let i=0;i<a.depth.length;i++){
      let x=a.depth[i],y=b.depth[i]
      if(x===-Infinity&&y===-Infinity)continue
      tally.pixels++
      if(Math.abs(x-y)<.00004)continue
      tally.delta++;row.changed++
      if(W.depth[i]>x+.0007!==W.depth[i]>y+.0007)tally.window++
      if(y===-Infinity)tally.lost++
      else if(x===-Infinity)tally.gained++
      else if(y>x)tally.nearer++
      else tally.farther++
      let p=plus(plus(plus(cam.origin,cam.x,((i%cam.W+.421)/cam.W-.5)*cam.w),cam.y,((Math.floor(i/cam.W)+.637)/cam.H-.5)*cam.h),cam.view,Math.max(x,y))
      if(Math.abs(p[0])<=2.3001&&p[1]>=-11.2001&&p[1]<=-10.7999&&p[2]>=.5999&&p[2]<=5.7001)tally.portal++
      else if(Math.abs(Math.abs(p[0])-5)<=1.75005&&p[1]>=7.99995&&p[1]<=10.50005&&p[2]>=14.30995&&p[2]<=18.80005){tally.dormers++;if(y===-Infinity||y<x)tally.lossInside++}
      else{tally.away++;row.away++;if(examples.length<10)examples.push({k,p,a:a.ids[i],b:b.ids[i],d:y-x})}
    }
    if((k<ring.length&&k%3===0)||k>=ring.length){
       let s=[M,A,B].map((m,j)=>({body:j?j===1?a:b:screen52(m,cam,{front:true}),windows:W}))
       let stats=w=>s.slice(1).map(v=>screen35(s[0],v,w))
       alt.push({k,body:stats(false),window:stats(true)})
    }
    rows.push(row)
 }
 return {tally,ring:ring.length,local:local.length,rows,examples,standard:summarizeViews35(alt.slice(0,32)),details:summarizeViews35(alt.slice(32)),alt}
}
function locate109(B,t,list){
 let cut=(u,v)=>sample52(t,u,v,3)<=127.5
 let group=groupFaces(B),tags=group.flatMap(g=>g.arr.map(f=>[f.f,g.first])),lookup=new Map(tags)
 let all={},sides={}
 for(let c of list){
    let cam=camera34(c),a=screen52(B,cam,{cut}),b=screen52(B,cam,{cut,front:true})
    for(let i=0;i<a.depth.length;i++){
       if(a.depth[i]<=b.depth[i]+.0002)continue
       let id=a.ids[i],g=lookup.get(id)
       let q=all[g]??={N:0,leak:0,near:0,side:{},faces:{}}
       q.N++
       if(b.ids[i]<0)q.leak++
       if(b.depth[i]>a.depth[i]-.01)q.near++
       q.faces[id]=(q.faces[id]||0)+1;q.side[c.el]=(q.side[c.el]||0)+1
    }
 }
 return all
}
function footprint109(M,A,B,tex){
 let mid=planes(M)
 A.mask=prepareMask(A,tex)
 B.mask=prepareMask(B,tex)
 let grid=gridSpec([M,A,B]),old=exterior108(M,A,1.2001),after=exterior108(M,B,1.2001)
 let walls=contour108(),slices=[],traits=new Map()
 let maps=[M,A,B].map(scene=>scene32(scene))
 function projected(z){
   let n=0,miss=[0,0,0],over=[0,0],over15=[0,0],peak=[0,0],sum=[0,0],hits=[0,0],loc=[null,null]
   let filter=filter109(tex)
   for(let e of walls){
      let steps=Math.ceil(Math.sqrt(e.l)/.018),D=[-e.n[0],-e.n[1],0]
      for(let j=0;j<steps;j++){
         let t=(j+.397)/steps,p=[e.x+e.v*t,e.y+e.w*t,z]
         let v=maps.map((T,l)=>{
            let q=T.intersect(plus(p,D,-.469),D,.50,(f,a,b)=>dot(f.n,D)<-.00001&&(!l||filter(f,a,b)))
            if(q.i<0){miss[l]++;return null}
            return q.d
         })
         n++
         for(let j=0;j<2;j++){
            if(v[0]===null||v[j+1]===null)continue
            let d=Math.abs(v[0]-v[j+1]);hits[j]++;sum[j]+=d
            if(d>.05)over[j]++
            if(d>.15)over15[j]++
            if(d>peak[j]){peak[j]=d;loc[j]=[e.f,...p,...v]}
         }
      }
   }
   return {z,n,miss,hits,over,over15,peak,loc,average:sum.map((v,i)=>v/hits[i])}
 }
 for(let z of [.0993,.5971,.6029,1.2001,1.6193,2.5309,3.101])slices.push(projected(z))
 let pts={}
 for(let k of ['other','corner','masked']){
   let h=after.medium.bins[k]
   if(!h)continue
   let [x,y,i]=h.peak,F=mid[i],g=groupFaces(M).find(g=>g.arr.includes(F))
   pts[k]={peak:[x,y,i],xyz:F.xyz,group:g?bbox(g):null}
 }
 let survey=gridSurvey([M,A,B],grid,true)
 return {old,after,slices,pts,grid,survey,direct:gridSurvey([M,B,A],grid,true)[0]}
}
function measure35(info,get,texture){
 const N=get(0),M=get(1),A=get(2),B=get(2,'',true),W=[0,1,2].map(i=>get(i,'_Win')),panes=[...W,W[2]],bodies=[N,M,A,B],tex=texture('BaseColor')
 const expected=design110(A,M,N),design=expected.summary,match=recheck67(expected.out,B)
 let uv=[A,B,...W].map(aq72)
 assert(uv.every(a=>Object.values(a).every(v=>!v.zeros&&!v.inv&&!v.intersections&&!v.small)),'UV face')
 assert(W.every(t=>t.q.length===W[0].q.length&&t.q.every((q,j)=>q===W[0].q[j])),'window UVs')
 let geometry=W.map(w=>Math.max(...planes(w).flatMap((f,j)=>f.xyz.map((q,k)=>Math.hypot(...sub(q,planes(W[0])[j].xyz[k]))))))
 assert(Math.max(...geometry)<.00005,'window placement')
 let cross=bodies.map((m,j)=>segments52(m,panes[j])),contact=bodies.map(compactContact67)
 assert(!contact[3].same_count&&cross[3].length===0,'body contact')
 let open=boundaries109(A,B,tex)
 assert(open.preserved===60&&open.base===60&&open.added===74&&!open.errors.length&&Object.values(open.groups).every(q=>!q.bad&&q.masked.every(k=>!k)),'covered edges')
 let trip=bodies.map((m,j)=>passage109(m,panes[j]))
 for(let p of trip)assert(!p.glass&&!p.body&&p.test===4108&&p.floor[0]===54&&Math.max(...p.floor.slice(1).map(Math.abs))<.00003&&p.vaultError[2]<.00003&&p.side[0]===1558&&Math.max(...p.side.slice(1).map(v=>Math.abs(v-2.1)))<.00003&&Math.abs(p.roof[1]-18.275)<.00003,'vault')
 assert(trip[3].posts.post===10414,'jamb support')
 let reuse=prominence109(bodies)
 assert(reuse.every(s=>s.miss[3]===0&&!s.near_prior_trial[2].over_40um),'projection')
 let coverage=bodies.map((m,j)=>win109(m,panes[j],null)),mips=[]
 for(let k of [1,2,4]){
   let t=mip109(tex,k),before=win109(A,W[2],t),after=win109(B,W[2],t),rows=battlements109(M,B,t)
   assert(!after.hidden&&!after.over&&after.clear===17784&&after.n===17784&&after.visible===before.visible&&after.panes===52,'alpha coverage')
   assert(rows.every(r=>r.blocks.every(q=>q.solid===q.N&&q.agree===q.N)&&r.gaps.every(q=>!q.solid&&q.agree===q.N)),'battlements')
   mips.push({factor:k,before,after,rows})
 }
 let local=info.cameras.flat()
 let shade=audit109(bodies,W[2],tex,local)
 let ring=[-35,-12,0,7,19,37,62,84].flatMap(el=>Array.from({length:12},(_,j)=>({az:j*30,el,origin:[0,0,20],w:58,W:366,H:345})))
 let residual=locate109(A,tex,ring.concat(local)),shells=Object.keys(residual).map(Number)
 assert(shells.length===6&&shells.every(v=>[220,230,310,320,406,416].includes(v)),'unexpected backface')
 let section=footprint109(M,A,B,tex),eaves=grade109(M,A,B)
 assert(!section.survey[1].m2.lower_gt_5cm&&!section.survey[1].m2.lowChanges,'ground change')
 assert(eaves.every(([a,b])=>b.mean<a.mean&&b.over_m2<a.over_m2),'dormer envelope')
 assert(section.slices.every(r=>!r.miss[2])&&section.slices[3].over15[1]===0,'street')
 assert(!shade.tally.lost&&!shade.tally.away&&!shade.tally.window&&!shade.tally.farther,'exterior drift')
 assert(shade.rows.every(r=>r.occlusion[0].join()===r.occlusion[1].join()),'backface visibility')
 assert(section.direct.m2.roof_gt_1m<section.survey[0].m2.roof_gt_1m,'roof sample')
 return {design,match,uv,geometry,cross,contact,open,trip,reuse,coverage,mips,shade,residual,section,eaves}
}
function standardTail(d,doc){
 let end=doc.nodes.at(-1).end,at=end+(doc.version>=7500?25:13),base=at+20,pad=16-base%16
 assert(d.length===base+pad+140&&u32(d,d.length-140)===doc.version,'FBX padding')
 assert(d.subarray(end,at).every(x=>x===0)&&d[at]===250&&d[at+1]===188&&d[at+15]===126)
 assert(d.subarray(at+16,d.length-140).every(x=>x===0),'footer fill')
 return pad
}
function file35(f,trial=false){
 const meta=trial?report.final:report.original
 assert(meta[f]&&f.split(/[\\/]/).length===1,'not listed')
 const bytes=loadData(join(root[trial?1:0],report.key,f))
 assert(shaFile(bytes)===meta[f],'wrong file '+f)
 return bytes
}
function source35(l,layer='',trial=false){
 const f=report.base+['','_LOD1','_LOD2'][l]+layer+'.fbx'
 const bytes=file35(f,trial),sha=shaFile(bytes)
 let ref=report.source_readback[f],w=trial?report.changed[f]:null
 const expected=w?w.uv_sha256:ref.uv_sha
 if(w)ref={...ref,bounds:w.bounds_m,triangles:w.triangles,bytes:w.bytes,sha}
 assert(sha===ref.sha&&bytes.length===ref.bytes)
 const records=readMesh(bytes)
 assert(records.length===1&&records[0].doc.version===ref.version)
 let m=oriented33({...records[0],bytes,ref,sha,f})
 assert(shaFile(new Uint8Array(new Float32Array(m.q).buffer))===expected&&m.t.length===3*ref.triangles,'array '+f)
 check35(images34(m),ref.images,'image names')
 if(w)standardTail(bytes,m.doc)
 if(w)check35(geoaudit33(m),w,'model '+f)
 return m
}
function texture35(tag,trial=false,near=false){return png34(file35(report.base+(near?'_':'_LOD2_')+tag+'.png',trial))}
function start35(){
 for(let f of Object.keys(report.final)){
  if(f.endsWith('.fbx')){
    let ext=f.slice(report.base.length,-4),l=ext.startsWith('_LOD2')?2:ext.startsWith('_LOD1')?1:0
    let layer=ext.replace(/^_LOD[12]/,'')
    source35(l,layer)
    if(report.changed[f])source35(l,layer,true)
    else file35(f,true)
  }else {file35(f);file35(f,true)}
 }
 let result=measure35(report,source35,texture35)
 check35(result,report.test,'evidence')
 let proof=verifyViews55(report,source35,texture35,k=>{
   assert(/^[A-Za-z]+$/.test(k))
   let svg=readFileSync(new URL('./views/'+k+'.svg',import.meta.url),'utf8')
   let data=svg.match(/data:image\/png;base64,([A-Za-z0-9+/=]+)/)
   return png34(new Uint8Array(Buffer.from(data[1],'base64')))
 })
 console.log(JSON.stringify(proof))
 console.log(JSON.stringify({key:report.key,sha256:Object.values(report.changed).map(x=>x.sha256),offline:true,blender:'separate',game:'separate'}))
}
start35()
