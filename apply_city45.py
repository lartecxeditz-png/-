from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

css = r"""
.resident-overview{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:9px 0}
.resident-stat{padding:10px;border:1px solid #51336b;border-radius:12px;background:linear-gradient(145deg,#21142f,#100b19)}
.resident-stat span{display:block;color:#bba8d1;font-size:9px}
.resident-stat b{display:block;color:#f0d8ff;font:800 16px Outfit;margin-top:4px}
.resident-stat small{display:block;color:#a78cbd;font-size:8px;margin-top:3px}
.resident-bar{height:7px;background:#30213d;border-radius:10px;overflow:hidden;margin:7px 0}
.resident-bar i{display:block;height:100%;background:linear-gradient(90deg,#a855f7,#4ade80);border-radius:10px}
.resident-note{padding:8px 10px;margin:7px 0;border-radius:9px;background:#241638;color:#cdb9e1;font-size:9px;line-height:1.5}
@media(min-width:650px){.resident-overview{grid-template-columns:repeat(4,minmax(0,1fr))}}
"""
if ".resident-overview" not in s:
    s=s.replace("</style>",css+"</style>",1)

# Add a visible satisfaction metric beside the existing population metric.
if 'id="dashSatisfaction"' not in s:
    old='<div class="command-metric"><span>НАСЕЛЕНИЕ</span><strong id="dashPopulation">0</strong><small>расчётная численность</small></div>'
    new=old+'\n  <div class="command-metric"><span>ДОВОЛЬСТВО ЖИТЕЛЕЙ</span><strong id="dashSatisfaction">75%</strong><small>настроение горожан</small></div>'
    if old not in s: raise RuntimeError("Population dashboard metric anchor not found")
    s=s.replace(old,new,1)

# Persist a resident ledger inside the existing city save.
if "s.populationLedger" not in s:
    marker="let tab='all',ac=null,toastTimer=null;"
    init=r"""
if(!s.populationLedger){
 s.populationLedger={current:0,movedIn:0,movedOut:0,satisfaction:75,missedRequests:0,lastTick:Date.now(),history:[]};
}
"""
    if marker not in s: raise RuntimeError("Game state initialization anchor not found")
    s=s.replace(marker,init+marker,1)

# Estimate city capacity from the actual buildings, then maintain a persistent population.
start=s.find("function cityPopulation(){")
end=s.find("\nfunction renderCommand(){",start)
if start<0 or end<0: raise RuntimeError("Dashboard population function not found")
pop=r"""
function cityCapacity(){
 let capacity=0;
 for(const id of Object.values(s.plots)){
  if(id==='house')capacity+=600;
  else if(id==='apartments')capacity+=2600;
  else if(id==='hotel')capacity+=180;
  else if(id==='office')capacity+=140;
  else if(id==='school')capacity+=90;
  else if(id==='hospital')capacity+=120;
  else if(id==='factory')capacity+=160;
  else capacity+=35;
 }
 return capacity;
}
function cityPopulation(){
 const p=s.populationLedger;
 const cap=cityCapacity();
 if(!p.current && cap>0)p.current=Math.round(cap*.62);
 return Math.max(0,Math.round(p.current||0));
}
function updatePopulation(now){
 const p=s.populationLedger,cap=cityCapacity();
 if(!p.lastTick)p.lastTick=now;
 if(now-p.lastTick<30000)return;
 const elapsed=Math.min(8,Math.floor((now-p.lastTick)/30000));
 p.lastTick=now;
 for(let i=0;i<elapsed;i++){
  const current=cityPopulation();
  if(cap>current && p.satisfaction>=55){
   const arriving=Math.min(cap-current,Math.max(1,Math.round(current*.0025)));
   p.current=current+arriving;p.movedIn+=arriving;
  }else if(p.satisfaction<38 && current>0){
   const leaving=Math.min(current,Math.max(1,Math.round(current*.0015)));
   p.current=current-leaving;p.movedOut+=leaving;
  }
 }
 if(p.history.length===0 || now-p.history[p.history.length-1].time>300000){
  p.history.push({time:now,population:cityPopulation()});
  if(p.history.length>24)p.history.shift();
 }
}
"""
s=s[:start]+pop+s[end:]

# Refresh the dashboard and expose detailed population accounting.
s=s.replace("$('dashPopulation').textContent=fmt(pop);",
            "$('dashPopulation').textContent=fmt(pop);\\n $('dashSatisfaction').textContent=Math.round(s.populationLedger.satisfaction)+'%';",1)

