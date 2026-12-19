from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

# Replace the current detailed trees with a low-poly model that keeps the same
# layered silhouette, natural colours, brown bark and evergreen variation.
tree = r"""
 function tree(g,x,z,scale=1){
  const variant=Math.abs(Math.floor((x*127.13+z*311.71)*10))%5;
  const trunk=variant===4?'#6a4934':'#765039';
  const bark=variant===4?'#8a6445':'#986746';
  cylinder(g,x,.39*scale,z,.082*scale,.78*scale,trunk,7);
  cylinder(g,x,.56*scale,z,.045*scale,.52*scale,bark,6);
  sphere(g,x-.13*scale,.77*scale,z,.075*scale,.19*scale,.075*scale,bark,6,4);
  sphere(g,x+.13*scale,.79*scale,z+.02*scale,.075*scale,.18*scale,.075*scale,bark,6,4);
  if(variant===4){
   const tiers=[[.91,.39,'#174b32'],[1.16,.31,'#287746'],[1.39,.21,'#3b9250']];
   for(const [yy,rr,col] of tiers){
    sphere(g,x,yy*scale,z,rr*scale,.34*scale,rr*scale,col,8,5);
    for(let i=0;i<3;i++){
     const a=i*2.094+variant*.2;
     sphere(g,x+Math.cos(a)*rr*.55*scale,(yy-.06)*scale,z+Math.sin(a)*rr*.55*scale,.105*scale,.17*scale,.105*scale,i%2?'#2b8248':'#3b9854',6,4);
    }
   }
  }else{
   // Five overlapping foliage masses preserve a full, rounded crown.
   sphere(g,x,.99*scale,z,.43*scale,.43*scale,.42*scale,'#1b6a3b',9,6);
   sphere(g,x-.24*scale,.94*scale,z+.04*scale,.29*scale,.31*scale,.28*scale,'#258348',8,5);
   sphere(g,x+.25*scale,.98*scale,z-.07*scale,.30*scale,.33*scale,.29*scale,'#31964c',8,5);
   sphere(g,x-.08*scale,1.22*scale,z-.08*scale,.29*scale,.30*scale,.28*scale,'#43a957',8,5);
   sphere(g,x+.13*scale,1.17*scale,z+.19*scale,.26*scale,.28*scale,.25*scale,'#55b962',8,5);
   // Sparse larger leaf accents instead of dozens of tiny ellipsoids.
   for(let i=0;i<3;i++){
    const a=i*2.094+variant*.71;
    sphere(g,x+Math.cos(a)*.25*scale,(1.13+(i%2)*.10)*scale,z+Math.sin(a)*.25*scale,.075*scale,.09*scale,.07*scale,['#31964c','#55b962','#267d42'][i],6,4);
   }
  }
 }
"""
s,n=re.subn(r"function tree\(g,x,z,scale=1\)\s*\{.*?\n\s*\}\s*(?=function addBuilding)",tree+"\n ",s,count=1,flags=re.S)
if n!=1:
 raise RuntimeError(f"Optimized tree replacement failed: {n}")

# Reduce pixel fill and per-frame geometry work on mobile GPUs without changing
# the camera, colours, models or map layout.
replacements=[
 ("canvas.getContext('webgl',{alpha:false,antialias:true,depth:true,stencil:false,powerPreference:'high-performance'})",
  "canvas.getContext('webgl',{alpha:false,antialias:false,depth:true,stencil:false,powerPreference:'high-performance'})"),
 ("canvas.getContext('experimental-webgl',{alpha:false,antialias:true,depth:true})",
  "canvas.getContext('experimental-webgl',{alpha:false,antialias:false,depth:true})"),
 ("Math.min(window.devicePixelRatio||1,2.5)","Math.min(window.devicePixelRatio||1,1.25)"),
 ("if(now-lastFrame<16){requestAnimationFrame(frame);return}lastFrame=now;",
  "if(now-lastFrame<33){requestAnimationFrame(frame);return}lastFrame=now;")
]
for old,new in replacements:
 if old in s:
  s=s.replace(old,new,1)
 elif old.startswith("Math.min(window.devicePixelRatio"):
  s,n=re.subn(r"Math.min\\(window.devicePixelRatio\\|\\|1,[0-9.]+\\)",new,s,count=1)
  if n!=1: raise RuntimeError("Could not locate device pixel ratio setting")
 elif old.startswith("if(now-lastFrame"):
  s,n=re.subn(r"if\\(now-lastFrame<\\d+\\)\\{requestAnimationFrame\\(frame\\);return\\}lastFrame=now;",new,s,count=1)
  if n!=1: raise RuntimeError("Could not locate render frame cap")
 else:
  raise RuntimeError("Renderer performance anchor not found: "+old[:80])

p.write_text(s,encoding="utf-8")
print("URBAN TYCOON 4.6 low-poly foliage and mobile GPU optimizations applied")
