from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

# A second, real WebGL canvas sits above the legacy interaction canvas.
css=r"""
<style>
.mapwrap{position:relative;overflow:hidden;background:#080611}
.mapcanvas{opacity:0}
.city3d-canvas{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none;z-index:1}
.maptop{z-index:3}
</style>
"""
if "city3d-canvas" not in s:
    s=s.replace("</head>",css+"</head>")

# Replace the old pseudo-3D projection with the exact camera projection used by WebGL,
# so taps on plots and road segments continue to line up with what is displayed.
proj=r"""const project3D=(x,y,z)=>{
 const yaw=cityYaw,pitch=.72,dist=12.5/Math.max(.65,cityZoom);
 const cp=Math.cos(pitch),sp=Math.sin(pitch),sy=Math.sin(yaw),cy=Math.cos(yaw);
 const ex=sy*cp*dist,ey=.18+sp*dist,ez=cy*cp*dist;
 const rx=cy,ry=0,rz=-sy;
 const ux=-sy*sp,uy=cp,uz=-cy*sp;
 const fx=-sy*cp,fy=-sp,fz=-cy*cp;
 const dx=x-ex,dy=y-ey,dz=z-ez;
 const depth=dx*fx+dy*fy+dz*fz;
 const focal=560/(2*Math.tan(24*Math.PI/180));
 return {x:360+(dx*rx+dy*ry+dz*rz)*focal/depth,
         y:280-(dx*ux+dy*uy+dz*uz)*focal/depth,depth:depth};
};"""
s,n=re.subn(r"const project3D=\(x,y,z\)=>\{.*?\n\};",lambda m:proj,s,count=1,flags=re.S)
if n!=1: raise RuntimeError("Could not replace project3D camera")

# The legacy renderer now only advances the existing road traffic state.
s=s.replace("function drawMap(){\n  const ctx=cityCtx", "function drawMap(){\n  if(window.city3dRenderer){drawTraffic(cityCtx,performance.now());return;}\n  const ctx=cityCtx",1)

