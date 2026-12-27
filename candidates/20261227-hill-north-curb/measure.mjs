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
if(root.length!==2)throw Error('node measure.mjs ORIGINAL_ROOT TRIAL_ROOT')
const report=JSON.parse(readFileSync(new URL('./evidence.json',import.meta.url),'utf8'))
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
const seq33=(a,b,n)=>Array.from({length:n},(_,i)=>a+(b-a)*i/(n-1))
function pier33(m){
 let F=new Map()
 for(let f of planes(m))for(let j=0;j<3;j++){
  let a=f.xyz[j],b=f.xyz[(j+1)%3],q=[nd(a,5).join(','),nd(b,5).join(',')].sort().join('/')
  if(!F.has(q))F.set(q,[]);F.get(q).push([a,b])
 }
 let open=Array.from(F.values()).filter(x=>x.length===1).map(x=>x[0]),result={}
 for(let e of open){
   let layer=''
   for(let [z,k] of [[-.012,'baluster_feet'],[.983,'baluster_tops'],[3.065,'jambs'],[22.94,'rooftop_tips'],[-.011,'north_bed']])if(e.every(p=>Math.abs(p[2]-z)<.00006))layer=k
   if(e.every(p=>Math.abs(p[1]+17.98)<.00006))layer='door'
   for(let y of [-22.2,-18.6])if(e.every(p=>Math.abs(p[1]-y)<.00006&&Math.abs(p[0])<2.651))layer='abutment_'+y
   result[layer]=(result[layer]||0)+1
 }
 return result
}
function landmark33(m,posts,win=null,far=false){
 let terrain=[],cuts=[],entry=[],slab=[],atrium=[]
 for(let x of seq33(-2.445,2.445,17))for(let y of [...seq33(-23.98,-18.48,111),-22.2005,-22.1995,-18.6005,-18.5995])terrain.push([x,y,2.6])
 for(let x of [-33,-9,-3,-2.655,2.655,3,9,33])for(let y of seq33(-22.195,-18.605,15))cuts.push([x,y,2.6])
 for(let x of [-1.62,-.88,.88,1.62])for(let z of [.017,.5,1.5,2.7])entry.push([x,-18.8,z])
 for(let x of [-33,-29,-14,0,14,29,33])for(let y of [-14,14])slab.push([x,y,25])
 for(let x of [-33,33])for(let y of [-7,0,7])slab.push([x,y,25])
 for(let x=-26;x<27;x+=2)for(let y=-8;y<9;y+=2)atrium.push([x,y,25])
 let sc=scene32(m),groups=groupFaces(m),eps=.00003
 function pins(p,expected,k=2,s=-1){
    let dir=[0,0,0];dir[k]=s
    let Z=p.map(a=>a[k]+s*sc.intersect(a,dir).d),err=Math.max(...Z.map(v=>Math.abs(v-expected)))
    assert(err<eps,'survey '+[expected,err])
    return {n:Z.length,target:expected,interval_m:quant(Z,[0,1],7),worst_error_m:+err.toFixed(8)}
 }
 let result={bridge:pins(terrain,0),trough:pins(cuts,-.62),entrance:pins(entry,-18.402,1,1),court:pins(atrium,3.60),deck:pins(slab,22.95),rooftop_seats:pins(posts.map(([x,y])=>[x+.17,y+.17,24.2]),22.95)}
 let tips=tableF(m.p,3).filter(p=>p[2]>23.94),counts=posts.map(([x,y])=>tips.filter(([u,v])=>Math.hypot(x-u,y-v)<.087).length)
 result.tips=[tips.length,quant(tips.map(p=>p[2]),[0,1],7),quant(counts,[0,1])]
 assert(posts.length===62&&counts.every(c=>c===(far?1:4))&&tips.every(v=>Math.abs(v[2]-23.95)<.00001),'tips '+result.tips)
 let rods=groups.map(g=>bbox(g)).map(([a,b])=>[...mul(add(a,b),.5).slice(0,2),a[2],b[2]]).filter(([x,y,z,t])=>Math.abs(Math.abs(x)-2.57)<.0001&&t>.95&&t<1&&z<.001)
 for(let x of [-2.57,2.57])for(let y of [-22.2,-21.05,-19.75,-18.6])assert(rods.some(p=>Math.hypot(x-p[0],y-p[1])<.00001),'pier')
 assert(rods.length===8)
 result.bridge_posts_xy_m=rods.map(p=>nd(p.slice(0,2),5))
 if(win){
   let shell=groups.find(g=>g.count===(far?68:110)&&bbox(g)[1][0]-bbox(g)[0][0]>35)
   assert(shell,'shell')
   let back=scene32({faces:shell.arr}),ws=groupFaces(win),d=[]
   assert(ws.length===270)
   for(let window of ws){
     let [a,b]=bbox(window),p=mul(add(a,b),.5),n=window.arr[0].n,dx=[-n[1],n[0],0]
     for(let h of seq33(-.56,.56,9))for(let z of seq33(-.61,.61,11)){
       let q=plus(p,dx,h);q[2]+=z;let t=back.intersect(q,mul(n,-1));d.push(t.d)
     }
   }
   assert(d.every(x=>Math.abs(x-.018)<.00005),'wall gap '+quant(d))
   result.windows={shell_first:shell.first,groups:ws.length,samples:d.length,range_m:quant(d,[0,1],7)}
 }
 return result
}
function bedTest33(ms){
 let [x0,y0]=[-38,19.799999237060547],x1=38,y1=23.5,S=ms.map(m=>scene32(m))
 let A=[[],[]],tex=[],perf=[],samples=[]
 let hits=0
 for(let k=0;k<2;k++)for(let v of S)A[k].push([])
 for(let x=x0+.027;x<x1;x+=.055)for(let y=y0+.027;y<y1;y+=.055){
   let g=Math.abs(x)<=37.7000008&&y>=20.1000004&&y<=23.2000008,o=[x,y,.117]
   let t=S.map(sc=>sc.intersect(o,[0,0,-1])),h=t.map(r=>.117-r.d)
   for(let i=0;i<S.length;i++)A[+g][i].push(h[i])
   function use(r){return rayBlend32(r.f.uv,r.u,r.v)}
   let r=use(t.at(-2)),v=use(t.at(-1))
   tex.push(Math.max(Math.abs(r[0]-v[0]),Math.abs(r[1]-v[1]))*1024)
   hits+=1
 }
 let inner=A[1],rim=A[0]
 let data=a=>({points:a[0].length,levels_m:a.map(g=>quant(g,[0,.5,1],7)),vs_mid_max_m:a.map(g=>+g.reduce((s,x,i)=>Math.max(s,Math.abs(x-a[1][i])),0).toFixed(8))})
 let r={inside:data(inner),rim:data(rim),uv_distance_1024_px:quant(tex,[0,.5,.95,1],9),points:hits}
 assert(r.inside.points===78147&&r.rim.points===14447,'count '+[r.inside.points,r.rim.points])
 return r
}
function probeUv33(a,b){
 let x0=-40,y0=-24,ref={top:[],underside:[]},Q={top:[],underside:[]}
 for(let [key,n,c,first,last] of [['top',1,.117,0,8],['underside',-1,-.15,8,16]]){
   let s=scene32({faces:planes(a).slice(0,32).filter(g=>g.n[2]*n>.9999)}),t=scene32({faces:planes(b).slice(first,last)})
   let z=0,fp=0,half=0,max=0,r=0,square=0,high=0
   let gap=[0,0,0],stat={points:0,voids:0},query=[0,0,-n]
   function level(h,fn=x=>x){return rayBlend32(h.f.uv.map(p=>p.map(fn)),h.u,h.v)}
   for(let j=0;j<384;j++)for(let i=0;i<640;i++){
      let xy=[x0+(i+.764)*.125,y0+(j+.433)*.125,c],p=s.intersect(xy,query),q=t.intersect(xy,query)
      assert((p.i<0)===(q.i<0))
      if(p.i<0){stat.voids++;continue}
      z=Math.max(z,Math.abs(p.d-q.d))
      let f=level(p),d=level(q),g=level(p,Math.fround),e=level(q,Math.fround),h=level(p,Math.f16round),k=level(q,Math.f16round)
      let error=(a,b)=>Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]))*1024
      max=Math.max(max,error(f,d));fp=Math.max(fp,error(g,e));half=Math.max(half,error(h,k))
      let o=error(f,h),u=error(d,k);gap[0]=Math.max(gap[0],o);gap[1]=Math.max(gap[1],u);gap[2]+=u-o
      r+=error(h,k);square+=error(g,e);stat.points++
   }
   assert(z<.000005&&fp<.0006&&half<.5,'coverage '+[z,fp,half])
   stat.delta_m=z;stat.raw_uv_px=max;stat.f32_uv_px=[square/stat.points,fp];stat.half_uv_px=[r/stat.points,half]
   stat.half_error_peaks_px=gap.slice(0,2);stat.half_error_mean_change_px=gap[2]/stat.points
   ref[key]=stat
 }
 return ref
}
function scatter33(a,b,H){
 const dirs=Array.from({length:16},(_,i)=>[Math.cos((i+.173)*Math.PI/8),Math.sin((i+.173)*Math.PI/8),0]),sb=scene32(b),sa=scene32(a)
 let both=0,moved=0,bmiss=0,amiss=0,count=0,max=0,s=0
 for(let d of dirs){
    let w=[-d[1],d[0],0],y=Math.abs(w[0])*40+Math.abs(w[1])*24,n=Math.round(2*y/.04)
    for(let i=0;i<n;i++){
       let o=plus(plus([0,0,H],w,2*y*(i+.61)/n-y),d,-70)
       let p=sa.intersect(o,d),q=sb.intersect(o,d)
       count++
       if(p.i<0){if(q.i>=0)amiss++;continue}
       if(q.i<0){bmiss++;continue}
       let delta=Math.abs(p.d-q.d);max=Math.max(max,delta);s+=delta;if(delta>.00005)moved++;both++
    }
 }
 return {height_m:H,shots:count,both,only_old:bmiss,only_new:amiss,moved,peak_m:max,mean_m:both?s/both:null}
}
function hCross33(a,b){
 let s=m=>({faces:planes(m).filter(g=>g.xyz.every(p=>p[1]>=19.79&&p[2]<=.09))})
 let m=s(a),f=s(b)
 let t=[.025,.048,.0599,.0601,.07,.0799,.0801,.085].map(h=>scatter33(m,f,h))
 for(let r of t)assert(!(r.only_new||r.only_old||r.moved),'north shift '+r.height_m)
 return t
}
const names=['','_LOD1','_LOD2']
const pinned=Object.fromEntries(report.replay.map(r=>[r[0],r[1]]))
function source(level,win=false,trial=false){
 const f='NA_HillCollegeHouse_10x6'+names[level]+(win?'_Win':'')+'.fbx'
 const bytes=loadData(join(root[trial?1:0],'Penn','HillCollegeHouse',f))
 const sha=shaFile(bytes)
 assert(sha===(trial&&!win&&level===2?report.trial.sha256:pinned[f]),'Unexpected model '+f)
 const ref=report.source_readback[f]
 const list=readMesh(bytes)
 assert(list.length===1)
 const m=oriented33({...list[0],bytes,ref,sha,f})
 const uv=shaFile(new Uint8Array(new Float32Array(m.q).buffer))
 assert(uv===(trial&&!win&&level===2?report.trial.uv_sha256:ref.uv_sha),'Loop UV '+f)
 return m
}
function compare33Results(x,y,where='comparison'){
 if(typeof x==='number'&&typeof y==='number'){
   assert(Number.isFinite(x)&&Number.isFinite(y)&&Math.abs(x-y)<=1e-8,where)
 }else if(x&&typeof x==='object'){
   assert(y&&Object.keys(x).length===Object.keys(y).length,where)
   for(const [k,v] of Object.entries(x))compare33Results(v,y[k],where+'/'+k)
 }else assert(x===y,where)
}
function measure(){
 const ms=[0,1,2].map(l=>source(l)),ws=[0,1,2].map(l=>source(l,true)),w=source(2,false,true)
 for(let j of [0,1,2]){
   assert(source(j,true,true).sha===ws[j].sha)
   if(j!==2)assert(source(j,false,true).sha===ms[j].sha)
 }
 const posts=groupFaces(ms[0]).filter(g=>bbox(g)[1][2]>23.9).map(g=>mul(add(...bbox(g)),.5).slice(0,2))
 const before=ms[2],all=[...ms,w]
 const landmarks=all.map((m,l)=>landmark33(m,posts,ws[Math.min(l,2)],l>=2))
 const test={raw:geoaudit33(before),trial:geoaudit33(w),
     open_edges_before:pier33(before),open_edges_after:pier33(w),landmarks,
     north:bedTest33(all),profiles:hCross33(ms[1],w),
     substrate:{...probeUv33(before,w),s:[-.022,.025,.048,.07,.085].map(h=>scatter33(before,w,h))}}
 for(const [k,v] of Object.entries(test))compare33Results(v,report[k],k)
 return {triangles:test.trial.triangles,north:test.north,sha256:w.sha}
}
console.log(JSON.stringify(measure(),null,2))
