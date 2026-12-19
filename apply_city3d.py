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


# ==================== URBAN TYCOON 4.0: ULTRA CITY UPDATE ====================
from pathlib import Path
p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
def patch(old,new,count=None):
    global s
    n=s.count(old)
    if n==0 or (count is not None and n!=count):
        raise RuntimeError(f"Patch mismatch ({n}): {old[:100]!r}")
    s=s.replace(old,new)
# 30 plots per district: a wider 5 x 6 playable city.
patch("plots:20","plots:30",6)
patch("function tileCenter(x,z){return {x:(x-1.5)*1.75,z:(z-2)*1.75}}","function tileCenter(x,z){return {x:(x-2)*1.5,z:(z-2.5)*1.5}}")
patch("for(let z=0;z<5;z++)for(let x=0;x<4;x++)","for(let z=0;z<6;z++)for(let x=0;x<5;x++)",4)
patch("for(let z=0;z<=5;z++){","for(let z=0;z<=6;z++){",1)
patch("for(let x=0;x<=4;x++){","for(let x=0;x<=5;x++){",1)
patch("const zz=-4.375+z*1.75,a=project3D(-4,-.025,zz),b=project3D(4,-.025,zz);","const zz=-4.5+z*1.5,a=project3D(-4.5,-.025,zz),b=project3D(4.5,-.025,zz);")
patch("const xx=-3.5+x*1.75,a=project3D(xx,-.03,-4.6),b=project3D(xx,-.03,4.6);","const xx=-3.75+x*1.5,a=project3D(xx,-.03,-5.0),b=project3D(xx,-.03,5.0);")
patch("const roadNode=(x,z)=>({x:-3.5+x*1.75,z:-4.375+z*1.75});","const roadNode=(x,z)=>({x:-3.75+x*1.5,z:-4.5+z*1.5});")
patch("for(let z=0;z<=5;z++)for(let x=0;x<4;x++)out.push('H:'+z+':'+x);","for(let z=0;z<=6;z++)for(let x=0;x<5;x++)out.push('H:'+z+':'+x);")
patch("for(let z=0;z<5;z++)for(let x=0;x<=4;x++)out.push('V:'+z+':'+x);","for(let z=0;z<6;z++)for(let x=0;x<=5;x++)out.push('V:'+z+':'+x);")
patch("for(let z=0;z<5;z++)for(let xx=0;xx<4;xx++)","for(let z=0;z<6;z++)for(let xx=0;xx<5;xx++)",1)
patch("best=z*4+xx","best=z*5+xx")
patch("const fresh=()=>({cash:650,rep:0,xp:0,level:1,mult:1,up:[],district:0,unlocked:[0],plots:{},selected:null,angle:0,total:0,sound:true,roads:['H:2:0','H:2:1','H:2:2','H:2:3','V:0:2','V:1:2','V:2:2','V:3:2','V:4:2'],savedAt:Date.now()});","const fresh=()=>({cash:650,rep:0,rating:72,xp:0,level:1,mult:1,up:[],district:0,unlocked:[0],plots:{},selected:null,angle:0,total:0,sound:true,roads:['H:3:0','H:3:1','H:3:2','H:3:3','H:3:4','V:0:2','V:1:2','V:2:2','V:3:2','V:4:2','V:5:2'],savedAt:Date.now()});")
patch("s.construction=s.construction||{};s.roads=s.roads||['H:2:0','H:2:1','H:2:2','H:2:3','V:0:2','V:1:2','V:2:2','V:3:2','V:4:2'];","s.construction=s.construction||{};s.rating=Number.isFinite(s.rating)?s.rating:72;s.roads=s.roads||['H:3:0','H:3:1','H:3:2','H:3:3','H:3:4','V:0:2','V:1:2','V:2:2','V:3:2','V:4:2','V:5:2'];")
patch("$('rep').textContent=fmt(s.rep);","$('rep').textContent=Math.round(s.rating||72)+'/100';")
patch("if(n){s.cash+=n;s.total+=n;s.xp+=n;s.rep+=n*.006}","if(n){s.cash+=n;s.total+=n;s.xp+=n;s.rep+=n*.006;s.rating=Math.min(100,(s.rating||72)+.002)}")
patch("{id:'airport',name:'Аэропорт',icon:'🛫',type:'landmark',cost:850000,rate:18500,desc:'Воздушные ворота большого города',color:'#c4b5fd',height:74}\n];","{id:'airport',name:'Аэропорт',icon:'🛫',type:'landmark',cost:850000,rate:18500,desc:'Воздушные ворота большого города',color:'#c4b5fd',height:74},\n{id:'firestation',name:'Пожарная часть',icon:'🚒',type:'landmark',cost:14500,rate:90,desc:'Служба безопасности и защита районов',color:'#ef647c',height:88},\n{id:'library',name:'Библиотека',icon:'📚',type:'landmark',cost:12500,rate:105,desc:'Культура, знания и довольные жители',color:'#d7b58b',height:76}\n];")
patch('<button class="roadtool" id="roadErase">⌫ Снос дорог</button><span id="roadCost">Сегмент: $45</span>','<button class="roadtool" id="roadErase">⌫ Снос дорог</button><button class="roadtool" id="buildingErase">🏗 Снос зданий</button><span id="roadCost">Сегмент: $45</span>')
patch('<section class="panel"><div class="head"><h2>РАСШИРЕНИЕ ГОРОДА</h2>','<section class="panel" id="eventPanel"><div class="head"><h2>ЗАПРОС ЖИТЕЛЕЙ</h2><span class="pill" id="eventTimer">ГОРОДСКОЙ ИВЕНТ</span></div><div id="cityEvent" class="eventcard">Жители готовят первый запрос...</div></section>\n<section class="panel"><div class="head"><h2>РАСШИРЕНИЕ ГОРОДА</h2>')
patch('.roadtool.active{background:linear-gradient(135deg,#a855f7,#6d28d9);border-color:#d8b4fe;color:white;box-shadow:0 0 16px #9333ea66}', '.roadtool.active{background:linear-gradient(135deg,#a855f7,#6d28d9);border-color:#d8b4fe;color:white;box-shadow:0 0 16px #9333ea66}\n.roadtools{flex-wrap:wrap}.eventcard{border:1px solid #6b3b91;background:linear-gradient(120deg,#241638,#151020);border-radius:14px;padding:12px;color:#eadcff;font-size:11px;line-height:1.55}.eventcard b{color:#f0abfc}.eventcard .eventreward{color:#b7f28a;font-weight:800}')
# Better WebGL lighting, subtle material grain, highlights and atmospheric depth.
patch("const vs='attribute vec3 aPosition;attribute vec3 aNormal;attribute vec3 aColor;uniform mat4 uMVP;uniform mat4 uView;varying vec3 vNormal;varying vec3 vColor;varying float vDepth;void main(){vec4 wp=vec4(aPosition,1.0);gl_Position=uMVP*wp;vNormal=aNormal;vColor=aColor;vDepth=-(uView*wp).z;}';","const vs='attribute vec3 aPosition;attribute vec3 aNormal;attribute vec3 aColor;uniform mat4 uMVP;uniform mat4 uView;varying vec3 vNormal;varying vec3 vColor;varying float vDepth;varying vec3 vWorld;void main(){vec4 wp=vec4(aPosition,1.0);gl_Position=uMVP*wp;vNormal=aNormal;vColor=aColor;vDepth=-(uView*wp).z;vWorld=aPosition;}';")
patch("const fs='precision mediump float;varying vec3 vNormal;varying vec3 vColor;varying float vDepth;uniform vec3 uLight;uniform vec3 uFog;void main(){vec3 n=normalize(vNormal);float d=max(dot(n,normalize(uLight)),0.0);float hemi=.16+max(n.y,0.0)*.18;float rim=pow(1.0-max(dot(n,normalize(vec3(.2,.8,.5))),0.0),3.0)*.07;vec3 col=vColor*(.48+d*.70+hemi)+rim;float fog=smoothstep(23.0,43.0,vDepth);col=mix(col,uFog,fog*.72);gl_FragColor=vec4(col,1.0);}';","const fs='precision highp float;varying vec3 vNormal;varying vec3 vColor;varying float vDepth;varying vec3 vWorld;uniform vec3 uLight;uniform vec3 uFog;void main(){vec3 n=normalize(vNormal);vec3 l=normalize(uLight);float nd=max(dot(n,l),0.0);float hemi=.22+max(n.y,0.0)*.22;float wrap=max(0.0,(dot(n,l)+.35)/1.35);float spec=pow(max(dot(reflect(-l,n),normalize(vec3(.25,.85,.45))),0.0),22.0)*.16;float fres=pow(1.0-max(dot(n,normalize(vec3(.2,.8,.5))),0.0),4.0)*.045;float grain=fract(sin(dot(floor(vWorld.xz*17.0),vec2(12.9898,78.233)))*43758.5453);float micro=mix(.985,1.015,grain);vec3 col=vColor*(.42+nd*.76+hemi+wrap*.10)*micro+spec+fres;col=col/(col+vec3(.72));col=pow(max(col,vec3(0.0)),vec3(.92));float fog=smoothstep(25.0,48.0,vDepth);col=mix(col,uFog,fog*.58);gl_FragColor=vec4(col,1.0);}';")
# Green trees with brown trunks and multi-layered leaf clusters.
patch("function tree(g,x,z,scale=1){\n  cylinder(g,x,.32*scale,z,.07*scale,.64*scale,'#55316b');\n  sphere(g,x,.78*scale,z,.38*scale,.46*scale,.38*scale,'#287d68',8,5);\n  sphere(g,x-.18*scale,.68*scale,z+.08*scale,.24*scale,.28*scale,.24*scale,'#39a77c',8,5);\n  sphere(g,x+.17*scale,.88*scale,z-.06*scale,.23*scale,.29*scale,.23*scale,'#4ac18e',8,5);\n }","function tree(g,x,z,scale=1){\n  cylinder(g,x,.36*scale,z,.075*scale,.72*scale,'#795039',9);\n  cylinder(g,x,.58*scale,z,.035*scale,.42*scale,'#94613e',7);\n  sphere(g,x,.94*scale,z,.43*scale,.48*scale,.42*scale,'#176b3b',12,7);\n  sphere(g,x-.22*scale,.84*scale,z+.10*scale,.30*scale,.34*scale,.29*scale,'#238b45',11,7);\n  sphere(g,x+.22*scale,.91*scale,z-.10*scale,.29*scale,.36*scale,.30*scale,'#2ca653',11,7);\n  sphere(g,x-.06*scale,1.17*scale,z-.05*scale,.27*scale,.31*scale,.27*scale,'#48bd5c',10,6);\n  sphere(g,x+.12*scale,1.02*scale,z+.20*scale,.20*scale,.24*scale,.20*scale,'#69cc62',9,6);\n }")
# Natural building materials, better roofs, balconies and rooftop equipment.
patch("const main=hex(b.color||'#8054bd');","const realisticPalette={cafe:'#b8754e',shop:'#b7aa8c',carwash:'#6e9ca8',restaurant:'#bd8050',house:'#c58b65',apartments:'#71889a',hotel:'#a58d9e',office:'#71899d',park:'#4c8b55',museum:'#b8a68d',tower:'#8195a3',stadium:'#89958c',school:'#d1b477',hospital:'#dce3e5',factory:'#777d82',airport:'#aab8bf',firestation:'#c75e54',library:'#a57a55'};const main=hex(realisticPalette[id]||b.color||'#8054bd');")
patch("gable(g,x,base+body+.02,z,w+.09,.48,d+.08,'#9b52db');","gable(g,x,base+body+.02,z,w+.09,.48,d+.08,'#765047');")
patch("box(g,x,base+body+.045,z,w+.055,.09,d+.055,'#b98bdf');","box(g,x,base+body+.045,z,w+.055,.09,d+.055,'#b2a7a0');")
patch("const floors=Math.max(2,Math.min(10,Math.floor(body/.32)));","const floors=Math.max(2,Math.min(12,Math.floor(body/.30)));")
patch("const wc=lit?'#f5cfff':'#7755a6';","const wc=lit?'#fff0bd':'#4e4166';")
patch("box(g,wx,wy,z+d/2+.012,.075,.105,.025,wc);","box(g,wx,wy,z+d/2+.018,.085,.115,.035,wc);box(g,wx,wy-.075,z+d/2+.022,.095,.025,.04,'#5d4c73');")
patch("if(w>.9)box(g,x+w/2+.012,wy,z-d*.32+col*.15,.025,.10,.07,lit?'#dcbfff':'#63468e');","if(w>.9){box(g,x+w/2+.018,wy,z-d*.32+col*.15,.035,.11,.08,lit?'#ffe5a8':'#514363');box(g,x+w/2+.035,wy-.075,z-d*.32+col*.15,.045,.025,.09,'#716080');}")
patch("// Door and illuminated sign for street-level businesses.","// Rooftop HVAC units and vents.\n  if(id!=='park'&&id!=='stadium'&&id!=='airport'){box(g,x-w*.25,base+body+.18,z-d*.20,.18,.16,.16,'#7e718e');box(g,x+w*.23,base+body+.16,z+d*.18,.12,.12,.12,'#a49aae');}\n  // Door and illuminated sign for street-level businesses.")
# Expand the physical city island and add landscaped terrain + water micro-ripples.
patch("box(g,0,-1.05,0,80,.16,80,'#100a20');\n  box(g,0,-.48,0,9.55,.88,11.25,'#28183d');\n  box(g,0,-.045,0,9.34,.10,11.04,'#58347b');","box(g,0,-1.05,0,80,.16,80,'#100a20');\n  for(let i=0;i<42;i++){const rx=((i*29)%113)/113*18-9,rz=((i*47)%127)/127*20-10;box(g,rx,-.965,rz,.18+(i%4)*.08,.008,.012,i%3?'#211b35':'#283044');}\n  box(g,0,-.48,0,8.65,.88,10.15,'#28183d');\n  box(g,0,-.045,0,8.48,.10,9.98,'#58347b');\n  box(g,0,-.92,0,11.8,.18,13.2,'#14231e');\n  for(let i=0;i<34;i++){const x=((i*37)%97)/97*8.6-4.3,z=((i*61)%101)/101*10-5;sphere(g,x,-.32,z,.10,.035,.10,i%3===0?'#477b48':'#315f3b',6,4);}")
patch("box(g,0,.018,-5.52,9.2,.045,.055,'#b66cff');box(g,0,.018,5.52,9.2,.045,.055,'#b66cff');\n  box(g,-4.62,.018,0,.055,.045,11.0,'#b66cff');box(g,4.62,.018,0,.055,.045,11.0,'#b66cff');","box(g,0,.018,-5.05,8.55,.045,.055,'#b66cff');box(g,0,.018,5.05,8.55,.045,.055,'#b66cff');\n  box(g,-4.30,.018,0,.055,.045,10.1,'#b66cff');box(g,4.30,.018,0,.055,.045,10.1,'#b66cff');")
patch("box(g,c.x,-.012,c.z,1.52,.11,1.52,id?'#2a1c3e':'#21172f');","box(g,c.x,-.012,c.z,1.40,.11,1.40,id?'#30303b':'#28342d');\n   for(let q=0;q<5;q++){const px=c.x+((q*17)%9-4)*.13,pz=c.z+((q*11)%7-3)*.14;box(g,px,.052,pz,.055,.012,.055,q%2?'#425d42':'#5a4b67');}")
patch("box(g,x,.075,z,horizontal?len+.08:.43,.075,horizontal?.43:len+.08,'#171321');\n   box(g,x,.116,z,horizontal?len:.38,.012,horizontal?.38:len,'#41304f');","box(g,x,.075,z,horizontal?len+.08:.43,.075,horizontal?.43:len+.08,'#25272a');\n   box(g,x,.116,z,horizontal?len:.38,.012,horizontal?.38:len,'#34383b');\n   box(g,x,.145,z,horizontal?len:.018,.012,horizontal?.018:len,'#45484a');")
patch("box(g,mx,.128,mz,horizontal?.19:.035,.012,horizontal?.035:.19,'#d9b8ff');","box(g,mx,.128,mz,horizontal?.23:.045,.012,horizontal?.045:.23,'#e5dfc8');")
patch("else if((x+z)%4===0){const c=tileCenter(x,z);tree(g,c.x-.42,c.z+.38,.68)}","else if((x+z)%3===0){const c=tileCenter(x,z);tree(g,c.x-.42,c.z+.34,.72+(x%2)*.12);tree(g,c.x+.38,c.z-.34,.48);}")
# Detailed car bodies with windows, wheels, headlights and taillights.
patch("box(g,x,.20,z,horizontal?.34:.20,.14,horizontal?.20:.34,carCols[i%carCols.length]);\n    box(g,x,.30,z,horizontal?.18:.12,.09,horizontal?.12:.18,'#d9c9f6');\n    box(g,x,.22,z+(horizontal?.10:0),horizontal?.06:.06,.035,horizontal?.035:.06,'#fff0c7');","const carColor=carCols[i%carCols.length],len=horizontal?.46:.25,wid=horizontal?.25:.46;\n    box(g,x,.205,z,len,.16,wid,carColor);\n    box(g,x,.315,z,horizontal?.25:.16,.12,horizontal?.16:.25,'#b9d5df');\n    box(g,x,.382,z,horizontal?.18:.12,.018,horizontal?.12:.18,'#e7f2ef');\n    for(const side of [-1,1])for(const end of [-1,1])box(g,x+(horizontal?end*.14:side*.105),.125,z+(horizontal?side*.105:end*.14),.095,.10,.045,'#111319');\n    box(g,x+(horizontal?.215:0),.235,z+(horizontal?0:.215),horizontal?.035:.055,.055,horizontal?.055:.035,'#fff0b0');\n    box(g,x-(horizontal?.215:0),.22,z-(horizontal?0:.215),horizontal?.03:.05,.045,horizontal?.05:.03,'#e35e57');")
# Higher resolution on capable devices, with a conservative frame pacing target.
patch("const r=canvas.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2);","const r=canvas.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2.5);")
patch("if(now-lastFrame<14){requestAnimationFrame(frame);return}lastFrame=now;","if(now-lastFrame<16){requestAnimationFrame(frame);return}lastFrame=now;")
# A direct building demolition mode alongside road construction and road removal.
patch("let roadMode=false,roadErase=false;","let roadMode=false,roadErase=false,buildingErase=false;")
patch("$('roadErase').onclick=()=>setRoadMode(true);","$('roadErase').onclick=()=>{buildingErase=false;$('buildingErase').classList.remove('active');setRoadMode(true)};\n$('buildingErase').onclick=()=>{roadMode=false;roadErase=false;buildingErase=!buildingErase;$('roadMode').classList.remove('active');$('roadErase').classList.remove('active');$('buildingErase').classList.toggle('active',buildingErase);$('plotHint').textContent=buildingErase?'Нажми на построенное здание, чтобы снести его.':'Выбери участок или включи режим дорог.';toast(buildingErase?'Режим сноса зданий':'Режим сноса выключен')};")
patch("function setRoadMode(erase){\n roadMode=!roadMode||roadErase!==erase;roadErase=erase;","function setRoadMode(erase){\n buildingErase=false;$('buildingErase')?.classList.remove('active');roadMode=!roadMode||roadErase!==erase;roadErase=erase;")
patch("function plotClick(ev){\n  if(roadMode){handleRoadTap(ev);return}","function plotClick(ev){\n  if(roadMode){handleRoadTap(ev);return}\n  if(buildingErase){const r=cityCanvas.getBoundingClientRect(),px=(ev.clientX-r.left)*cityCanvas.width/r.width,py=(ev.clientY-r.top)*cityCanvas.height/r.height;let hit=null,dist=Infinity;for(let z=0;z<6;z++)for(let x=0;x<5;x++){const c=tileCenter(x,z),p=project3D(c.x,0,c.z),d=Math.hypot(p.x-px,(p.y-py)*1.1);if(d<dist){dist=d;hit=z*5+x}}if(hit!==null&&dist<64&&buildingAt(s.district,hit)){sellBuilding(hit);return}toast('Выбери участок с построенным зданием');return}")
# Timed civic requests: schools, parks, hospitals, fire stations and libraries.
events=r"""
const civicEvents=[
 {id:'school',title:'Жителям нужна школа',building:'school',why:'В городе растёт число семей. Построй школу, чтобы жители были довольны.',reward:1800},
 {id:'park',title:'Горожане просят парк',building:'park',why:'Людям не хватает зелёных зон и мест для отдыха.',reward:1200},
 {id:'hospital',title:'Нужна новая больница',building:'hospital',why:'Жители хотят больше медицинских услуг и безопасности.',reward:4200},
 {id:'firestation',title:'Требуется пожарная часть',building:'firestation',why:'Город растёт — пора усилить городские службы.',reward:2600},
 {id:'library',title:'Откройте библиотеку',building:'library',why:'Жители требуют больше культурных и образовательных мест.',reward:2200}
];
function hasCivicBuilding(id){return Object.values(s.plots).includes(id)}
function startCivicEvent(){const pool=civicEvents.filter(e=>!hasCivicBuilding(e.building));const e=pool[Math.floor(Math.random()*pool.length)]||civicEvents[0];s.cityEvent={...e,deadline:Date.now()+90000,done:false};note('Запрос жителей: '+e.title);renderCivicEvent()}
function renderCivicEvent(){const el=$('cityEvent');if(!el)return;const e=s.cityEvent;if(!e){el.innerHTML='Жители города скоро направят первый запрос.';$('eventTimer').textContent='ОЖИДАНИЕ';return}if(e.done){el.innerHTML=e.failed?'<b>Запрос просрочен.</b><br>Жители недовольны, рейтинг города снизился. Следующий запрос скоро появится.':'<b>Запрос выполнен!</b><br>Жители благодарят мэра. Репутация города повышена.';$('eventTimer').textContent=e.failed?'ПРОСРОЧЕНО':'ВЫПОЛНЕНО';return}const left=Math.max(0,Math.ceil((e.deadline-Date.now())/1000));const b=buildings.find(x=>x.id===e.building);el.innerHTML='<b>'+e.title+'</b><br>'+e.why+'<br><span class="eventreward">Награда: $'+fmt(e.reward)+' · +6 рейтинга</span><br><small>Нужно построить: '+(b?.name||e.building)+'</small>';$('eventTimer').textContent=left+' СЕК'}
function tickCivicEvent(now){if(!s.cityEvent){if(!s.nextEventAt)s.nextEventAt=now+18000;if(now>=s.nextEventAt)startCivicEvent();renderCivicEvent();return}const e=s.cityEvent;if(e.done){if(now>=(s.nextEventAt||0)){s.cityEvent=null;startCivicEvent()}else renderCivicEvent();return}if(hasCivicBuilding(e.building)){e.done=true;s.cash+=e.reward;s.rating=Math.min(100,(s.rating||72)+6);note('Запрос жителей выполнен: '+e.title+' · награда $'+fmt(e.reward));toast('Жители довольны! +6 к рейтингу');beep(980,.18);s.nextEventAt=now+35000}else if(now>=e.deadline){s.rating=Math.max(0,(s.rating||72)-8);note('Запрос жителей проигнорирован: рейтинг города −8');toast('Жители недовольны! Рейтинг −8');e.done=true;e.failed=true;s.nextEventAt=now+30000}renderCivicEvent()}
"""
patch("function drawDistricts(){",events+"\nfunction drawDistricts(){")
patch("function render(){renderStats();drawMap();drawDistricts();drawCatalog();drawUpgrades();","function render(){renderStats();drawMap();drawDistricts();drawCatalog();drawUpgrades();renderCivicEvent();")
patch("renderStats();drawCatalog();drawUpgrades();save()},1000);","tickCivicEvent(now);renderStats();drawCatalog();drawUpgrades();save()},1000);")
patch("<title>URBAN TYCOON — City Builder</title>","<title>URBAN TYCOON 3D — City Builder</title>")
p.write_text(s,encoding="utf-8")
# Keep the new build installable as an update to the current 3D edition.
g=Path("urban_tycoon_android/app/build.gradle")
gradle=g.read_text(encoding="utf-8").replace("versionCode 3","versionCode 4").replace("versionName '3.0-webgl'","versionName '4.0-ultra-city'")
g.write_text(gradle,encoding="utf-8")
print("URBAN TYCOON 4.0 ultra city patch applied")

# This build uses its own package id so it can be installed beside the earlier 3D APK
# even when CI creates a fresh Android debug-signing key for each build.
gradle=g.read_text(encoding="utf-8").replace("applicationId 'com.urbantycoon.neon3d'","applicationId 'com.urbantycoon.neon4'")
g.write_text(gradle,encoding="utf-8")
manifest=Path("urban_tycoon_android/app/src/main/AndroidManifest.xml")
ms=manifest.read_text(encoding="utf-8").replace('android:label="URBAN TYCOON 3D"','android:label="URBAN TYCOON ULTRA"')
manifest.write_text(ms,encoding="utf-8")
