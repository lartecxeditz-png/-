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
