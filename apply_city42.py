from pathlib import Path
import re

p = Path("urban_tycoon_android/app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

pattern = r"function addBuilding\(g,b,c,plot,now\)\{.*?\n \}\n function camera\(\)"
replacement = r"""
 function addBuilding(g,b,c,plot,now){
  const id=b.id||'',x=c.x,z=c.z;
  const w=id==='tower'?.72:id==='stadium'?1.26:id==='apartments'?1.13:id==='house'?.91:id==='airport'?1.35:1.02;
  const d=id==='stadium'?1.12:id==='airport'?1.05:id==='house'?.88:.94;
  const h=Math.max(.78,Math.min(4.8,.62+(Number(b.height)||70)/67));
  const base=.07,body=h;
  const realisticPalette={cafe:'#b8754e',shop:'#b7aa8c',carwash:'#6e9ca8',restaurant:'#bd8050',house:'#c58b65',apartments:'#71889a',hotel:'#a58d9e',office:'#71899d',park:'#4c8b55',museum:'#b8a68d',tower:'#8195a3',stadium:'#89958c',school:'#d1b477',hospital:'#dce3e5',factory:'#777d82',airport:'#aab8bf',firestation:'#c75e54',library:'#a57a55'};
  const main=realisticPalette[id]||b.color||'#8054bd';
  const shadow=()=>sphere(g,x,.075,z,w*.69,.018,d*.68,'#090611',10,4);
  const foundation=(fw=w+.12,fd=d+.12)=>{box(g,x,.13,z,fw,.12,fd,'#51455c');box(g,x,.205,z,fw-.06,.035,fd-.06,'#a78bba')};
  const window=(wx,wy,wz,ww=.09,wh=.12)=>{box(g,wx,wy,wz,ww,wh,.035,'#fff0bd');box(g,wx,wy-wh*.62,wz+.006,ww+.025,.025,.045,'#65566e')};
  const sign=(label,color='#f5d0fe')=>{
   box(g,x,base+.56,z+d/2+.065,.70,.23,.055,'#3b244d');
   box(g,x,base+.56,z+d/2+.10,.62,.15,.025,color);
   // Raised sign lettering represented by individual illuminated blocks.
   const count=Math.min(7,label.length);
   for(let i=0;i<count;i++)box(g,x-(count-1)*.045+i*.09,base+.56,z+d/2+.12,.045,.045,.018,'#392343');
  };
  const bench=(bx,bz,rot=0)=>{
   box(g,bx,.24,bz,.52,.07,.17,'#8a5939');box(g,bx,.39,bz-.065,.52,.25,.07,'#94623f');
   for(const dx of [-.19,.19])box(g,bx+dx,.12,bz,.045,.22,.05,'#51414a');
  };
  const lamp=(lx,lz)=>{
   cylinder(g,lx,.48,lz,.025,.85,'#5d536b',7);
   sphere(g,lx,.94,lz,.10,.10,.10,'#ffe8a6',8,5);
  };
  shadow();
  if(id==='park'){
   // A proper landscaped park, not a solid building block.
   box(g,x,.105,z,1.42,.10,1.42,'#477b4c');
   box(g,x,.165,z,.96,.035,.96,'#b99a73');
   box(g,x,.19,z,.78,.025,.78,'#d1b48b');
   for(const [ox,oz,sc] of [[-.48,-.42,.92],[.42,-.43,.80],[-.43,.43,.72],[.45,.42,.95],[0,-.52,.62],[0,.48,.67]])tree(g,x+ox,z+oz,sc);
   // Winding paths, benches, bins and lanterns.
   box(g,x-.04,.215,z,.18,.035,1.08,'#d6bd91');
   box(g,x+.35,.218,z-.02,.72,.035,.15,'#d6bd91');
   bench(x-.22,z+.12);bench(x+.38,z-.26);
   cylinder(g,x-.05,.23,z+.02,.13,.06,'#5b9ab2',12);
   cylinder(g,x-.05,.28,z+.02,.095,.05,'#b5e7ee',12);
   for(const [ox,oz] of [[-.60,.10],[.58,.12],[.04,-.60]])lamp(x+ox,z+oz);
   for(const [ox,oz] of [[-.28,-.20],[.26,.24],[-.52,.50]])sphere(g,x+ox,.23,z+oz,.10,.09,.10,'#d0a6df',8,5);
  }else if(id==='house'){
   foundation(.99,.96);
   box(g,x,base+.65,z,.88,1.05,.82,main);
   gable(g,x,base+1.18,z,.98,.46,.94,'#785044');
   box(g,x,base+.20,z+.43,.19,.40,.035,'#5b3b32');
   window(x-.25,base+.72,z+.43,.16,.18);window(x+.25,base+.72,z+.43,.16,.18);
   box(g,x,base+.08,z+.63,.50,.07,.30,'#c7a17e');
   box(g,x,base+1.54,z-.12,.13,.08,.13,'#6e5a56');
  }else if(id==='carwash'){
   foundation(1.12,1.10);
   // Open-sided wash bay with a broad roof and visible service lanes.
   for(const ox of [-.43,.43])for(const oz of [-.34,.34])box(g,x+ox,base+.68,z+oz,.075,1.25,.075,'#e1e6e9');
   box(g,x,base+1.34,z,1.12,.15,1.02,'#5b9bad');
   box(g,x,base+1.43,z,1.17,.045,1.07,'#b8e4eb');
   box(g,x,base+.26,z+.39,.80,.34,.06,'#254d5d');
   box(g,x,base+.28,z+.43,.52,.19,.04,'#9bd8e3');
   for(let i=0;i<5;i++)cylinder(g,x-.34+i*.17,base+.55,z+.42,.025,.50,'#3c9bb4',6);
   box(g,x,base+1.58,z-.02,.70,.22,.12,'#17495b');
   for(let i=0;i<4;i++)box(g,x-.24+i*.16,base+1.58,z+.05,.06,.08,.025,'#e2fbff');
   // Hose reel and vacuum station.
   cylinder(g,x-.50,base+.37,z-.30,.12,.08,'#253c4a',10);
   cylinder(g,x-.50,base+.39,z-.30,.075,.09,'#63bfd1',10);
  }else if(id==='cafe'){
   foundation(1.08,1.02);
   box(g,x,base+.59,z,.96,1.0,.88,'#b8754e');
   box(g,x,base+1.13,z,.99,.10,.92,'#654538');
   // Awning and large front windows.
   box(g,x,base+.82,z+.46,.82,.22,.06,'#f1d7b6');
   for(let i=0;i<5;i++)box(g,x-.34+i*.17,base+.82,z+.50,.075,.22,.035,i%2?'#b95d64':'#f3d9b8');
   window(x-.27,base+.45,z+.45,.20,.25);window(x+.27,base+.45,z+.45,.20,.25);
   sign('CAFE','#f6d2a7');
   // Oversized rooftop coffee-cup symbol: cup, handle, coffee surface and steam.
   cylinder(g,x,base+1.48,z-.05,.23,.34,'#f5e8d4',14);
   cylinder(g,x,base+1.66,z-.05,.235,.045,'#704632',14);
   cylinder(g,x,base+1.69,z-.05,.19,.025,'#4b2d25',14);
   sphere(g,x+.25,base+1.52,z-.05,.105,.105,.08,'#f5e8d4',10,7);
   sphere(g,x+.25,base+1.52,z-.05,.055,.055,.045,'#3b2730',8,5);
   for(let i=0;i<3;i++){sphere(g,x-.10+i*.10,base+1.88+(i%2)*.07,z-.05,.035,.13,.035,'#d8d0d5',7,5)}
  }else if(id==='shop'||id==='restaurant'){
   foundation();
   box(g,x,base+body/2,z,w,body,d,main);
   box(g,x,base+body+.045,z,w+.055,.09,d+.055,'#b7a7a0');
   box(g,x,base+.43,z+d/2+.025,w*.72,.43,.045,'#243d4a');
   for(let i=0;i<3;i++)window(x-.28+i*.28,base+.48,z+d/2+.06,.13,.24);
   sign(id==='shop'?'MARKET':'BISTRO',id==='shop'?'#f7e6a8':'#f5c2a6');
   box(g,x,base+.18,z+d/2+.09,.15,.34,.04,'#523c36');
   if(id==='restaurant'){box(g,x,base+body+.17,z,.62,.18,.62,'#72503c');cylinder(g,x,base+body+.29,z,.18,.08,'#d7a96c',10)}
  }else{
   foundation();
   box(g,x,base+body/2,z,w,body,d,main);
   box(g,x,base+body+.045,z,w+.055,.09,d+.055,'#b2a7a0');
   const floors=Math.max(2,Math.min(12,Math.floor(body/.30)));
   const cols=Math.max(2,Math.floor(w/.22));
   for(let row=0;row<floors;row++)for(let col=0;col<cols;col++){
    const lit=Math.sin(now*.0018+plot*1.7+row*2.2+col*1.3)>.12;
    const wx=x-w*.34+col*(w*.68/Math.max(1,cols-1)),wy=base+.25+row*(Math.max(.15,body-.42)/floors);
    window(wx,wy,z+d/2+.018,.085,.115);
    if(w>.9)box(g,x+w/2+.018,wy,z-d*.32+col*.15,.035,.11,.08,lit?'#ffe5a8':'#514363');
   }
   if(id==='apartments'||id==='hotel'||id==='office'){
    for(let floor=0;floor<Math.min(5,floors);floor++){
     const yy=base+.40+floor*.34;
     box(g,x,yy,z+d/2+.07,w*.88,.045,.12,'#766779');
    }
   }
   if(id==='firestation'){
    box(g,x,base+.52,z+d/2+.045,.58,.52,.055,'#f1eee8');
    box(g,x,base+.52,z+d/2+.08,.40,.32,.025,'#c54d48');
    box(g,x,base+body+.16,z,.72,.16,.60,'#b84b49');
   }else if(id==='school'){
    box(g,x,base+body+.16,z,.70,.18,.70,'#d7b36b');
    box(g,x,base+body+.28,z,.10,.12,.10,'#f4e3b8');
   }else if(id==='hospital'){
    box(g,x,base+body+.19,z,.64,.20,.60,'#e7ecee');
    box(g,x,base+body+.30,z,.12,.34,.07,'#d85c66');
    box(g,x,base+body+.30,z,.34,.12,.07,'#d85c66');
   }else if(id==='library'){
    for(let i=0;i<4;i++)box(g,x-.30+i*.20,base+body+.13,z,.10,.24,.22,['#b75d55','#d2aa57','#6c8c9a','#7c9a6b'][i]);
   }else if(id==='factory'){
    for(let i=0;i<2;i++){cylinder(g,x-.28+i*.55,base+body+.37,z-.25,.12,.72,'#85858c',9);sphere(g,x-.28+i*.55,base+body+.76,z-.25,.14,.08,.14,'#a9a4ac',8,5)}
    box(g,x,base+.28,z+d/2+.05,.52,.24,.07,'#4b5158');
   }else if(id==='tower'){
    cylinder(g,x,base+body+.38,z,.055,.72,'#ddd1ed',8);
    sphere(g,x,base+body+.82,z,.11,.11,.11,'#f0c4ff',8,5);
   }else if(id==='stadium'){
    box(g,x,base+body+.12,z,w*.72,.08,d*.70,'#62996b');
    box(g,x,base+body+.22,z,w*.82,.06,d*.80,'#c4b8a8');
   }else if(id==='airport'){
    box(g,x,base+body+.18,z,w*.5,.34,d*.75,'#d7c8f2');
    box(g,x+w*.30,base+body+.36,z,.16,.68,.18,'#bca1e6');
    box(g,x,base+.20,z+d/2+.08,.60,.25,.04,'#54778b');
   }else if(id==='museum'){
    for(let i=0;i<4;i++)cylinder(g,x-.36+i*.24,base+body*.55,z+d/2+.07,.045,body*.8,'#e6d9c9',8);
    box(g,x,base+body+.16,z,.72,.15,.68,'#d9c7aa');
   }else if(id==='hotel'||id==='office'){
    box(g,x,base+body+.13,z,.72,.16,.70,'#c5b7d0');
    for(let i=0;i<3;i++)box(g,x-.24+i*.24,base+body+.23,z,.12,.06,.12,'#f4e4b7');
   }
  }
  if(String(s.district)+'_'+plot===String(s.selected)){
   box(g,x,.105,z,w+.22,.035,d+.22,'#f0abfc');
  }
 }
 function camera()"""
s, n = re.subn(pattern, replacement, s, count=1, flags=re.S)
if n != 1:
    raise RuntimeError(f"Could not replace WebGL building model function: matches={n}")

p.write_text(s, encoding="utf-8")
print("Detailed unique 3D building models applied")

# Rebuild with the detailed-model workflow step enabled.