webgl=r"""
// ==================== URBAN TYCOON: SIGNATURE WEBGL CITY ====================
let city3dRenderer=null;
function initCity3D(){
 const old=$('city');
 if(!old||!window.WebGLRenderingContext)return;
 old.insertAdjacentHTML('afterend','<canvas id="city3d" class="city3d-canvas" aria-hidden="true"></canvas>');
 const canvas=$('city3d');
 const gl=canvas.getContext('webgl',{alpha:false,antialias:true,depth:true,stencil:false,powerPreference:'high-performance'})||
          canvas.getContext('experimental-webgl',{alpha:false,antialias:true,depth:true});
 if(!gl){canvas.style.display='none';old.style.opacity='1';return;}

 const vs='attribute vec3 aPosition;attribute vec3 aNormal;attribute vec3 aColor;uniform mat4 uMVP;uniform mat4 uView;varying vec3 vNormal;varying vec3 vColor;varying float vDepth;void main(){vec4 wp=vec4(aPosition,1.0);gl_Position=uMVP*wp;vNormal=aNormal;vColor=aColor;vDepth=-(uView*wp).z;}';
 const fs='precision mediump float;varying vec3 vNormal;varying vec3 vColor;varying float vDepth;uniform vec3 uLight;uniform vec3 uFog;void main(){vec3 n=normalize(vNormal);float d=max(dot(n,normalize(uLight)),0.0);float hemi=.16+max(n.y,0.0)*.18;float rim=pow(1.0-max(dot(n,normalize(vec3(.2,.8,.5))),0.0),3.0)*.07;vec3 col=vColor*(.48+d*.70+hemi)+rim;float fog=smoothstep(23.0,43.0,vDepth);col=mix(col,uFog,fog*.72);gl_FragColor=vec4(col,1.0);}';
 function shader(type,src){const sh=gl.createShader(type);gl.shaderSource(sh,src);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(sh));return sh}
 let program;
 try{program=gl.createProgram();gl.attachShader(program,shader(gl.VERTEX_SHADER,vs));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fs));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));}
 catch(e){canvas.style.display='none';old.style.opacity='1';console.error('WebGL shader:',e);return}
 gl.useProgram(program);
 const loc={p:gl.getAttribLocation(program,'aPosition'),n:gl.getAttribLocation(program,'aNormal'),c:gl.getAttribLocation(program,'aColor'),m:gl.getUniformLocation(program,'uMVP'),v:gl.getUniformLocation(program,'uView'),l:gl.getUniformLocation(program,'uLight'),f:gl.getUniformLocation(program,'uFog')};
 const buffers=[gl.createBuffer(),gl.createBuffer(),gl.createBuffer()];
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.CULL_FACE);gl.clearColor(.025,.018,.055,1);
 gl.enable(gl.DITHER);

 const hex=h=>{h=String(h||'#888888').replace('#','');if(h.length===3)h=h.split('').map(x=>x+x).join('');const v=parseInt(h.slice(0,6),16)||0;return [((v>>16)&255)/255,((v>>8)&255)/255,(v&255)/255]};
 function mesh(){return {p:[],n:[],c:[]}}
 function tri(g,a,b,c,color){
  const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];
  let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,ln=Math.hypot(nx,ny,nz)||1;nx/=ln;ny/=ln;nz/=ln;
  const col=Array.isArray(color)?color:hex(color);
  for(const q of [a,b,c]){g.p.push(q[0],q[1],q[2]);g.n.push(nx,ny,nz);g.c.push(col[0],col[1],col[2])}
 }
 function quad(g,a,b,c,d,color){tri(g,a,c,b,color);tri(g,a,d,c,color)}
 function box(g,x,y,z,w,h,d,color){
  const x0=x-w/2,x1=x+w/2,y0=y-h/2,y1=y+h/2,z0=z-d/2,z1=z+d/2;
  quad(g,[x0,y1,z1],[x1,y1,z1],[x1,y0,z1],[x0,y0,z1],color);
  quad(g,[x1,y1,z0],[x0,y1,z0],[x0,y0,z0],[x1,y0,z0],color);
  quad(g,[x1,y1,z1],[x1,y1,z0],[x1,y0,z0],[x1,y0,z1],color);
  quad(g,[x0,y1,z0],[x0,y1,z1],[x0,y0,z1],[x0,y0,z0],color);
  quad(g,[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1],color);
  quad(g,[x0,y0,z1],[x1,y0,z1],[x1,y0,z0],[x0,y0,z0],color);
 }
 function sphere(g,x,y,z,sx,sy,sz,color,segments=9,rings=6){
  for(let r=0;r<rings;r++){const p1=-Math.PI/2+Math.PI*r/rings,p2=-Math.PI/2+Math.PI*(r+1)/rings;
   for(let j=0;j<segments;j++){const t1=2*Math.PI*j/segments,t2=2*Math.PI*(j+1)/segments;
    const pt=(p,t)=>[x+Math.cos(p)*Math.cos(t)*sx,y+Math.sin(p)*sy,z+Math.cos(p)*Math.sin(t)*sz];
    const a=pt(p1,t1),b=pt(p1,t2),c=pt(p2,t2),d=pt(p2,t1);quad(g,a,b,c,color);quad(g,a,c,d,color);
   }
  }
 }
 function cylinder(g,x,y,z,r,h,color,segments=8){
  for(let i=0;i<segments;i++){const a=i*2*Math.PI/segments,b=(i+1)*2*Math.PI/segments;
   const p=[x+Math.cos(a)*r,y-h/2,z+Math.sin(a)*r],q=[x+Math.cos(b)*r,y-h/2,z+Math.sin(b)*r];
   const u=[x+Math.cos(b)*r,y+h/2,z+Math.sin(b)*r],v=[x+Math.cos(a)*r,y+h/2,z+Math.sin(a)*r];
   quad(g,p,q,u,v,color);tri(g,[x,y+h/2,z],v,u,color);
  }
 }
 function gable(g,x,y,z,w,h,d,color){
  const a=[x-w/2,y,z-d/2],b=[x+w/2,y,z-d/2],c=[x,y+h,z-d/2];
  const e=[x-w/2,y,z+d/2],f=[x+w/2,y,z+d/2],q=[x,y+h,z+d/2];
  quad(g,a,e,q,c,color);quad(g,q,e,f,b,color);tri(g,a,b,c,color);tri(g,e,q,f,color);
  quad(g,c,q,f,b,color);
 }
 function tree(g,x,z,scale=1){
  cylinder(g,x,.32*scale,z,.07*scale,.64*scale,'#55316b');
  sphere(g,x,.78*scale,z,.38*scale,.46*scale,.38*scale,'#287d68',8,5);
  sphere(g,x-.18*scale,.68*scale,z+.08*scale,.24*scale,.28*scale,.24*scale,'#39a77c',8,5);
  sphere(g,x+.17*scale,.88*scale,z-.06*scale,.23*scale,.29*scale,.23*scale,'#4ac18e',8,5);
 }
 function addBuilding(g,b,c,plot,now){
  const id=b.id||'',w=id==='tower'?.72:id==='stadium'?1.26:id==='apartments'?1.13:id==='house'?.91:id==='airport'?1.35:1.02;
  const d=id==='stadium'?1.12:id==='airport'?1.05:id==='house'?.88:.94;
  const h=Math.max(.78,Math.min(4.8,.62+(Number(b.height)||70)/67));
  const x=c.x,z=c.z,base=.07,body=h;
  // Contact shadow and a bevelled luminous foundation.
  sphere(g,x,.075,z,w*.69,.018,d*.68,'#090611',10,4);
  box(g,x,.13,z,w+.12,.12,d+.12,'#392454');
  const main=hex(b.color||'#8054bd');
  box(g,x,base+body/2,z,w,body,d,main);
  box(g,x,base+body+.045,z,w+.055,.09,d+.055,'#b98bdf');
  // Building-specific silhouettes and rooftop details.
  if(id==='house'){gable(g,x,base+body+.02,z,w+.09,.48,d+.08,'#9b52db');}
  else if(id==='tower'){
   box(g,x,base+body+.22,z,w*.72,.36,d*.72,'#b9a1f4');
   cylinder(g,x,base+body+.72,z,.045,.72,'#e7d5ff',7);
   sphere(g,x,base+body+1.12,z,.10,.10,.10,'#e9b9ff',8,5);
  }else if(id==='stadium'){
   box(g,x,base+body*.18,z,w*.72,.035,d*.62,'#42a879');
   box(g,x,base+body+.10,z,w+.08,.16,d+.08,'#a78bd4');
  }else if(id==='factory'){
   cylinder(g,x-w*.28,base+body+.42,z-d*.22,.12,.84,'#8e83a9',8);
   cylinder(g,x+w*.25,base+body+.32,z-d*.22,.10,.64,'#78688e',8);
  }else if(id==='airport'){
   box(g,x,base+body+.18,z,w*.5,.34,d*.75,'#d7c8f2');
   box(g,x+w*.30,base+body+.36,z,.16,.68,.18,'#bca1e6');
  }else{
   box(g,x,base+body+.12,z,w*.88,.18,d*.86,'#8f68c1');
   if(id==='museum'||id==='school'||id==='hospital')box(g,x,base+body+.27,z,.22,.20,.22,'#d8c6f5');
  }
  // Individually modelled illuminated facade windows.
  const floors=Math.max(2,Math.min(10,Math.floor(body/.32)));
  const cols=Math.max(2,Math.floor(w/.22));
  for(let row=0;row<floors;row++)for(let col=0;col<cols;col++){
   const lit=Math.sin(now*.0018+plot*1.7+row*2.2+col*1.3)>.12;
   const wc=lit?'#f5cfff':'#7755a6';
   const wx=x-w*.34+col*(w*.68/Math.max(1,cols-1)),wy=base+.25+row*(Math.max(.15,body-.42)/floors);
   box(g,wx,wy,z+d/2+.012,.075,.105,.025,wc);
   if(w>.9)box(g,x+w/2+.012,wy,z-d*.32+col*.15,.025,.10,.07,lit?'#dcbfff':'#63468e');
  }
  // Door and illuminated sign for street-level businesses.
  if(id==='cafe'||id==='shop'||id==='restaurant'){
   box(g,x,base+.30,z+d/2+.035,.38,.16,.035,id==='cafe'?'#ff9ee8':'#d8b4fe');
   box(g,x-.22,base+.12,z+d/2+.045,.10,.24,.035,'#241334');
  }
  if(id==='park'){
   for(let i=0;i<5;i++){const tx=x+((i%3)-1)*.34,tz=z+(Math.floor(i/3)-.5)*.42;tree(g,tx,tz,.75+(i%2)*.12)}
   box(g,x,.09,z,1.18,.05,.10,'#b5a0d4');
  }
  if(String(s.district)+'_'+plot===String(s.selected)){box(g,x,.105,z,w+.22,.035,d+.22,'#f0abfc')}
 }
 function camera(){
  const yaw=cityYaw,pitch=.72,dist=12.5/Math.max(.65,cityZoom),cp=Math.cos(pitch),sp=Math.sin(pitch);
  const eye=[Math.sin(yaw)*cp*dist,.18+sp*dist,Math.cos(yaw)*cp*dist],target=[0,.18,0];
  return {eye,target};
 }
 function normalize(v){const l=Math.hypot(v[0],v[1],v[2])||1;return [v[0]/l,v[1]/l,v[2]/l]}
 function lookAt(eye,target){
  const z=normalize([eye[0]-target[0],eye[1]-target[1],eye[2]-target[2]]);
  const x=normalize([z[2],0,-z[0]]),y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];
  return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,
   -(x[0]*eye[0]+x[1]*eye[1]+x[2]*eye[2]),-(y[0]*eye[0]+y[1]*eye[1]+y[2]*eye[2]),-(z[0]*eye[0]+z[1]*eye[1]+z[2]*eye[2]),1]);
 }
 function perspective(fovy,aspect,near,far){
  const f=1/Math.tan(fovy/2),nf=1/(near-far);
  return new Float32Array([f/aspect,0,0,0,0,f,0,0,0,0,(far+near)*nf,-1,0,0,2*far*near*nf,0]);
 }
 function multiply(a,b){
  const o=new Float32Array(16);
  for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];
  return o;
 }
 function resize(){
  const r=canvas.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2);
  const w=Math.max(2,Math.round(r.width*dpr)),h=Math.max(2,Math.round(r.height*dpr));
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  gl.viewport(0,0,w,h);
 }
 function addScene(now){
  const g=mesh();
  // Deep reflective basin and a floating, layered island.
  box(g,0,-1.05,0,80,.16,80,'#100a20');
  box(g,0,-.48,0,9.55,.88,11.25,'#28183d');
  box(g,0,-.045,0,9.34,.10,11.04,'#58347b');
  // Continuous luminous perimeter, like the city's power circuit.
  box(g,0,.018,-5.52,9.2,.045,.055,'#b66cff');box(g,0,.018,5.52,9.2,.045,.055,'#b66cff');
  box(g,-4.62,.018,0,.055,.045,11.0,'#b66cff');box(g,4.62,.018,0,.055,.045,11.0,'#b66cff');

  // Separate raised parcels, with roads occupying the actual gaps between them.
  for(let z=0;z<5;z++)for(let x=0;x<4;x++){
   const c=tileCenter(x,z),id=buildingAt(s.district,z*4+x);
   box(g,c.x,-.012,c.z,1.52,.11,1.52,id?'#2a1c3e':'#21172f');
   // Parcel edge inlay.
   box(g,c.x,-.004,c.z-.755,1.48,.018,.018,'#55336f');
   box(g,c.x,-.004,c.z+.755,1.48,.018,.018,'#55336f');
  }
  // Player-built asphalt ribbons, sidewalks and luminous lane studs.
  for(const id of (s.roads||[])){
   const [a,b]=roadEnds(id),dx=b.x-a.x,dz=b.z-a.z,horizontal=Math.abs(dx)>Math.abs(dz);
   const x=(a.x+b.x)/2,z=(a.z+b.z)/2,len=Math.hypot(dx,dz);
   box(g,x,.075,z,horizontal?len+.08:.43,.075,horizontal?.43:len+.08,'#171321');
   box(g,x,.116,z,horizontal?len:.38,.012,horizontal?.38:len,'#41304f');
   // Broken center markings.
   for(let k=0;k<3;k++){
    const t=(k+1)/4,mx=a.x+dx*t,mz=a.z+dz*t;
    box(g,mx,.128,mz,horizontal?.19:.035,.012,horizontal?.035:.19,'#d9b8ff');
   }
   // Narrow sidewalks alongside the carriageway.
   for(const side of [-1,1])box(g,x,.105,z+(horizontal?side*.27:0)+(horizontal?0:side*.27),horizontal?len:.08,.07,horizontal?.07:len,'#6c4a83');
  }
  // A few signature plazas and planted corners.
  for(const [x,z] of [[-4.0,-4.9],[4.0,-4.9],[-4.0,4.9],[4.0,4.9]]){
   box(g,x,.02,z,.34,.06,.34,'#38234e');sphere(g,x,.18,z,.12,.12,.12,'#e3b4ff',8,5);
  }
  for(let z=0;z<5;z++)for(let x=0;x<4;x++){
   const plot=z*4+x,b=buildings.find(v=>v.id===buildingAt(s.district,plot));
   if(b)addBuilding(g,b,tileCenter(x,z),plot,now);
   else if((x+z)%4===0){const c=tileCenter(x,z);tree(g,c.x-.42,c.z+.38,.68)}
  }
  // Animated traffic is constrained to connected road segments.
  if(trafficCars&&trafficCars.length){
   const carCols=['#f2b85c','#e7e1ff','#ee7b9f','#58cfe0','#b69aff'];
   trafficCars.forEach((car,i)=>{
    if(!car.edge)return;
    const [ax,az]=car.from.split(':').map(Number),[bx,bz]=car.to.split(':').map(Number);
    const a=roadNode(ax,az),b=roadNode(bx,bz),x=a.x+(b.x-a.x)*car.t,z=a.z+(b.z-a.z)*car.t;
    const horizontal=az===bz;
    box(g,x,.20,z,horizontal?.34:.20,.14,horizontal?.20:.34,carCols[i%carCols.length]);
    box(g,x,.30,z,horizontal?.18:.12,.09,horizontal?.12:.18,'#d9c9f6');
    box(g,x,.22,z+(horizontal?.10:0),horizontal?.06:.06,.035,horizontal?.035:.06,'#fff0c7');
   });
  }
  // Decorative skyline pylons beyond the main island establish a unique city silhouette.
  for(let i=0;i<8;i++){
   const a=i*Math.PI/4,rad=7.6,x=Math.cos(a)*rad,z=Math.sin(a)*rad;
   const h=1.0+(i%4)*.42;
   box(g,x,h/2-.65,z,.26,h,.26,i%2?'#33214a':'#43265f');
   sphere(g,x,h-.55,z,.07,.07,.07,'#dca8ff',7,4);
  }
  return g;
 }
 function uploadDraw(g,view,proj){
  const data=[g.p,g.n,g.c];
  for(let i=0;i<3;i++){gl.bindBuffer(gl.ARRAY_BUFFER,buffers[i]);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data[i]),gl.DYNAMIC_DRAW)}
  const stride=3*4;
  gl.bindBuffer(gl.ARRAY_BUFFER,buffers[0]);gl.enableVertexAttribArray(loc.p);gl.vertexAttribPointer(loc.p,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,buffers[1]);gl.enableVertexAttribArray(loc.n);gl.vertexAttribPointer(loc.n,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,buffers[2]);gl.enableVertexAttribArray(loc.c);gl.vertexAttribPointer(loc.c,3,gl.FLOAT,false,0,0);
  gl.uniformMatrix4fv(loc.v,false,view);gl.uniformMatrix4fv(loc.m,false,multiply(proj,view));
  gl.uniform3f(loc.l,-.45,.88,.55);gl.uniform3f(loc.f,.035,.022,.075);
  gl.drawArrays(gl.TRIANGLES,0,g.p.length/3);
 }
 let running=true,lastFrame=0;
 function frame(now){
  if(!running)return;
  if(document.hidden){requestAnimationFrame(frame);return}
  if(now-lastFrame<14){requestAnimationFrame(frame);return}lastFrame=now;
  resize();gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const cam=camera(),view=lookAt(cam.eye,cam.target),proj=perspective(48*Math.PI/180,canvas.width/canvas.height,.1,100);
  const g=addScene(now);uploadDraw(g,view,proj);
  requestAnimationFrame(frame);
 }
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();running=false;canvas.style.display='none';old.style.opacity='1';window.city3dRenderer=null});
 window.addEventListener('resize',resize);
 city3dRenderer={canvas:canvas,gl:gl};
 window.city3dRenderer=city3dRenderer;
 old.style.opacity='0';
 resize();requestAnimationFrame(frame);
}
"""
if "SIGNATURE WEBGL CITY" not in s:
    marker="function nearestPlot(clientX,clientY){"
    if marker not in s: raise RuntimeError("Could not find insertion point for WebGL renderer")
    s=s.replace(marker,webgl+"\n"+marker,1)

# Initialise after game state and controls exist.
if "initCity3D();" not in s:
    s=s.replace("function cityLoop(){drawMap();requestAnimationFrame(cityLoop)}", "initCity3D();\nfunction cityLoop(){drawMap();requestAnimationFrame(cityLoop)}",1)

# Give the map a little more vertical room and label the new rendering mode.
s=s.replace("URBAN • NEON CITY VIEW","URBAN • NEON CITY / REALTIME 3D")
s=s.replace("Проведи пальцем, чтобы вращать","Проведи пальцем, чтобы вращать · 3D")
p.write_text(s,encoding="utf-8")
print("Installed signature WebGL renderer")