old="""}else if(commandTab==='residents'){
  rows=[['Расчётное население',fmt(pop)+' жителей'],['Рейтинг города',Math.round(s.rating||72)+'/100'],['Уровень города',String(s.level)],['Постройки для жилья',String((counts.house||0)+(counts.apartments||0))],['Общественные здания',String((counts.school||0)+(counts.hospital||0)+(counts.library||0)+(counts.park||0))],['Запрос жителей',s.cityEvent?.title||'Следующая цель появится по мере развития']];
 }"""
new="""}else if(commandTab==='residents'){
  const p=s.populationLedger,cap=cityCapacity(),vacant=Math.max(0,cap-pop);
  $('commandDetail').innerHTML='<div class="resident-overview">'+
   '<div class="resident-stat"><span>ЖИВУТ В ГОРОДЕ</span><b>'+fmt(pop)+'</b><small>текущее население</small></div>'+
   '<div class="resident-stat"><span>ПРИЕХАЛИ</span><b style="color:#86efac">+'+fmt(p.movedIn)+'</b><small>за всё время</small></div>'+
   '<div class="resident-stat"><span>УЕХАЛИ</span><b style="color:#fca5a5">-'+fmt(p.movedOut)+'</b><small>за всё время</small></div>'+
   '<div class="resident-stat"><span>СВОБОДНЫЕ МЕСТА</span><b>'+fmt(vacant)+'</b><small>расчётная вместимость</small></div></div>'+
   '<div class="command-line"><span>Удовлетворённость</span><b>'+Math.round(p.satisfaction)+' / 100</b></div>'+
   '<div class="resident-bar"><i style="width:'+Math.max(0,Math.min(100,p.satisfaction))+'%"></i></div>'+
   '<div class="command-line"><span>Жилищная вместимость</span><b>'+fmt(cap)+' человек</b></div>'+
   '<div class="command-line"><span>Невыполненные запросы</span><b>'+p.missedRequests+'</b></div>'+
   '<div class="command-line"><span>Изменение населения</span><b>'+(p.movedIn-p.movedOut>=0?'+':'')+fmt(p.movedIn-p.movedOut)+'</b></div>'+
   '<div class="resident-note">Жители приезжают, когда в городе есть свободное жильё и высокий уровень довольства. Просроченные запросы снижают доверие и могут привести к отъезду горожан. Новые жители не появляются сверх вместимости жилья.</div>'+
   '<div class="command-line"><span>Активный запрос</span><b>'+(s.cityEvent?.title||'Нет активного запроса')+'</b></div>';
  return;
 }"""
if old not in s: raise RuntimeError("Residents dashboard section not found")
s=s.replace(old,new,1)

# Requests only start when affordable in the existing progression system.
# Give an active, affordable request a generous time window; waiting to save money is never penalized.
if "expiresAt" not in s:
    s=s.replace("s.cityEvent={...e,deadline:0,done:false};",
                "s.cityEvent={...e,deadline:0,expiresAt:Date.now()+180000,done:false};",1)

# Expiring an ignored request causes a visible, gradual population loss and lowers satisfaction.
needle=" if(hasCivicBuilding(e.building)){"
failure=r"""
 if(!e.done && now>=(e.expiresAt||Number.MAX_SAFE_INTEGER)){
  const p=s.populationLedger;
  const leaving=Math.min(cityPopulation(),Math.max(100,Math.round(cityPopulation()*.05)));
  p.current=Math.max(0,cityPopulation()-leaving);
  p.movedOut+=leaving;
  p.missedRequests++;
  p.satisfaction=Math.max(10,p.satisfaction-12);
  note('Запрос жителей не выполнен: '+e.title+'. Город покинули '+fmt(leaving)+' жителей.');
  toast('Часть жителей уехала: запрос не выполнен');
  s.cityEvent=null;s.nextEventAt=now+20000;save();renderCommand();renderCivicEvent();return;
 }
"""
if "Запрос жителей не выполнен:" not in s:
    if needle not in s: raise RuntimeError("Civic request completion anchor not found")
    s=s.replace(needle,failure+needle,1)

# Completing requests improves satisfaction and attracts residents over time.
s=s.replace("e.done=true;s.cash+=e.reward;s.rating=Math.min(100,(s.rating||72)+6);",
            "e.done=true;s.cash+=e.reward;s.rating=Math.min(100,(s.rating||72)+6);s.populationLedger.satisfaction=Math.min(100,s.populationLedger.satisfaction+7);",1)

# Update population as part of the existing periodic game loop.
if "updatePopulation(now);" not in s:
    target="tickCivicEvent(now);renderStats();renderCommand();drawCatalog();"
    if target not in s: raise RuntimeError("Main game tick anchor not found")
    s=s.replace(target,"tickCivicEvent(now);updatePopulation(now);renderStats();renderCommand();drawCatalog();",1)

p.write_text(s,encoding="utf-8")
print("URBAN TYCOON 4.5 detailed population, satisfaction and resident migration system applied")
