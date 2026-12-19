from pathlib import Path
import re

p = Path("urban_tycoon_android/app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

css = r"""
.command-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0}
.command-metric{background:linear-gradient(145deg,#241638,#130d20);border:1px solid #553477;border-radius:14px;padding:11px;min-width:0}
.command-metric span{display:block;color:#bba8d1;font-size:9px}
.command-metric strong{display:block;color:#f0d8ff;font:800 17px Outfit;margin-top:5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.command-metric small{display:block;color:#a78cbd;font-size:8px;margin-top:3px}
.command-tabs{display:flex;gap:6px;overflow:auto;margin:10px 0;scrollbar-width:none}
.command-tab{border:1px solid #573878;background:#21152f;color:#c9b5df;border-radius:9px;padding:8px 10px;font-size:9px;white-space:nowrap}
.command-tab.active{background:#a855f7;color:#fff;border-color:#d8b4fe;font-weight:900}
.command-detail{background:#100b19;border:1px solid #3b2752;border-radius:12px;padding:11px;min-height:110px}
.command-line{display:flex;justify-content:space-between;gap:10px;padding:7px 0;border-bottom:1px solid #ffffff0d;font-size:9px}
.command-line:last-child{border-bottom:0}
.command-line span{color:#a99abb}.command-line b{text-align:right;color:#f2e8ff}
.sound-row{display:flex;align-items:center;gap:9px;margin-top:9px;color:#cbb9df;font-size:10px}
.sound-row input{flex:1;accent-color:#c084fc}
@media(min-width:650px){.command-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
"""
s=s.replace("</style>\n<style>",css+"\n</style>\n<style>",1) if "</style>\n<style>" in s else s.replace("</style>",css+"</style>",1)

panel = r"""
<section class="panel" id="commandPanel">
 <div class="head"><h2>ЦЕНТР УПРАВЛЕНИЯ ГОРОДОМ</h2><span class="pill">ПОДРОБНАЯ СТАТИСТИКА</span></div>
 <div class="command-grid">
  <div class="command-metric"><span>ЧИСТЫЙ ДОХОД</span><strong id="dashIncome">$0</strong><small>в секунду · без расходов</small></div>
  <div class="command-metric"><span>НАСЕЛЕНИЕ</span><strong id="dashPopulation">0</strong><small>расчётная численность</small></div>
  <div class="command-metric"><span>РАЙОНЫ</span><strong id="dashDistricts">1 / 6</strong><small>открыто территорий</small></div>
  <div class="command-metric"><span>ОПЫТ ГОРОДА</span><strong id="dashXP">0</strong><small id="dashLevel">до следующего уровня</small></div>
 </div>
 <div class="command-tabs">
  <button class="command-tab active" data-command="finance">Финансы</button>
  <button class="command-tab" data-command="residents">Жители</button>
  <button class="command-tab" data-command="assets">Недвижимость</button>
  <button class="command-tab" data-command="progress">Развитие</button>
 </div>
 <div class="command-detail" id="commandDetail"></div>
</section>
"""
needle = '<section class="panel"><div class="head"><h2>ТВОЙ НЕОНОВЫЙ ГОРОД</h2>'
if 'id="commandPanel"' not in s:
    if needle not in s: raise RuntimeError("Map panel insertion point not found")
    s=s.replace(needle,panel+needle,1)

# Add a distinct, layered sound palette while keeping the existing mute toggle.
old = "function beep(freq=560,dur=.08){if(!s.sound)return;try{ac??=new(window.AudioContext||window.webkitAudioContext)();if(ac.state==='suspended')ac.resume();let o=ac.createOscillator(),g=ac.createGain();o.type='triangle';o.frequency.value=freq;g.gain.setValueAtTime(.04,ac.currentTime);g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+dur);o.connect(g);g.connect(ac.destination);o.start();o.stop(ac.currentTime+dur)}catch(e){}}"
new = r"""function beep(freq=560,dur=.08){
 if(!s.sound)return;
 try{
  ac??=new(window.AudioContext||window.webkitAudioContext)();
  if(ac.state==='suspended')ac.resume();
  const o=ac.createOscillator(),g=ac.createGain(),v=Number(s.volume??.65);
  o.type='triangle';o.frequency.value=freq;
  g.gain.setValueAtTime(.045*v,ac.currentTime);
  g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+dur);
  o.connect(g);g.connect(ac.destination);o.start();o.stop(ac.currentTime+dur);
 }catch(e){}
}
function playSfx(kind){
 if(!s.sound)return;
 const seq={
  build:[[150,.11,'sawtooth'],[260,.13,'triangle'],[390,.18,'triangle']],
  money:[[520,.07,'sine'],[780,.10,'sine'],[1040,.13,'sine']],
  upgrade:[[330,.09,'triangle'],[494,.10,'triangle'],[660,.13,'triangle'],[990,.18,'sine']],
  quest:[[440,.10,'sine'],[660,.12,'sine'],[880,.16,'sine'],[1320,.22,'sine']],
  click:[[600,.035,'sine']]
 }[kind]||[[560,.08,'triangle']];
 try{
  ac??=new(window.AudioContext||window.webkitAudioContext)();
  if(ac.state==='suspended')ac.resume();
  let t=ac.currentTime;
  for(const [freq,dur,type] of seq){
   const o=ac.createOscillator(),g=ac.createGain(),v=Number(s.volume??.65);
   o.type=type;o.frequency.setValueAtTime(freq,t);
   g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.035*v,t+.012);
   g.gain.exponentialRampToValueAtTime(.0001,t+dur);
   o.connect(g);g.connect(ac.destination);o.start(t);o.stop(t+dur+.01);t+=dur*.72;
  }
 }catch(e){}
}"""
if old in s:s=s.replace(old,new,1)
else: print("Existing beep signature differs; layered sound function not substituted")

# Dashboard calculations use only the game's actual stored economy/buildings.
marker = "function renderStats(){"
dash = r"""
let commandTab='finance';
function cityPopulation(){
 let n=0;
 for(const id of Object.values(s.plots)){
  if(id==='house')n+=18;
  else if(id==='apartments')n+=64;
  else if(id==='hotel')n+=28;
  else if(id==='school')n+=12;
  else if(id==='hospital')n+=20;
  else if(id==='office')n+=35;
  else if(id==='factory')n+=22;
  else n+=4;
 }
 return n;
}
function renderCommand(){
 const count=Object.keys(s.plots).length,rate=income(),pop=cityPopulation();
 $('dashIncome').textContent='+$'+fmt(rate);
 $('dashPopulation').textContent=fmt(pop);
 $('dashDistricts').textContent=s.unlocked.length+' / '+districts.length;
 $('dashXP').textContent=fmt(s.xp||0);
 $('dashLevel').textContent='уровень '+s.level+' · '+Math.max(0,(s.level*500)-(s.xp||0))+' XP до следующего';
 const counts={};
 Object.values(s.plots).forEach(id=>counts[id]=(counts[id]||0)+1);
 let rows=[];
 if(commandTab==='finance'){
  rows=[['Доступный баланс','$'+fmt(s.cash)],['Доход зданий в секунду','+$'+fmt(rate)],['Доход за минуту','+$'+fmt(rate*60)],['Доход за час','+$'+fmt(rate*3600)],['Всего заработано','$'+fmt(s.total||0)],['Множитель дохода','×'+Number(s.mult||1).toFixed(2)],['Расходы на содержание','$0 · пока не включены']];
 }else if(commandTab==='residents'){
  rows=[['Расчётное население',fmt(pop)+' жителей'],['Рейтинг города',Math.round(s.rating||72)+'/100'],['Уровень города',String(s.level)],['Постройки для жилья',String((counts.house||0)+(counts.apartments||0))],['Общественные здания',String((counts.school||0)+(counts.hospital||0)+(counts.library||0)+(counts.park||0))],['Запрос жителей',s.cityEvent?.title||'Следующая цель появится по мере развития']];
 }else if(commandTab==='assets'){
  rows=[['Всего зданий',String(count)],['Бизнес',String(Object.entries(counts).filter(([id])=>buildings.find(b=>b.id===id)?.type==='business').reduce((a,[,v])=>a+v,0))],['Жильё',String(Object.entries(counts).filter(([id])=>buildings.find(b=>b.id===id)?.type==='homes').reduce((a,[,v])=>a+v,0))],['Особые объекты',String(Object.entries(counts).filter(([id])=>buildings.find(b=>b.id===id)?.type==='landmark').reduce((a,[,v])=>a+v,0))],['Открытые районы',s.unlocked.map(i=>districts[i].name).join(', ')],['Улучшения куплены',String(s.up.length)+' / '+upgrades.length]];
  buildings.filter(b=>counts[b.id]).forEach(b=>rows.push([b.name,counts[b.id]+' шт. · +$'+fmt(b.rate*counts[b.id]*s.mult)+'/сек']));
 }else{
  rows=[['Следующий уровень',''+Math.max(0,s.level*500-(s.xp||0))+' XP'],['Прогресс опыта',Math.floor((s.xp||0))+' / '+s.level*500+' XP'],['Рейтинг',''+Math.round(s.rating||72)+' / 100'],['Открыто районов',s.unlocked.length+' из '+districts.length],['Построено объектов',String(count)],['Следующая цель',nextCivicEvent()?.title||'Построй больше зданий']];
 }
 $('commandDetail').innerHTML=rows.map(([a,b])=>'<div class="command-line"><span>'+a+'</span><b>'+b+'</b></div>').join('');
 document.querySelectorAll('.command-tab').forEach(x=>x.classList.toggle('active',x.dataset.command===commandTab));
}
"""
if "function renderCommand()" not in s:
    s=s.replace(marker,dash+marker,1)

# Wire dashboard rendering into the main render and the periodic stats tick.
s=s.replace("function render(){renderStats();drawMap();", "function render(){renderStats();renderCommand();drawMap();",1)
s=s.replace("tickCivicEvent(now);renderStats();drawCatalog();", "tickCivicEvent(now);renderStats();renderCommand();drawCatalog();",1)

# Add sound volume control to the existing settings modal.
if 'id="soundVolume"' not in s:
    s=s.replace('<button id="save">Сохранить сейчас</button>', '<div class="sound-row">Громкость эффектов <input id="soundVolume" type="range" min="0" max="1" step=".05" value=".65"></div><button id="save">Сохранить сейчас</button>',1)
    s=s.replace("s.sound=!s.sound;$('sound').textContent", "s.sound=!s.sound;save();$('sound').textContent",1)
    s=s.replace("$('menu').onclick=()=>$('modal').classList.add('open');", "$('menu').onclick=()=>{$('modal').classList.add('open');$('soundVolume').value=s.volume??.65};$('soundVolume').oninput=e=>{s.volume=Number(e.target.value);save()};",1)

# Bind tab interactions.
if "data-command" not in s[s.find("document.addEventListener('click'"):]:
    s=s.replace("document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>{", "document.querySelectorAll('.command-tab').forEach(b=>b.addEventListener('click',()=>{commandTab=b.dataset.command;renderCommand()}));\ndocument.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>{",1)

# Replace generic action sounds with event-specific sounds.
s=s.replace("beep(820,.13);note('Построено:", "playSfx('build');note('Построено:",1)
s=s.replace("beep(900);toast('Здание улучшено')", "playSfx('upgrade');toast('Здание улучшено')",1)
s=s.replace("beep(980,.18);s.nextEventAt", "playSfx('quest');s.nextEventAt",1)
s=s.replace("beep(950);toast('Город стал эффективнее!')", "playSfx('upgrade');toast('Город стал эффективнее!')",1)

p.write_text(s,encoding="utf-8")
print("URBAN TYCOON 4.3 management dashboard and custom sound system applied")
