from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

# The original renderer rebuilt every polygon and re-uploaded three large
# vertex buffers on every animation frame. Keep the WebGL draw smooth while
# rebuilding the city mesh only when needed.
old = """let running=true,lastFrame=0;
 function frame(now){
  if(!running)return;
  if(document.hidden){requestAnimationFrame(frame);return}
  if(now-lastFrame<33){requestAnimationFrame(frame);return}lastFrame=now;
  resize();gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const cam=camera(),view=lookAt(cam.eye,cam.target),proj=perspective(48*Math.PI/180,canvas.width/canvas.height,.1,100);
  const g=addScene(now);uploadDraw(g,view,proj);
  requestAnimationFrame(frame);
 }"""
new = """let running=true,lastFrame=0,lastMeshAt=-10000,meshReady=false;
 function frame(now){
  if(!running)return;
  if(document.hidden){requestAnimationFrame(frame);return}
  if(now-lastFrame<33){requestAnimationFrame(frame);return}lastFrame=now;
  resize();gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const cam=camera(),view=lookAt(cam.eye,cam.target),proj=perspective(48*Math.PI/180,canvas.width/canvas.height,.1,100);
  // Rebuild/upload the expensive city geometry about 7 times per second,
  // then redraw the cached GPU buffers at the normal frame pace.
  if(!meshReady||now-lastMeshAt>=140){
   const g=addScene(now);uploadDraw(g,view,proj);
   lastMeshAt=now;meshReady=true;
  }else{
   gl.uniformMatrix4fv(loc.v,false,view);
   gl.uniformMatrix4fv(loc.m,false,multiply(proj,view));
   gl.drawArrays(gl.TRIANGLES,0,city3dRenderer.vertexCount);
  }
  requestAnimationFrame(frame);
 }"""
if old not in s:
    raise RuntimeError("Could not locate exact WebGL frame loop for cached rendering")
s=s.replace(old,new,1)
# Store the vertex count after each GPU buffer upload for cached redraws.
anchor="gl.drawArrays(gl.TRIANGLES,0,g.p.length/3);"
if anchor not in s:
    raise RuntimeError("Could not locate WebGL draw call")
s=s.replace(anchor,"city3dRenderer.vertexCount=g.p.length/3;\n  "+anchor,1)
# Reduce GPU pixel fill on high-density mobile screens.
s,n=re.subn(r"Math.min\(window.devicePixelRatio\|\|1,[0-9.]+\)", "Math.min(window.devicePixelRatio||1,1.0)", s, count=1)
if n!=1:
    raise RuntimeError("Could not locate WebGL device pixel ratio")
# Fewer facade details: keep the building style while reducing geometry.
s=s.replace("const floors=Math.max(2,Math.min(10,Math.floor(body/.32)));",
            "const floors=Math.max(2,Math.min(5,Math.floor(body/.42)));",1)
s=s.replace("const cols=Math.max(2,Math.floor(w/.22));",
            "const cols=Math.max(2,Math.min(3,Math.floor(w/.30)));",1)
# Avoid excessive per-frame memory churn from retaining generated mesh arrays.
p.write_text(s,encoding="utf-8")
print("URBAN TYCOON 4.9 cached WebGL geometry and mobile GPU tuning applied")
