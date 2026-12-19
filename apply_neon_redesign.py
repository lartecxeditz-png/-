from pathlib import Path
p = Path("urban_tycoon_android/app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Replace the second theme block with the violet/black visual system.
a = s.find("<style>")
b = s.find("<style>", a + 1)
c = s.find("</style>", b) + 8
theme = """<style>
:root{--bg:#090711;--panel:#151020;--panel2:#1d1530;--stroke:#382653;--muted:#a99bbd;--white:#f7f1ff;--lime:#c084fc;--mint:#e879f9;--gold:#f0abfc;--red:#fb7185}
html{scroll-behavior:smooth}body{background:radial-gradient(ellipse at 50% -18%,#38205c 0,#171027 36%,#090711 78%);color:var(--white)}
.app{max-width:980px;padding-left:14px;padding-right:14px}
.brand b{letter-spacing:1.6px}.brand small{color:#b9a5d4}.logo{background:linear-gradient(145deg,#e9d5ff,#9333ea 65%,#6d28d9);color:#fff;box-shadow:0 0 0 1px #e9d5ff33,0 8px 28px #9333ea66}.iconbtn{background:linear-gradient(145deg,#211632,#130d20);border-color:#563778}
.hero{background:radial-gradient(circle at 85% 20%,#9333ea44,transparent 32%),linear-gradient(118deg,#241338,#171022 55%,#32164b);border-color:#68418e;box-shadow:0 18px 42px #0008}.hero .k{color:#d8b4fe}.hero:after{background:#d8b4fe18}.chip{background:#130d20aa;border-color:#a855f744;color:#eadcff}
.stat,.panel{background:linear-gradient(145deg,#1b1428,#110d1b);border-color:#382653;box-shadow:0 10px 28px #0006}.stat strong{color:#e9d5ff}.stat label,.stat small{color:#b7a5cb}.panel{border-radius:20px}.pill{color:#e9d5ff;background:#9333ea20;border-color:#a855f755}
.mapwrap{background:radial-gradient(ellipse at 50% 30%,#28183d,#0c0914 75%);border:1px solid #6b3b91;box-shadow:inset 0 0 55px #7e22ce22,0 10px 30px #0008}.mapcanvas{aspect-ratio:1.28;height:auto;touch-action:none;cursor:grab}.mapcanvas:active{cursor:grabbing}.maplabel,.maphint{background:#100a1bdd;color:#eadcff;border:1px solid #a855f766;box-shadow:0 3px 12px #0008}.mapbottom small{color:#b8a7ca}
.softbtn,.district,.tab,.rowitem button{background:linear-gradient(145deg,#241735,#171020);border-color:#493064;color:#e9ddf7}.district.active,.tab.active{background:linear-gradient(135deg,#c084fc,#7c3aed);color:#fff;border-color:#d8b4fe;box-shadow:0 5px 18px #9333ea44}
.card{background:linear-gradient(145deg,#241735,#171020);border-color:#493064;box-shadow:inset 0 1px #ffffff0b}.emoji{background:linear-gradient(145deg,#663b91,#2b1942);box-shadow:inset 0 1px #ffffff22,0 5px 14px #0004}.cname small,.card p{color:#b9a8cc}.cfoot small{color:#eadcff}
.primary,.buy{background:linear-gradient(135deg,#d8b4fe,#a855f7 55%,#7c3aed);color:#fff;box-shadow:0 4px 14px #9333ea44}.primary:disabled,.buy:disabled{opacity:.28;filter:grayscale(.8);box-shadow:none}
.selected{background:linear-gradient(110deg,#291a3d,#1b1229);border-color:#7546a0}.selected .sico{background:linear-gradient(145deg,#7139a1,#321b4b)}.selected small{color:#c3b0d7}
.rowitem{background:#1b1428;border-color:#3c2854}.rowitem small{color:#b9a8cc}.toast{background:#241536;border-color:#c084fc;color:#fff;box-shadow:0 10px 30px #000a,0 0 24px #9333ea44}.modal{background:#1a1128;border-color:#6b3b91;box-shadow:0 20px 70px #000b}.modal button{background:#28183b;border-color:#52366d}.modal .warn{color:#fda4af}
.log{color:#c1b2d2}.log div{border-bottom-color:#ffffff12}
@media(min-width:650px){.app{padding-left:22px;padding-right:22px}.mapcanvas{aspect-ratio:1.55}.cards{grid-template-columns:repeat(3,1fr)}}
</style>"""
s = s[:b] + theme + s[c:]

# Neon city labels and building palette.
for old, new in [
    ("CITY DEVELOPMENT SIMULATOR", "NEON CITY • BUSINESS EMPIRE"),
    ("ТВОЙ 3D-ГОРОД", "ТВОЙ НЕОНОВЫЙ ГОРОД"),
    ("URBAN • 3D CITY VIEW", "URBAN • NEON CITY VIEW"),
    ("URBAN TYCOON • 3D CITY EDITION", "URBAN TYCOON • NEON CITY EDITION"),
    ("color:'#a76e50'", "color:'#a855f7'"), ("color:'#d5a74e'", "color:'#c084fc'"),
    ("color:'#4c9ba5'", "color:'#22d3ee'"), ("color:'#b76d62'", "color:'#e879f9'"),
    ("color:'#d17f61'", "color:'#8b5cf6'"), ("color:'#7998aa'", "color:'#6366f1'"),
    ("color:'#b9a16b'", "color:'#d8b4fe'"), ("color:'#7196a6'", "color:'#a78bfa'"),
    ("color:'#5d9c67'", "color:'#4ade80'"), ("color:'#c6a878'", "color:'#c084fc'"),
    ("color:'#88b5bd'", "color:'#67e8f9'"), ("color:'#649b7a'", "color:'#a3e635'"),
    ("color:'#d6a85c'", "color:'#f0abfc'"), ("color:'#d9e4e6'", "color:'#e9d5ff'"),
    ("color:'#879ba7'", "color:'#818cf8'"), ("color:'#8caec0'", "color:'#c4b5fd'"),
]:
    s = s.replace(old, new)

# Night sky and neon ground.
s = s.replace("sky.addColorStop(0,'#a5d6c8');sky.addColorStop(.52,'#6da69a');sky.addColorStop(1,'#294f59')",
              "sky.addColorStop(0,'#1c1030');sky.addColorStop(.52,'#100b1b');sky.addColorStop(1,'#080710')")
s = s.replace("glow.addColorStop(0,'#eaffcf55');glow.addColorStop(1,'#eaffcf00')",
              "glow.addColorStop(0,'#a855f744');glow.addColorStop(1,'#7c3aed00')")
s = s.replace("owned?'#789d83':locked?'#637f79':'#83b78e','#c3e6bf88'",
              "owned?'#211a2d':locked?'#171321':'#21172f',owned?'#8b5cf6':'#75469b'")
s = s.replace("ctx.fillStyle='#386f55'", "ctx.fillStyle='#633a84'")
s = s.replace("ctx.fillStyle=locked?'#d6e4db':'#e5ffbf'", "ctx.fillStyle=locked?'#6d5a80':'#d8b4fe'")
s = s.replace("ctx.fillStyle='#1b4a43'", "ctx.fillStyle='#1b1028'")
s = s.replace("ctx.strokeStyle='#f0ff9a'", "ctx.strokeStyle='#f0abfc'")

# Critical map fix: move roads into the gaps BETWEEN lots, not through their centers.
old_h = """for(let z=0;z<4;z++){
    const a=project3D(-3.55,-.015,(z-1.5)*2.1),b=project3D(3.55,-.015,(z-1.5)*2.1);
    ctx.strokeStyle='#526c70';ctx.lineWidth=13*cityZoom;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    ctx.strokeStyle='#d5d8b5';ctx.lineWidth=1.3;ctx.setLineDash([8,8]);ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();ctx.setLineDash([]);
  }"""
new_h = """for(let z=0;z<=4;z++){
    const zz=-4.2+z*2.1,a=project3D(-4.25,-.025,zz),b=project3D(4.25,-.025,zz);
    ctx.strokeStyle='#080710';ctx.lineWidth=19*cityZoom;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    ctx.strokeStyle='#6b3b91';ctx.lineWidth=1.5*cityZoom;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    ctx.strokeStyle='#c084fc99';ctx.lineWidth=1*cityZoom;ctx.setLineDash([9,13]);ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();ctx.setLineDash([]);
  }"""
s = s.replace(old_h, new_h)
old_v = """for(let x=0;x<3;x++){
    const a=project3D((x-1)*2.1,-.018,-4.5),b=project3D((x-1)*2.1,-.018,4.5);
    ctx.strokeStyle='#526c70';ctx.lineWidth=12*cityZoom;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    ctx.strokeStyle='#d5d8b5';ctx.lineWidth=1.2;ctx.setLineDash([8,8]);ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();ctx.setLineDash([]);
  }"""
new_v = """for(let x=0;x<=3;x++){
    const xx=-3.15+x*2.1,a=project3D(xx,-.03,-4.45),b=project3D(xx,-.03,4.45);
    ctx.strokeStyle='#080710';ctx.lineWidth=19*cityZoom;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    ctx.strokeStyle='#6b3b91';ctx.lineWidth=1.5*cityZoom;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    ctx.strokeStyle='#c084fc99';ctx.lineWidth=1*cityZoom;ctx.setLineDash([9,13]);ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();ctx.setLineDash([]);
  }"""
s = s.replace(old_v, new_v)
s = s.replace("ctx.fillStyle='#eaffb9'", "ctx.fillStyle='#f5d0fe'")
s = s.replace("ctx.fillStyle='#163e42'", "ctx.fillStyle='#e9d5ff'")
s = s.replace("return dist<58?best:null;", "return dist<76?best:null;")
s = s.replace("<button class=\"primary\" onclick=\"document.getElementById('catalog').scrollIntoView({behavior:'smooth'})\">Выбрать</button>",
              "<button class=\"primary\" data-action=\"scroll-catalog\">Выбрать</button>")

p.write_text(s, encoding="utf-8")
print("Neon redesign applied:", p)


# Install as a separate app beside the original, preserving its local save.
g = Path("urban_tycoon_android/app/build.gradle")
gs = g.read_text(encoding="utf-8")
gs = gs.replace("applicationId 'com.urbantycoon.game'", "applicationId 'com.urbantycoon.neon'")
gs = gs.replace("versionCode 1", "versionCode 2")
gs = gs.replace("versionName '1.0'", "versionName '2.0-neon'")
g.write_text(gs, encoding="utf-8")

m = Path("urban_tycoon_android/app/src/main/AndroidManifest.xml")
ms = m.read_text(encoding="utf-8").replace('android:label="URBAN TYCOON"', 'android:label="URBAN TYCOON NEON"')
m.write_text(ms, encoding="utf-8")


# Expanded lots, resale and launcher branding.
from pathlib import Path
h=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=h.read_text(encoding="utf-8")
s=s.replace("plots:12","plots:20")
s=s.replace("for(let z=0;z<4;z++)for(let x=0;x<3;x++)","for(let z=0;z<5;z++)for(let x=0;x<4;x++)")
s=s.replace("for(let z=0;z<4;z++)for(let xx=0;xx<3;xx++)","for(let z=0;z<5;z++)for(let xx=0;xx<4;xx++)")
s=s.replace("t.z*3+t.x","t.z*4+t.x").replace("z*3+x","z*4+x").replace("z*3+xx","z*4+xx")
s=s.replace("for(let z=0;z<=4;z++)","for(let z=0;z<=5;z++)").replace("for(let x=0;x<=3;x++)","for(let x=0;x<=4;x++)")
s=s.replace("function tileCenter(x,z){return {x:(x-1)*2.1,z:(z-1.5)*2.1}}","function tileCenter(x,z){return {x:(x-1.5)*1.75,z:(z-2)*1.75}}")
s=s.replace("const c=t.c,sz=1.88;","const c=t.c,sz=1.55;")
s=s.replace("x:360+rx*75*cityZoom","x:360+rx*62*cityZoom").replace(")*75*cityZoom",")*62*cityZoom")
s=s.replace("const zz=-4.2+z*2.1,a=project3D(-4.25,-.025,zz),b=project3D(4.25,-.025,zz);","const zz=-4.375+z*1.75,a=project3D(-4,-.025,zz),b=project3D(4,-.025,zz);")
s=s.replace("const xx=-3.15+x*2.1,a=project3D(xx,-.03,-4.45),b=project3D(xx,-.03,4.45);","const xx=-3.5+x*1.75,a=project3D(xx,-.03,-4.6),b=project3D(xx,-.03,4.6);")
s=s.replace("const lane=(i%3-1)*2.1,phase=","const lane=(i%3-1)*1.75,phase=")
s=s.replace("const phase=(now/3600+i*.137)%1,x=-3.0+phase*6,z=(Math.floor(i/2)-1.5)*2.1+(i%2?.72:-.72);","const phase=(now/3600+i*.137)%1,x=-3.3+phase*6.6,z=(Math.floor(i/2)-1.5)*1.75+(i%2?.58:-.58);")
for a,b in {"icon:'☕'":"icon:'🥐'","icon:'🛒'":"icon:'🏬'","icon:'🚘'":"icon:'🫧'","icon:'🍽️'":"icon:'🍜'","icon:'🏠'":"icon:'🏡'","icon:'🏨'":"icon:'🛎️'","icon:'🌳'":"icon:'🌲'","icon:'🗼'":"icon:'🌃'","icon:'🏫'":"icon:'🎓'","icon:'✈️'":"icon:'🛫'"}.items(): s=s.replace(a,b)
a=s.find("else if(buildingAt(s.district,best)){")
if a>=0:
    b=s.find(";$('upgradePlot').onclick=()=>upgradeBuilding(best)}",a)
    if b>=0: s=s[:a]+"else if(buildingAt(s.district,best)){showOccupiedSelection(best)}"+s[b+len(";$('upgradePlot').onclick=()=>upgradeBuilding(best)}"):]
if "function showOccupiedSelection(p)" not in s:
    p=s.find("\nfunction build(")
    s=s[:p]+"""
function showOccupiedSelection(p){
 const id=buildingAt(s.district,p),b=buildings.find(v=>v.id===id);if(!b)return;
 const refund=Math.floor(b.cost*.65);
 $('selection').innerHTML='<div class="sico">'+b.icon+'</div><div class="sinfo"><b>'+b.name+'</b><small>+$'+fmt(b.rate*s.mult)+' / сек · Участок '+(p+1)+'</small></div><button class="primary" id="upgradePlot">Улучшить</button><button class="sellbtn" id="sellPlot">Продать<br>+$'+fmt(refund)+'</button>';
 $('upgradePlot').onclick=()=>upgradeBuilding(p);$('sellPlot').onclick=()=>sellBuilding(p);
}
""" + s[p:]
if "function sellBuilding(p)" not in s:
    p=s.find("function upgradeBuilding(p){")
    s=s[:p]+"""function sellBuilding(p){
 const k=key(s.district,p),id=s.plots[k],b=buildings.find(v=>v.id===id);if(!b)return;
 const refund=Math.floor(b.cost*.65);s.cash+=refund;delete s.plots[k];if(s.construction)delete s.construction[k];
 note('Продано: '+b.name+' · возвращено $'+fmt(refund));beep(420,.12);toast('Участок освобождён · +$'+fmt(refund));s.selected=k;render();save();
}
""" + s[p:]
s=s.replace("}else if(!buildingAt(s.district,Number(s.selected.split('_')[1])))showSelection()}","}else{const p=Number(s.selected.split('_')[1]);if(buildingAt(s.district,p))showOccupiedSelection(p);else showSelection()}}")
s=s.replace(".selected{display:flex;"," .sellbtn{border:1px solid #a855f7;background:linear-gradient(135deg,#3b174c,#251331);color:#f5d0fe;border-radius:10px;padding:8px 9px;font-size:9px;font-weight:900;white-space:nowrap}.selected{display:flex;")
h.write_text(s,encoding="utf-8")
res=Path("urban_tycoon_android/app/src/main/res/drawable");res.mkdir(parents=True,exist_ok=True)
(res/"ic_launcher.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
<path android:fillColor="#0A0712" android:pathData="M0,0h108v108h-108z"/>
<path android:fillColor="#1B1030" android:pathData="M0,72L108,35v73H0z"/>
<path android:fillColor="#7C3AED" android:pathData="M8,79h15V57h12v22h8V43h13v36h8V52h12v27h8V34h15v45h6v29H8z"/>
<path android:fillColor="#C084FC" android:pathData="M8,79h15V57h12v22h8V43h13v36h8V52h12v27h8V34h15v45h6v4H8z"/>
<path android:fillColor="#F3E8FF" android:pathData="M15,63h3v5h-3zM28,63h3v5h-3zM47,50h3v5h-3zM55,50h3v5h-3zM69,59h3v5h-3zM77,59h3v5h-3zM90,42h3v5h-3zM98,42h3v5h-3z"/>
<path android:fillColor="#FFFFFF" android:pathData="M17,14h74v4H17zM29,22h8v20h-8zM37,22h8v20h-8zM45,22h8v20h-8zM57,22h8v20h-8zM65,22h8v20h-8zM73,22h8v20h-8z"/>
</vector>''',encoding="utf-8")
m=Path("urban_tycoon_android/app/src/main/AndroidManifest.xml")
ms=m.read_text(encoding="utf-8").replace('android:label="URBAN TYCOON NEON"','android:label="URBAN TYCOON NEON" android:icon="@drawable/ic_launcher" android:roundIcon="@drawable/ic_launcher"')
m.write_text(ms,encoding="utf-8")


# Road construction mode, connected-road traffic, and distinct house models.
from pathlib import Path
p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

# Road controls under the map.
mapline='<div class="mapbottom"><small id="plotHint">Выбери свободный участок, чтобы построить здание.</small><button class="softbtn" id="rotate">⟳ Вращать город</button></div>'
controls='<div class="mapbottom"><small id="plotHint">Выбери участок или включи режим дорог.</small><button class="softbtn" id="rotate">⟳ Вращать город</button></div><div class="roadtools"><button class="roadtool" id="roadMode">🛣 Строить дороги</button><button class="roadtool" id="roadErase">⌫ Снос дорог</button><span id="roadCost">Сегмент: $45</span></div>'
s=s.replace(mapline,controls)

# Styling for the road controls.
s=s.replace('</head>','''<style>
.roadtools{display:flex;gap:7px;align-items:center;margin-top:8px;flex-wrap:wrap}
.roadtool{flex:1;min-width:120px;border:1px solid #70459a;background:linear-gradient(135deg,#261638,#160f22);color:#e9d5ff;border-radius:10px;padding:10px 8px;font-size:10px;font-weight:900}
.roadtool.active{background:linear-gradient(135deg,#a855f7,#6d28d9);border-color:#d8b4fe;color:white;box-shadow:0 0 16px #9333ea66}
#roadCost{font-size:9px;color:#c4b5fd;padding:0 4px}
</style></head>''')

# Save road segments per city. Existing saves receive a simple starter cross.
s=s.replace("sound:true,savedAt:Date.now()", "sound:true,roads:['H:2:0','H:2:1','H:2:2','H:2:3','V:0:2','V:1:2','V:2:2','V:3:2','V:4:2'],savedAt:Date.now()")
s=s.replace("s.construction=s.construction||{};", "s.construction=s.construction||{};s.roads=s.roads||['H:2:0','H:2:1','H:2:2','H:2:3','V:0:2','V:1:2','V:2:2','V:3:2','V:4:2'];")

# Replace fixed decorative road grid with player-owned road segments only.
start=s.find("  // Roads between the blocks.")
end=s.find("  // Buildings rise from their lots.",start)
if start>=0 and end>start:
    s=s[:start]+"  // Player-built connected road network.\n  drawRoadNetwork(ctx);\n"+s[end:]

# Replace free-roaming traffic with cars attached to the road graph.
start=s.find("  // Moving cars on the streets.")
end=s.find("  // Pedestrians walking along sidewalks.",start)
if start>=0 and end>start:
    s=s[:start]+"  // Vehicles follow connected road segments only.\n  drawTraffic(ctx,now);\n"+s[end:]

# Insert road graph and road editor helpers before nearestPlot.
anchor="function nearestPlot(clientX,clientY){"
helpers=r'''
const ROAD_COST=45;
let roadMode=false,roadErase=false;
const roadNode=(x,z)=>({x:-3.5+x*1.75,z:-4.375+z*1.75});
function roadEnds(id){
 const a=id.split(':'),type=a[0],z=Number(a[1]),x=Number(a[2]);
 if(type==='H')return [roadNode(x,z),roadNode(x+1,z)];
 return [roadNode(x,z),roadNode(x,z+1)];
}
function allRoadEdges(){
 const out=[];
 for(let z=0;z<=5;z++)for(let x=0;x<4;x++)out.push('H:'+z+':'+x);
 for(let z=0;z<5;z++)for(let x=0;x<=4;x++)out.push('V:'+z+':'+x);
 return out;
}
function drawRoadNetwork(ctx){
 ctx.save();ctx.lineCap='round';ctx.lineJoin='round';
 for(const id of (s.roads||[])){
  const [a,b]=roadEnds(id),p=project3D(a.x,-.035,a.z),q=project3D(b.x,-.035,b.z);
  ctx.strokeStyle='#05040a';ctx.lineWidth=19*cityZoom;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke();
  ctx.strokeStyle='#332044';ctx.lineWidth=14*cityZoom;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke();
  ctx.strokeStyle='#8b5cf6';ctx.globalAlpha=.72;ctx.lineWidth=1.5*cityZoom;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke();
  ctx.globalAlpha=.85;ctx.strokeStyle='#d8b4fe';ctx.lineWidth=.8*cityZoom;ctx.setLineDash([7*cityZoom,10*cityZoom]);ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke();ctx.setLineDash([]);
 }
 ctx.restore();
}
function nearestRoadSegment(ev){
 const r=cityCanvas.getBoundingClientRect(),x=(ev.clientX-r.left)*cityCanvas.width/r.width,y=(ev.clientY-r.top)*cityCanvas.height/r.height;
 let best=null,dist=Infinity;
 for(const id of allRoadEdges()){
  const [a,b]=roadEnds(id),pa=project3D(a.x,0,a.z),pb=project3D(b.x,0,b.z);
  const mx=(pa.x+pb.x)/2,my=(pa.y+pb.y)/2,d=Math.hypot(mx-x,(my-y)*1.1);
  if(d<dist){dist=d;best=id}
 }
 return dist<32?best:null;
}
function handleRoadTap(ev){
 const id=nearestRoadSegment(ev);if(!id){toast('Нажми ближе к линии между перекрёстками');return}
 const idx=s.roads.indexOf(id);
 if(roadErase){
  if(idx<0){toast('Здесь нет дороги');return}
  s.roads.splice(idx,1);s.cash+=Math.floor(ROAD_COST*.25);toast('Дорога удалена · возвращено $'+Math.floor(ROAD_COST*.25));note('Дорожный сегмент демонтирован');
 }else{
  if(idx>=0){toast('Дорога уже проложена');return}
  if(s.cash<ROAD_COST){toast('Нужно $'+ROAD_COST+' на участок дороги');return}
  s.cash-=ROAD_COST;s.roads.push(id);toast('Дорожный сегмент построен');note('Построен новый участок дороги');
 }
 save();renderStats();drawMap();
}
function setRoadMode(erase){
 roadMode=!roadMode||roadErase!==erase;roadErase=erase;
 $('roadMode').classList.toggle('active',roadMode&&!erase);
 $('roadErase').classList.toggle('active',roadMode&&erase);
 $('plotHint').textContent=roadMode?(erase?'Нажимай на дорогу, чтобы снести её.':'Нажимай между перекрёстками, чтобы проложить дорогу.'):'Выбери участок или включи режим дорог.';
 toast(roadMode?(erase?'Режим сноса дорог':'Режим строительства дорог'):'Режим дорог выключен');
}
$('roadMode').onclick=()=>setRoadMode(false);
$('roadErase').onclick=()=>setRoadMode(true);

let trafficCars=[];
function roadNeighbors(node){
 const [x,z]=node.split(':').map(Number),out=[];
 for(const id of (s.roads||[])){
  const parts=id.split(':'),type=parts[0],rz=Number(parts[1]),rx=Number(parts[2]);
  let a,b;
  if(type==='H'){a=rx+':'+rz;b=(rx+1)+':'+rz}
  else{a=rx+':'+rz;b=rx+':'+(rz+1)}
  if(a===node)out.push({id,to:b,from:a});
  else if(b===node)out.push({id,to:a,from:b});
 }
 return out;
}
function startCar(car){
 const edges=s.roads||[];if(!edges.length){car.edge=null;return}
 const id=edges[Math.floor(Math.random()*edges.length)],parts=id.split(':'),z=Number(parts[1]),x=Number(parts[2]);
 const a=parts[0]==='H'?x+':'+z:x+':'+z,b=parts[0]==='H'?(x+1)+':'+z:x+':'+(z+1);
 car.from=a;car.to=b;car.edge=id;car.t=Math.random();car.speed=.18+Math.random()*.10;
}
function drawTraffic(ctx,now){
 if(!s.roads||!s.roads.length){trafficCars=[];return}
 while(trafficCars.length<5){const c={};startCar(c);trafficCars.push(c)}
 trafficCars=trafficCars.filter(c=>c.edge&&s.roads.includes(c.edge));
 while(trafficCars.length<5){const c={};startCar(c);trafficCars.push(c)}
 const dt=Math.min(.05,Math.max(0,(now-(drawTraffic.last||now))/1000));drawTraffic.last=now;
 for(let i=0;i<trafficCars.length;i++){
  const car=trafficCars[i];car.t+=dt*car.speed;
  if(car.t>=1){
   const at=car.to,opts=roadNeighbors(at).filter(e=>e.id!==car.edge);
   const choices=opts.length?opts:roadNeighbors(at);
   if(!choices.length){startCar(car);continue}
   const e=choices[Math.floor(Math.random()*choices.length)];car.from=e.from;car.to=e.to;car.edge=e.id;car.t=0;
  }
  const [ax,az]=car.from.split(':').map(Number),[bx,bz]=car.to.split(':').map(Number);
  const a=roadNode(ax,az),b=roadNode(bx,bz),x=a.x+(b.x-a.x)*car.t,z=a.z+(b.z-a.z)*car.t;
  const horizontal=az===bz;
  cube3(ctx,x,.08,z,horizontal?.30:.19,.12,horizontal?.17:.30,['#f6c75c','#e7f2ef','#e47f70','#65c5d5','#d7d5ff'][i],false);
  const head=project3D(x,.22,z);ctx.fillStyle='#f5d0fe';ctx.globalAlpha=.8;ctx.fillRect(head.x-2,head.y,4,2);ctx.globalAlpha=1;
 }
}
'''
s=s.replace(anchor,helpers+"\n"+anchor)

# Road mode takes priority over plot selection.
s=s.replace("function plotClick(ev){\n  const best=nearestPlot", "function plotClick(ev){\n  if(roadMode){handleRoadTap(ev);return}\n  const best=nearestPlot")

# Make the building silhouettes more varied; houses receive a pitched roof and windows.
anchor="function shade(hex,amt){"
house=r'''
function drawBuildingModel(ctx,b,c,h,selected,now){
 const isHouse=b.id==='house',isCafe=b.id==='cafe',isShop=b.id==='shop';
 const w=b.id==='tower'?.72:b.id==='stadium'?1.25:b.id==='apartments'?1.12:isHouse?.88:.98;
 const d=b.id==='stadium'?1.12:isHouse?.82:.90;
 const bodyH=isHouse?h*.78:h;
 cube3(ctx,c.x,0,c.z,w,bodyH,d,b.color,selected);
 if(isHouse){
  const e=bodyH,ridge=bodyH+.30,half=w/2,dep=d/2;
  const f1=[project3D(c.x-half,e,c.z-dep),project3D(c.x+half,e,c.z-dep),project3D(c.x+half,ridge,c.z),project3D(c.x-half,ridge,c.z)];
  const f2=[project3D(c.x-half,e,c.z+dep),project3D(c.x+half,e,c.z+dep),project3D(c.x+half,ridge,c.z),project3D(c.x-half,ridge,c.z)];
  face3(ctx,f1,'#c084fc','#e9d5ff');face3(ctx,f2,'#7e22ce','#c084fc');
  const g=[project3D(c.x+half,e,c.z-dep),project3D(c.x+half,e,c.z+dep),project3D(c.x+half,ridge,c.z)];
  face3(ctx,g,'#a855f7','#e9d5ff');
  const win=project3D(c.x+.18,bodyH*.42,c.z+dep+.01);ctx.fillStyle='#f5d0fe';ctx.fillRect(win.x-3,win.y-4,6,7);
  const door=project3D(c.x-.20,bodyH*.27,c.z+dep+.02);ctx.fillStyle='#2b1740';ctx.fillRect(door.x-3,door.y-5,6,10);
 }else if(isCafe||isShop){
  const sign=project3D(c.x,bodyH*.72,c.z+d/2+.015);
  ctx.fillStyle=isCafe?'#f0abfc':'#c4b5fd';ctx.fillRect(sign.x-12*cityZoom,sign.y-4*cityZoom,24*cityZoom,6*cityZoom);
  ctx.fillStyle='#170d24';ctx.font='bold '+Math.max(6,7*cityZoom)+'px sans-serif';ctx.textAlign='center';ctx.fillText(isCafe?'CAFE':'SHOP',sign.x,sign.y+1*cityZoom);
 }
}
'''
s=s.replace(anchor,house+"\n"+anchor)

# Replace the generic one-size-fits-all building body with the dedicated model.
s=s.replace("cube3(ctx,c.x,0,c.z,1.05,h,.9,b.color,k===s.selected);", "drawBuildingModel(ctx,b,c,h,k===s.selected,now);")

# Increase plot click precision around the actual lot footprint.
s=s.replace("return dist<76?best:null;", "return dist<58?best:null;")

p.write_text(s,encoding="utf-8")


# Signature map overhaul: stable isometric island, layered streets and clean depth ordering.
from pathlib import Path
p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

# Use a stable, low-distortion isometric projection. This also keeps tap targets aligned.
a=s.find("const project3D=(x,y,z)=>{")
b=s.find("\n};",a)+3
projection="""const project3D=(x,y,z)=>{
  const a=cityYaw,ca=Math.cos(a),sa=Math.sin(a);
  const rx=x*ca-z*sa,rz=x*sa+z*ca;
  const pitch=.69;
  const depth=rz*.0+y;
  const perspective=1/(1+Math.max(-2,Math.min(2,rz*.008+y*.01)));
  return {x:360+rx*59*cityZoom*perspective,
    y:260+(rz*Math.cos(pitch)-y*Math.sin(pitch))*59*cityZoom*perspective,
    depth:rz};
};"""
if a>=0 and b>a: s=s[:a]+projection+s[b:]

# New map renderer: no decorative road grid through plots, no pedestrians walking through buildings.
a=s.find("function drawMap(){")
b=s.find("\nconst ROAD_COST",a)
draw=r"""function drawMap(){
  const ctx=cityCtx,W=cityCanvas.width,H=cityCanvas.height,now=performance.now();
  ctx.clearRect(0,0,W,H);
  // Deep-space backdrop and atmospheric halo.
  const bg=ctx.createLinearGradient(0,0,0,H);
  bg.addColorStop(0,'#10091c');bg.addColorStop(.52,'#090711');bg.addColorStop(1,'#05040a');
  ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
  const halo=ctx.createRadialGradient(360,245,20,360,245,360);
  halo.addColorStop(0,'#6d28d933');halo.addColorStop(.62,'#31204d18');halo.addColorStop(1,'#08061000');
  ctx.fillStyle=halo;ctx.fillRect(0,0,W,H);
  // Floating city island with a luminous shoreline.
  const island=[[-4.45,-5.15],[4.45,-5.15],[4.45,5.15],[-4.45,5.15]]
    .map(([x,z])=>project3D(x,-.20,z));
  ctx.save();ctx.shadowColor='#a855f7';ctx.shadowBlur=28*cityZoom;
  face3(ctx,island,'#171126','#a855f7');ctx.restore();
  const inner=[[-4.22,-4.92],[4.22,-4.92],[4.22,4.92],[-4.22,4.92]]
    .map(([x,z])=>project3D(x,-.10,z));
  face3(ctx,inner,'#171321','#382653');
  // Fine technical grid on the island base, clipped to the landmass.
  ctx.save();ctx.beginPath();inner.forEach((p,i)=>i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y));ctx.closePath();ctx.clip();
  ctx.strokeStyle='#8b5cf622';ctx.lineWidth=1;
  for(let x=-4.2;x<=4.21;x+=.5){const p=project3D(x,-.08,-5),q=project3D(x,-.08,5);ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke()}
  for(let z=-5;z<=5.01;z+=.5){const p=project3D(-4.3,-.08,z),q=project3D(4.3,-.08,z);ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke()}
  ctx.restore();

  // Landscaped plots with consistent spacing and a soft raised edge.
  const tiles=[];
  for(let z=0;z<5;z++)for(let x=0;x<4;x++){
    const c=tileCenter(x,z),p=project3D(c.x,0,c.z);
    tiles.push({x,z,c,depth:p.depth});
  }
  tiles.sort((a,b)=>a.depth-b.depth);
  for(const t of tiles){
    const c=t.c,sz=1.48;
    const pts=[[c.x-sz/2,c.z-sz/2],[c.x+sz/2,c.z-sz/2],[c.x+sz/2,c.z+sz/2],[c.x-sz/2,c.z+sz/2]]
      .map(([x,z])=>project3D(x,-.015,z));
    const plot=t.z*4+t.x,owned=buildingAt(s.district,plot),locked=s.district>0&&!s.unlocked.includes(s.district);
    ctx.save();ctx.shadowColor='#000';ctx.shadowBlur=8;ctx.shadowOffsetY=3;
    face3(ctx,pts,owned?'#211a2d':locked?'#171321':'#20182c',owned?'#7445a0':'#49315f');ctx.restore();
    // Tiny corner lights make the plot grid legible without clutter.
    const corners=pts;
    for(let i=0;i<4;i++){ctx.fillStyle=owned?'#a855f788':'#8b5cf655';ctx.beginPath();ctx.arc(corners[i].x,corners[i].y,1.8*cityZoom,0,Math.PI*2);ctx.fill()}
    if(!owned){
      const center=project3D(c.x,.02,c.z);
      ctx.save();ctx.shadowColor='#c084fc';ctx.shadowBlur=locked?0:12;
      ctx.fillStyle=locked?'#655477':'#d8b4fe';ctx.beginPath();ctx.arc(center.x,center.y,6.5*cityZoom,0,Math.PI*2);ctx.fill();ctx.restore();
      ctx.fillStyle='#160d24';ctx.font='bold 11px sans-serif';ctx.textAlign='center';ctx.fillText(locked?'×':'+',center.x,center.y+4);
    }
    if(s.selected===key(s.district,plot)){
      ctx.strokeStyle='#f0abfc';ctx.lineWidth=2.5;ctx.beginPath();
      ctx.ellipse((pts[0].x+pts[2].x)/2,(pts[0].y+pts[2].y)/2,34*cityZoom,17*cityZoom,0,0,Math.PI*2);ctx.stroke();
    }
  }

  // Draw only roads the player actually owns; the old full-screen grid is removed.
  drawRoadNetwork(ctx);

  // A subtle green/teal park island on a few unbuilt plots.
  for(const [x,z] of [[0,0],[3,4],[0,4]]){
    const plot=z*4+x;if(buildingAt(s.district,plot))continue;
    const c=tileCenter(x,z),p=project3D(c.x,0,c.z);
    ctx.fillStyle='#38b77a22';ctx.beginPath();ctx.ellipse(p.x,p.y,25*cityZoom,12*cityZoom,0,0,Math.PI*2);ctx.fill();
    for(const [dx,dz] of [[-.35,-.2],[.25,.18]]){
      const q=project3D(c.x+dx,.06,c.z+dz);
      ctx.fillStyle='#285b49';ctx.beginPath();ctx.ellipse(q.x,q.y-7*cityZoom,5*cityZoom,8*cityZoom,0,0,Math.PI*2);ctx.fill();
      ctx.fillStyle='#48b982';ctx.beginPath();ctx.arc(q.x,q.y-12*cityZoom,5*cityZoom,0,Math.PI*2);ctx.fill();
    }
  }

  // Buildings are drawn back-to-front after streets and landscaping.
  const objects=[];
  for(let z=0;z<5;z++)for(let x=0;x<4;x++){
    const plot=z*4+x,id=buildingAt(s.district,plot);if(!id)continue;
    const b=buildings.find(v=>v.id===id);if(!b)continue;
    const c=tileCenter(x,z),k=key(s.district,plot),started=s.construction?.[k]||0;
    const progress=started?Math.min(1,(Date.now()-started)/2200):1;
    const h=(.38+b.height/110)*progress;
    objects.push({depth:project3D(c.x,0,c.z).depth,draw:()=>{
      drawBuildingModel(ctx,b,c,h,k===s.selected,now);
      // Restrained lit windows, aligned to the building facade.
      const rows=Math.max(1,Math.min(4,Math.floor(h*2.1)));
      for(let row=0;row<rows;row++)for(let col=0;col<2;col++){
        const w=project3D(c.x-.22+col*.25,.22+row*.27,c.z+.47);
        ctx.fillStyle=(Math.sin(now/500+row*2+col+plot)>-.25)?'#f5d0fe':'#7c3aed';
        ctx.globalAlpha=.85;ctx.fillRect(w.x-1.7*cityZoom,w.y-2*cityZoom,3.3*cityZoom,4.5*cityZoom);
      }ctx.globalAlpha=1;
      if(progress<1){const p=project3D(c.x,h+.22,c.z);ctx.fillStyle='#f5d0fe';ctx.font='bold 10px sans-serif';ctx.textAlign='center';ctx.fillText('✦',p.x,p.y)}
    }});
  }
  // Cars stay on connected roads; no decorative pedestrians cross the plots.
  drawTraffic(ctx,now);
  objects.sort((a,b)=>a.depth-b.depth);objects.forEach(o=>o.draw());

  // Small district title and corner compass.
  ctx.fillStyle='#eadcff';ctx.font='800 15px system-ui';ctx.textAlign='center';
  ctx.shadowColor='#a855f7';ctx.shadowBlur=10;ctx.fillText(districts[s.district].name.toUpperCase(),360,535);ctx.shadowBlur=0;
  ctx.fillStyle='#c4b5fd';ctx.font='bold 10px system-ui';ctx.textAlign='right';ctx.fillText('N  ↑',690,28);
  if(s.construction){for(const [k,v] of Object.entries(s.construction)){if(Date.now()-v>2400)delete s.construction[k]}}
}
"""
if(a>=0&&b>a)s=s.slice(0,a)+draw+s.slice(b);
p.write_text(s,encoding:"utf-8");
