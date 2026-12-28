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
function visibleLoss34(m,cut,spec){
 let active=new Set(cut),drop={faces:planes(m).filter(g=>active.has(g.f))},left={faces:planes(m).filter(g=>!active.has(g.f))},results=[]
 for(let cam of spec){
    let camera=camera34(cam)
    let a=raster34(drop,camera,{front:true}),b=raster34(left,camera,{front:true}),loss=0,area=0,flat=0,worst=0,change={},missing=0
    for(let i=0;i<a.ids.length;i++)if(a.ids[i]>=0){
       area++
       let d=a.depth[i]-b.depth[i];if(d>1.e-5){loss++;let f=a.ids[i];change[f]=(change[f]||0)+1;if(!isFinite(d))missing++;else worst=Math.max(d,worst)}
       else if(Math.abs(d)<.00001)flat++
    }
    results.push({az:cam.az,el:cam.el,cover:area,loss,missing,flat,worst,change})
 }
 return results
}
function contact34(m,mode='both'){
 let e=new Map(),q=planes(m)
 for(let f of q)for(let j=0;j<3;j++){
   let p=f.xyz[j],r=f.xyz[(j+1)%3],a=nd(p,5).join('/'),b=nd(r,5).join('/'),k=a<b?a+'|'+b:b+'|'+a
   if(!e.has(k))e.set(k,[]);e.get(k).push([f.f,p,r,a<b?1:-1])
 }
 return [...e.values()]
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
function planeSet34(m,layer){
 let fs=planes(m),ts=val(m.g,'LayerElementTangent/Tangents'),bs=val(m.g,'LayerElementBinormal/Binormals')
 return fs.map(f=>[f.xyz,f.uv,face33(m,f).nrm,ts&&Array.from(ts.subarray(9*f.f,9*(f.f+1))),bs&&Array.from(bs.subarray(9*f.f,9*(f.f+1)))])
}
function keep34(m,b,removed,start=0){
 let ids=new Set(removed),old=planeSet34(m).filter((_,i)=>!ids.has(i)),next=planeSet34(b).slice(start,start+old.length)
 assert(old.length===next.length&&old.every((g,i)=>JSON.stringify(g)===JSON.stringify(next[i])),'retained array change')
 return old.length
}
function images34(m) {
 let refs=new Set()
 function walk(n){
   for(let s of n.props||[])if(typeof s==='string'&&s.toLowerCase().endsWith('.png')){assert(!s.includes('\\')&&!s.includes('/'),'absolute image');refs.add(s)}
   for(let v of n.nodes||[])walk(v)
 }
 walk(m.doc);return [...refs].sort()
}
function range34(x1,x2,n){return Array.from({length:n},(_,i)=>x1+(x2-x1)*(i+.5)/n)}
function back34(m,w,d=8){
 let s=scene32(m),pts=[],flat=0,no=0,min=Infinity,max=0,dirs=[],snapped=0
 for(let g of planes(w)){
   for(let i=0;i<d;i++)for(let j=0;j<d-i;j++){
      let u=(i+.3333333)/d,v=(j+.3333333)/d,p=rayBlend32(g.xyz,u,v)
      let q=s.intersect(p,mul(g.n,-1),2.1)
      let front=s.intersect(p,g.n,.7)
      if(q.i===-1)no++;else{
        min=Math.min(q.d,min);max=Math.max(q.d,max);pts.push(q.d);if(q.d<.001)flat++
      }
      if(front.i!==-1)snapped++
      dirs.push(q.i<0?null:+q.d.toFixed(6))
   }
 }
 return {data:dirs,summary:{positions:dirs.length,gap_m:quant(pts,[0,.05,.5,.95,1],7),lt1mm:flat,missing:no,forward_70cm:snapped}}
}
function pairedBack34(a,b,wa,wb,degree=8){
 let x=back34(a,wa,degree),y=back34(b,wb,degree)
 let changes=0,diffs=[]
 if(x.data.length===y.data.length)for(let [j,v]of x.data.entries()){let u=y.data[j];if(v!=null&&u!=null&&Math.abs(u-v)>.00001){diffs.push(u-v);changes++}}
 return {original:x.summary,trial:y.summary,changed:changes,delta_m:quant(diffs)}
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
function rle35(d,compress=true){
 assert(d.length>0&&d.length<2e8)
 let fields=[Uint8Array.of(40,181,47,253,160),le32(d.length)],count=0,b=0
 function part(a,e,rle=false){
  for(let i=a;i<e;){
   let n=Math.min(131072,e-i)
   fields.push(le32((n<<3)|(rle?2:0)|(i+n===d.length?1:0)).subarray(0,3),d.subarray(i,i+(rle?1:n)))
   i+=n;count++
  }
 }
 if(compress)for(let i=0;i<d.length;){
    let j=i+1;while(j<d.length&&d[j]===d[i])j++
    if(j-i>22){part(b,i);part(i,j,true);b=j}
    i=j
 }
 part(b,d.length)
 let z=link32(fields),u=zread32(z)
 assert(u.length===d.length&&u.every((v,j)=>v===d[j]),'decode of '+count)
 return z
}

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

function maps35(m,get,start,end){
 let report={}
 for(let tag of ['BaseColor','ControlMask','Emissive','MaskMap','Normal']){
  let t=get(tag),total=0,lo=new Array(t.c).fill(255),hi=new Array(t.c).fill(0),acc=new Array(t.c).fill(0)
  for(let f of planes(m).slice(start,end)){
   let q=f.uv.map(x=>x.map(Math.f16round))
   for(let i=0;i<=12;i++)for(let j=0;j<=12-i;j++){
      let t1=t.sample(...rayBlend32(q,i/12,j/12))
      for(let k=0;k<t.c;k++){lo[k]=Math.min(lo[k],t1[k]);hi[k]=Math.max(hi[k],t1[k]);acc[k]+=t1[k]}total++
   }
  }
  report[tag]={size:[t.W,t.H,t.c],total,min:nd(lo,3),max:nd(hi,3),mean:nd(mul(acc,1/total),3)}
 }
 return report
}
function max37(a,b){let m=0;for(let i=0;i<a.length;i++)m=Math.max(m,Math.abs(a[i]-b[i]));return m}
function expand51(g,t,alternate=false){
 let a=[],loop=[],counts=[0,0],k=0
 for(let i=0;i<t.length;i++)if(t[i]<0){
    let n=i-k+1;assert(n===3||n===4,'unsupported n-gon')
    counts[n-3]++
    let order=n===3?[0,1,2]:alternate?[0,1,3,1,2,3]:[0,1,2,0,2,3]
    for(let j of order){let r=t[k+j];a.push(r<0?~r:r);loop.push(k+j)}
    k=i+1
 }
 assert(k===t.length)
 return {triangles:Int32Array.from(a),loop,counts}
}
function readPoly51(data,fields=null){
 const doc=readFBX(data,fields),ob=node(doc,'Objects'),G=ob.nodes.filter(q=>q.name==='Geometry'&&q.props[2]==='Mesh')
 assert(G.length>0,'no mesh')
 return G.map(g=>{
  let p=val(g,'Vertices'),t=val(g,'PolygonVertexIndex').slice()
  const {triangles,loop,counts}=expand51(g,t)
  let uv=node(g,'LayerElementUV'),coord=val(uv,'UV'),idx=val(uv,'UVIndex')
  assert(val(uv,'MappingInformationType')==='ByPolygonVertex'&&idx?.length===t.length,'UV domain')
  t=triangles;idx=Int32Array.from(loop.map(i=>idx[i]));let q=new Float64Array(t.length*2);for(let i=0;i<idx.length;i++){q[2*i]=coord[2*idx[i]];q[2*i+1]=coord[2*idx[i]+1]}
  let m=ob.nodes.find(v=>v.name==='Model'&&v.props[2]==='Mesh')
  const props=x=>Object.fromEntries((node(x,'Properties70')?.nodes||[]).filter(n=>n.name==='P').map(v=>[v.props[0],v.props.slice(4)]))
  let tr=props(m),settings=props(node(doc,'GlobalSettings'))
  return {doc,g,p,t,q,tr,settings,idx,loop,counts}
 })
}


function stand51(){
 return [
 {kind:'upper',from:0,to:29,outer_m:25.12,inner_m:16.35,x:934,y:4,w:86,h:74,pad:5},
 {kind:'lower',from:129,to:152,outer_m:7,inner_m:2.4,x:934,y:78,w:86,h:44,pad:5}
 ]
}
function layout51(m,strip){
 let {x,y,w,h,pad,inner_m,outer_m,from,to}=strip
 let sides=[new Map,new Map],faces=planes(m).slice(from,to+1),key=p=>nd(p,4).join()
 for(let f of faces)for(let p of f.xyz){
   let side=Math.abs(p[2]-outer_m)<.00004?0:1
   if(side===1)assert(Math.abs(p[2]-inner_m)<.00004)
   sides[side].set(key(p),p)
 }
 let uv=new Map()
 for(let [j,pts] of sides.entries()){
    let arr=[...pts].sort((a,b)=>{let angle=p=>Math.atan2(p[1],p[0]-70);return angle(a[1])-angle(b[1])})
    let total=arr.length
    for(let i=0;i<total;i++){
       let pos=i===0?0:i===total-1?w-2*pad:22+Math.round((w-2*pad-44)*(i-1)/(total-3))
       uv.set(arr[i][0],[x+pad+pos,y+(j?h-pad:pad)])
    }
 }
 let cells=faces.map(f=>({id:f.f,uv:f.xyz.map(p=>uv.get(key(p)))}))
 let area=cells.reduce((v,g)=>v+Math.abs(ar(g.uv))/2,0)
 assert(Math.abs(area-(w-2*pad)*(h-2*pad))<1e-5,'cover '+area)
 return cells
}
function standChanges51(m,layout){
 let changed=new Map()
 for(let box of layout)for(let c of layout51(m,box))changed.set(c.id,c.uv.map(p=>mul(p,1/1024)))
 return changed
}
function plate51(m,config){
 let {W,H,origin,w,h,off}=config
 let upper=raster34(m,camera34({W,H,w,h,origin,az:0,el:90}),{off})
 let lower=raster34(m,camera34({W,H,w,h,origin,az:0,el:-90}),{off:[off[0],1-off[1]]})
 return {upper,lower}
}
function stratify51(list,config,sets){
 let {W,H,origin,w,h}=config,cell=(w/W)*(h/H),layers=list.map(m=>plate51(m,config)),rows=[]
 for(let [i,j]of [[0,1],[1,2],[0,2]]){
    let a=layers[i],b=layers[j],cats={},bands=[],peak=[],minAbs=[],loErr=[],hiErr=[],depths=[]
    let note=(k,n=1)=>cats[k]=(cats[k]||0)+n
    for(let y=0;y<H;y++)for(let x=0;x<W;x++){
       let p=x+y*W,q=x+(H-1-y)*W,old=a.upper.depth[p],now=b.upper.depth[p],before=-a.lower.depth[q],after=-b.lower.depth[q]
       if(!isFinite(old)&&!isFinite(now))continue
       if(!isFinite(old)){note('appears');continue}
       if(!isFinite(now)){note('absent');continue}
       if(!isFinite(before)||!isFinite(after)){note('one_sided');continue}
       let low=Math.abs(before-after),high=Math.abs(old-now)
       note('shared');loErr.push(low);hiErr.push(high)
       if(high>1)note('top_gt_1')
       if(old>2&&now>2&&high>1)note('roof_gt_1')
       if(Math.min(before,after)<=.05)note('either_low')
       if(Math.max(before,after)<=.05)note('both_low')
       if(Math.min(before,after)<=.05&&Math.max(before,after)>.05)note('low_crossing')
       if(low<=.05)continue
       note('bottom_gt_5cm')
       let category=Math.min(before,after)>.05?'both_above':Math.max(before,after)<=.05?'both_at_or_below':'different_sides'
       note(category)
       if(Math.max(old,now)<.2)note('thin_site')
       let bface=b.lower.ids[q],f=planes(list[j])[bface],typ=Math.abs(f.n[2])<.01?'wall':Math.abs(f.n[2])>.999?'level':'slope'
       note('by_'+typ)
       if(j===2)for(let [name,ids]of Object.entries(sets||{})){if(ids.has(bface)){note(name);break}}
       if(!bands.length||bands.at(-1).delta_m<low)bands.push({delta_m:+low.toFixed(5),x:+(origin[0]+((x+config.off[0])/W-.5)*w).toFixed(4),y:+(origin[1]+((y+config.off[1])/H-.5)*h).toFixed(4),bottoms_m:nd([before,after],4),faces:[a.lower.ids[q],bface]})
    }
    const pct=v=>quant(v,[.5,.90,.95,.99,1],6)
    rows.push({pair:''+i+j,samples:cats,projected_m2:Object.fromEntries(Object.entries(cats).map(([k,v])=>[k,+(v*cell).toFixed(4)])),abs_bottom_m:pct(loErr),abs_top_m:pct(hiErr),hook:bands.at(-1)||null})
 }
 return {grid:config,rows}
}
function stratStands51(m){
 let result={}
 for(let g of groupFaces(m)){let k=['rim','inner','field','underlay'].find((t,j)=>[0,100,299,307][j]===g.first)||'remaining'
    let s=result[k]??=new Set();for(let f of g.arr)s.add(f.f)}
 return result
}
function weight51(q,p){
 let [a,b,c]=q,u=sub(b,a),v=sub(c,a),g=sub(p,a),d=u[0]*v[1]-u[1]*v[0]
 return [(v[1]*g[0]-v[0]*g[1])/d,(u[0]*g[1]-u[1]*g[0])/d]
}
function castStand51(mid,trial,texture,strip,scale=2,trace=false){
 let ref=scene32(mid),fl=planes(trial),cfg=layout51(trial,strip),x0=strip.x+strip.pad,y0=strip.y+strip.pad,w=strip.w-2*strip.pad,h=strip.h-2*strip.pad
 let info={total:0,hit:0,miss:0,empty:0,side:0,upper:0,other:0,large:0,maxOffset:0,first:{},alphaEmpty:0},rays=[],tint={},sizes=[]
 for(let row=0;row<h;row++)for(let col=0;col<w;col++){
   let bucket=[]
   for(let dy=0;dy<scale;dy++)for(let dx=0;dx<scale;dx++){
     let x=x0+col+(dx+.5)/scale,y=y0+row+(dy+.5)/scale,id=0,t=0,v=0,found=false
     for(let c of cfg){
        let g=weight51(c.uv,[x,y])
        if(g[0]<-1e-7||g[1]<-1e-7||g[0]+g[1]>1.0000001)continue
        id=c.id;t=g[0];v=g[1];found=true;break
     }
     assert(found,'UV miss')
     let f=fl[id],pos=rayBlend32(f.xyz,t,v),norm=f.n,origin=plus(pos,norm,1.1)
     let a=ref.intersect(origin,mul(norm,-1),2.35,g=>dot(g.n,norm)>.05&&g.n[2]>=-.015)
     info.total++
     if(a.i<0){info.miss++;continue}
     let offset=1.1-a.d,fn=a.f.n,uv=rayBlend32(a.f.uv,a.u,a.v),color=texture.sample(...uv).map(Math.round)
     let type=fn[2]>.98?'upper':fn[2]<.04?'side':'other'
     if((color[3]??255)<245)info.alphaEmpty++
     if(Math.abs(offset)>1)info.large++
     info.hit++;info[type]++;info.maxOffset=Math.max(info.maxOffset,Math.abs(offset))
     let c=color.slice(0,3).join(',')
     tint[c]=(tint[c]||0)+1
     let n=unit(rayBlend32(face33(trial,f).nrm,t,v)),[s,r]=frame33(f.xyz,f.uv,n)
     let normal=[dot(s,fn),dot(r,fn),dot(n,fn)]
     bucket.push({id,a:a.i,uv,normal,color,offset,type})
   }
   if(!bucket.length)info.empty++
   rays.push(bucket)
 }
 return {w,h,rays,info,tint}
}
function frame33(xyz,q,n){
 let e=sub(xyz[1],xyz[0]),f=sub(xyz[2],xyz[0]),u=sub(q[1],q[0]),v=sub(q[2],q[0])
 let det=u[0]*v[1]-u[1]*v[0];assert(Math.abs(det)>=1e-12,'singular map')
 let tx=mul(sub(mul(e,v[1]),mul(f,u[1])),1/det),ty=mul(sub(mul(f,u[0]),mul(e,v[0])),1/det)
 n=unit(n)
 let tangent=unit(plus(tx,n,-dot(tx,n))),b=unit(cross(n,tangent)),hand=Math.sign(dot(ty,b))
 assert(hand&&Math.hypot(...tangent)>.999999,'singular basis')
 return [tangent,mul(b,hand)]
}

function standTexels51(cast,box,role){
 let rows=cast.rays,keep=b=>b.filter(s=>s.color[0]===188&&s.color[1]===177&&s.color[2]===153||s.color[0]===135&&s.color[1]===129&&s.color[2]===114)
 let cc=role==='Normal'?3:4,{x,y,w,h,pad}=box,pixels=new Uint8Array(w*h*cc)
 let actual=[],stats={texels:rows.length,step_samples:0,plain_fallback:0,wall_excluded:0}
 for(let bucket of rows){
   let data=keep(bucket),color=null;stats.step_samples+=data.length;stats.wall_excluded+=bucket.length-data.length
   if(!data.length)stats.plain_fallback++
   if(role==='MaskMap')color=[0,0,0,56]
   else if(role==='BaseColor')color=data.length?data[0].color.map((v,j)=>Math.round(data.reduce((a,t)=>a+t.color[j],0)/data.length)):[188,177,153,255]
   else if(role==='Normal'){
      let vector=data.reduce((a,t)=>add(a,t.normal),[0,0,0])
      if(!data.length)vector=[0,0,1]
      assert(vector[2]>0)
      color=unit(vector).map(v=>Math.round(127.5*(1+v)))
   }else throw Error('wrong panel map')
   actual.push(color)
 }
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    let a=Math.min(cast.w-1,Math.max(0,i-pad)),b=Math.min(cast.h-1,Math.max(0,j-pad))
    pixels.set(actual[b*cast.w+a],(j*w+i)*cc)
 }
 return {x,y,w,h,pixels,stats}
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
 let remaining=0,rows=new Int32Array(W),best=null,bins=[]
 for(let y=0;y<W;y++){
   let stack=[]
   for(let i=0;i<=W;i++){
    let h=i===W?0:(used[i+W*y]?0:1+rows[i])
    if(h)remaining++;if(i<W)rows[i]=h
    let start=i
    while(stack.length>0&&h<stack[stack.length-1][1]){
       let [x,t]=stack.pop(),a=(i-x)*t
       start=x
       if(!best||best.area<a)best={x,y:y+1-t,w:i-x,h:t,area:a}
       if(t>=64&&i-x>=48)bins.push({x,y:y+1-t,w:i-x,h:t,area:a})
    }
    if(!stack.length||h>stack[stack.length-1][1])stack.push([start,h])
   }
 }
 return {remaining,best,bins,used}
}
function testStand51(ref,old,trial,texture){
 let a=planes(old),b=planes(trial),plan=stand51(),changed=standChanges51(old,plan),occ=space38(old,1024,8),reserved=0
 assert(a.length===b.length&&a.length===500)
 for(let t of a){
   let q=b[t.f]
   check35(t.xyz,q.xyz,'no moved triangle')
   check35(face33(old,t).nrm,face33(trial,q).nrm,'face normals')
   check35(changed.get(t.f)||t.uv,q.uv,'chart')
   if(changed.has(t.f))assert(ar(t.uv)*ar(q.uv)>0&&q.uv.flat().every(x=>Math.f16round(x)===x),'FP16 or sign')
 }
 for(let box of plan)for(let i=box.x;i<box.x+box.w;i++)for(let j=box.y;j<box.y+box.h;j++){
    assert(!occ.used[i+1024*j],'overlap with existing chart or gutter')
    occ.used[i+1024*j]=1;reserved++
 }
 let base=texture('BaseColor',false,true)
 let layers=plan.map(c=>castStand51(ref,trial,base,c,4)),channels={},stats=[]
 for(let role of ['BaseColor','MaskMap','Normal','ControlMask','Emissive']){
    let p=texture(role),q=texture(role,true),diff=0,expected=p.colors.slice()
    assert(p.W===1024&&p.H===1024&&p.W===q.W&&p.H===q.H&&p.c===q.c)
    if(['BaseColor','MaskMap','Normal'].includes(role))for(let [i,box]of plan.entries()){
       let {x,y,w,h,pixels,stats:detail}=standTexels51(layers[i],box,role)
       if(role==='BaseColor')stats.push({...detail,...layers[i].info})
       for(let j=0;j<h;j++)expected.set(pixels.subarray(j*w*p.c,(j+1)*w*p.c),((1023-y-j)*1024+x)*p.c)
    }
    for(let i=0;i<expected.length;i++){assert(expected[i]===q.colors[i],'outside changes or baking mismatch');if(p.colors[i]!==expected[i])diff++}
    let census=0,range=[new Array(q.c).fill(256),new Array(q.c).fill(-1)]
    for(let j of changed.keys())for(let i=0;i<5;i++)for(let k=0;i+k<5;k++){
       let u=p.sample(...rayBlend32(a[j].uv,(i+.33)/5,(k+.33)/5))
       let v=q.sample(...rayBlend32(b[j].uv,(i+.33)/5,(k+.33)/5))
       for(let c=0;c<q.c;c++){
          range[0][c]=Math.min(range[0][c],v[c]);range[1][c]=Math.max(range[1][c],v[c])
          if(!['Normal','BaseColor'].includes(role))assert(Math.abs(u[c]-v[c])<1e-4,'material slot '+role)
       }
       if(role==='BaseColor')assert(v[3]>254.99)
       census++
    }
    channels[role]={diff,census,range:range.map(t=>nd(t,4))}
 }
 assert(stats.every(t=>t.empty===0&&t.plain_fallback===0))
 return {charts:plan,reserved,stats,channels}
}
function hold51(mid,prior,trial,texture){
 let sc=scene32(mid),u=texture('BaseColor',false,true)
 let a=[false,true].map(t=>[texture('BaseColor',t),texture('Normal',t)])
 let stats=[]
 for(let strip of stand51()){
    let seen=0,skip=0,risers=0,wall=0,above=0,abs=[0,0],sq=[0,0],dep=[0,0],tint=[0,0],mae=[0,0],lit=0,ident=0,crossed=0
    for(let id=strip.from;id<=strip.to;id++){
       let x=planes(prior)[id],y=planes(trial)[id],normals=face33(trial,y).nrm
       let count=0,total=0
       for(let i=0;i<24;i++)for(let j=0;i+j<24;j++){
          let t=(i+.367)/24,v=(j+.281)/24,p=rayBlend32(y.xyz,t,v),h=sc.intersect(plus(p,y.n,1.1),mul(y.n,-1),2.35,g=>dot(g.n,y.n)>.05&&g.n[2]>=-.015)
          if(h.i<0){skip++;continue}
          let color=u.sample(...rayBlend32(h.f.uv,h.u,h.v)).map(Math.round)
          if(!['188,177,153','135,129,114'].includes(color.slice(0,3).join())){wall++;continue}
          seen++;let w=y.area/300;lit+=w
          if(h.f.n[2]>.98)above++
          if(h.f.n[2]<.04)risers++
          let n=unit(rayBlend32(normals,t,v))
          for(let [l,f] of [x,y].entries()){
             let q=rayBlend32(f.uv,t,v),rgb=a[l][0].sample(...q),map=a[l][1].sample(...q).map(r=>r/127.5-1)
             let [tx,ty]=frame33(f.xyz,f.uv,n),world=unit(plus(plus(mul(n,map[2]),tx,map[0]),ty,map[1]))
             let err=rgb.slice(0,3).reduce((c,k,b)=>c+Math.abs(k-color[b]),0)/3
             let d=Math.acos(Math.min(1,Math.max(-1,dot(world,h.f.n))))*180/Math.PI
             abs[l]+=err*w;sq[l]+=err*err*w;dep[l]+=d*w;mae[l]+=Math.abs(d)*Math.abs(d)*w
          }
       }
    }
    let avg=q=>q.map(v=>+(v/lit).toFixed(5)),rms=q=>q.map(v=>+Math.sqrt(v/lit).toFixed(5))
    stats.push({region:strip.kind,seen,skip,wall,above,risers,surface_m2:+lit.toFixed(5),RGB_MAE:avg(abs),RGB_RMSE:rms(sq),normal_deg:avg(dep),normal_RMSE:rms(mae)})
 }
 return stats
}
function measure35(info,get,texture){
 let list=[0,1,2].map(l=>get(l)),[near,mid,prior]=list,trial=get(2,'',true)
 check35(near.counts,[2244,7704],'source polygons')
 let floor=stratify51(list,info.profile,stratStands51(prior))
 let tested=testStand51(mid,prior,trial,texture)
 let hold=hold51(mid,prior,trial,texture)
 for(let q of hold)assert(q.RGB_MAE[1]<q.RGB_MAE[0]&&q.normal_RMSE[1]<q.normal_RMSE[0]&&q.normal_deg[1]<q.normal_deg[0])
 let windows=[0,1,2].map(l=>back34(list[l],get(l,'_Win'),7).summary)
 let post=back34(trial,get(2,'_Win'),7).summary
 check35(windows[2],post,'backing')
 return {source_quads:near.counts[1],floor,tested,hold,windows}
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
 const records=readPoly51(bytes)
 assert(records.length===1&&records[0].doc.version===ref.version)
 let m=oriented33({...records[0],bytes,ref,sha,f})
 assert(shaFile(new Uint8Array(new Float32Array(m.q).buffer))===expected&&m.t.length===3*ref.triangles,'array '+f)
 check35(images34(m),ref.images,'image names')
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
 console.log(JSON.stringify({key:report.key,sha256:Object.values(report.changed).map(x=>x.sha256),offline:true,blender:'separate',game:'separate'}))
}
start35()
