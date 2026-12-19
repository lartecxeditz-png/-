from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

tree = r"""
 function tree(g,x,z,scale=1){
  // Layered, richly coloured foliage with visible leaf clusters and natural bark.
  const variant=Math.abs(Math.floor((x*127.13+z*311.71)*10))%5;
  const trunk=variant===4?'#6a4934':'#765039';
  const bark=variant===4?'#8a6445':'#986746';
  cylinder(g,x,.39*scale,z,.082*scale,.78*scale,trunk,10);
  cylinder(g,x,.56*scale,z,.045*scale,.52*scale,bark,8);
  // Exposed branch forks under the crown.
  sphere(g,x-.18*scale,.76*scale,z,.105*scale,.25*scale,.10*scale,bark,8,5);
  sphere(g,x+.18*scale,.79*scale,z+.02*scale,.105*scale,.24*scale,.10*scale,bark,8,5);
  const conifer=variant===4;
  if(conifer){
   // Evergreen: several overlapping tiers rather than one smooth lollipop.
   const tiers=[[.86,.39,'#174b32'],[1.10,.33,'#1d633b'],[1.32,.25,'#287746'],[1.51,.16,'#3b9250']];
   for(const [yy,rr,col] of tiers){
    sphere(g,x,yy*scale,z,rr*scale,.34*scale,rr*scale,col,12,8);
    for(let i=0;i<7;i++){
     const a=i*Math.PI*2/7;
     sphere(g,x+Math.cos(a)*rr*.63*scale,yy*scale-.06*scale,z+Math.sin(a)*rr*.63*scale,.13*scale,.20*scale,.13*scale,i%2?'#2b8248':'#3b9854',8,5);
    }
   }
  }else{
   const palette=['#145b35','#1c713d','#258348','#31964c','#43a957','#55b962','#267d42'];
   // Main crown volume with asymmetrical overlapping foliage masses.
   sphere(g,x,.99*scale,z,.43*scale,.43*scale,.42*scale,'#1b6a3b',14,9);
   const blobs=[
    [-.25,.91,.05,.30,.32,.29], [.25,.96,-.08,.31,.34,.30],
    [-.08,1.20,-.10,.30,.32,.29], [.17,1.16,.19,.28,.30,.27],
    [-.31,1.10,.20,.25,.28,.25], [.34,1.12,.12,.24,.28,.25],
    [0,.83,-.25,.27,.25,.25], [.02,1.35,.02,.22,.24,.22]
   ];
   blobs.forEach((v,i)=>sphere(g,x+v[0]*scale,v[1]*scale,z+v[2]*scale,v[3]*scale,v[4]*scale,v[5]*scale,palette[(i+variant)%palette.length],12,8));
   // Small leaf-like ellipsoids add a textured silhouette and varied highlights.
   for(let i=0;i<18;i++){
    const a=i*2.399963+variant*.71;
    const ring=.22+((i*7)%9)/35;
    const yy=.88+((i*13)%11)/22;
    const lx=x+Math.cos(a)*ring*scale;
    const lz=z+Math.sin(a)*ring*scale;
    const ly=yy*scale;
    const col=palette[(i*3+variant)%palette.length];
    sphere(g,lx,ly,lz,.105*scale,.125*scale,.095*scale,col,7,5);
   }
  }
  // A few tiny warm highlights make the crown read as leaves in sunlight.
  for(let i=0;i<4;i++){
   const a=i*1.57+variant;
   sphere(g,x+Math.cos(a)*.24*scale,1.18*scale,z+Math.sin(a)*.24*scale,.045*scale,.055*scale,.045*scale,'#83cf70',6,4);
  }
 }
"""
s,n=re.subn(r"function tree\(g,x,z,scale=1\)\s*\{.*?\n\s*\}\s*(?=function addBuilding)",tree+"\n function addBuilding",s,count=1,flags=re.S)
if n!=1:
 raise RuntimeError(f"Tree renderer replacement failed: {n}")
p.write_text(s,encoding="utf-8")
print("Replaced placeholder trees with textured broadleaf and evergreen models")
