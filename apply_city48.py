from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

panel=r"""
<style>
.police-panel{margin:14px 0;padding:14px;border:1px solid #68418b;border-radius:16px;background:linear-gradient(145deg,#21142f,#100b19);color:#eee}
.police-panel h2{font-size:14px;margin:0 0 7px;color:#ead4ff}
.police-muted{font-size:10px;color:#bba8d1;line-height:1.5;margin:6px 0 10px}
.police-toggle{width:100%;display:flex;align-items:center;justify-content:space-between;padding:12px;border:1px solid #7952a0;border-radius:12px;background:#1a1025;color:#fff;font-weight:800}
.police-switch{width:43px;height:24px;border-radius:20px;background:#4b3b58;position:relative;flex:none}
.police-switch:after{content:'';position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#ddd;transition:.2s}
.police-toggle.on .police-switch{background:#9333ea}.police-toggle.on .police-switch:after{left:22px;background:#fff}
.police-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:10px 0}
.police-stat{padding:9px;border-radius:10px;background:#160e20;border:1px solid #38244b}
.police-stat span{display:block;color:#a994bd;font-size:9px}.police-stat b{display:block;color:#f0d8ff;font-size:15px;margin-top:4px}
.police-case{padding:10px;margin:8px 0;border:1px solid #4b365e;border-radius:10px;background:#160e20;font-size:10px;line-height:1.5}
.police-case button{margin-top:7px;border:1px solid #9b70c1;background:#43265d;color:#fff;border-radius:8px;padding:8px 10px;font-size:10px}
.police-case.selected{border-color:#d8b4fe;box-shadow:0 0 12px #a855f744}
.police-map-layer{position:absolute;inset:0;z-index:5;pointer-events:none;overflow:hidden}
.police-map-marker{position:absolute;pointer-events:auto;transform:translate(-50%,-50%);border:1px solid #ff6b79;background:#15131a;color:#fff;border-radius:9px;padding:4px 7px;font-size:15px;box-shadow:0 2px 12px #000b;min-width:40px}
.police-map-marker b{display:block;font-size:9px;color:#ff9ba5}
.police-map-marker:active{transform:translate(-50%,-50%) scale(1.12)}
.police-map-marker.police-arrived{border-color:#67e8f9;box-shadow:0 0 14px #22d3ee99}
</style>
<section class="police-panel" id="policePanel">
 <h2>ПОЛИЦИЯ И ПРЕСТУПНОСТЬ</h2>
 <div class="police-muted">Следи за происшествиями на карте. Нажми на чёрную машину, чтобы выбрать преступника и отправить патруль.</div>
 <button class="police-toggle on" id="policeToggle" type="button"><span id="policeToggleLabel">Полицейское патрулирование включено</span><i class="police-switch"></i></button>
 <div class="police-grid">
  <div class="police-stat"><span>ЗАДЕРЖАНО</span><b id="policeArrests">0</b></div>
  <div class="police-stat"><span>АКТИВНЫЕ ДЕЛА</span><b id="policeActive">0</b></div>
  <div class="police-stat"><span>УЩЕРБ ГОРОДУ</span><b id="policeDamage">$0</b></div>
  <div class="police-stat"><span>РЕПУТАЦИЯ</span><b id="policeRep">72/100</b></div>
 </div>
 <div class="police-muted" id="policeSelected">Нажми на значок преступника на карте или выбери происшествие ниже.</div>
 <div id="policeCases"></div>
 <div class="police-muted" id="policeNews">Патрули следят за порядком.</div>
</section>
"""
if 'id="policePanel"' not in s:
    if "</body>" not in s: raise RuntimeError("HTML body closing tag not found")
    s=s.replace("</body>",panel+"\n</body>",1)

js=r"""
// Fictional city crime-management simulation.
if(!s.cityPolice){
 s.cityPolice={enabled:true,arrests:0,damage:0,nextAt:Date.now()+18000,selected:null,incidents:[],lastId:0,news:'Патрули следят за порядком.'};
}
const police=s.cityPolice;
function policeLog(message){
 police.news=message;
 if(typeof note==='function')note(message);
}
function policeHasBusiness(){
 const ids=Object.values(s.plots||{});
 return ids.some(id=>['shop','cafe','restaurant','carwash','hotel'].includes(id));
}
function policeCreateIncident(){
 if(!police.enabled||police.incidents.length>=4||!policeHasBusiness())return;
 const types=[
  {name:'Попытка ограбления магазина',target:'магазине',damage:240,icon:'⚠'},
  {name:'Повреждение городской дороги',target:'дороге',damage:180,icon:'❗'},
  {name:'Порча городского парка',target:'парке',damage:140,icon:'⚠'},
  {name:'Кража из кафе',target:'кафе',damage:210,icon:'❗'}
 ];
 const t=types[Math.floor(Math.random()*types.length)];
 const id=++police.lastId;
 const incident={id,name:t.name,target:t.target,damage:t.damage,icon:t.icon,x:18+Math.random()*64,y:20+Math.random()*58,created:Date.now(),status:'active',dispatchAt:0};
 police.incidents.push(incident);
 police.selected=id;
 policeLog('Новое происшествие: '+t.name+'. Нажми на чёрную машину на карте и вызови полицию.');
}
function policeRender(){
 const put=(id,v)=>{const e=document.getElementById(id);if(e)e.textContent=v};
 put('policeToggleLabel',police.enabled?'Полицейское патрулирование включено':'Полицейское патрулирование выключено');
 const toggle=document.getElementById('policeToggle');if(toggle)toggle.classList.toggle('on',police.enabled);
 put('policeArrests',fmt(police.arrests));
 put('policeActive',fmt(police.incidents.filter(x=>x.status==='active'||x.status==='dispatched').length));
 put('policeDamage','$'+fmt(police.damage));
 put('policeRep',Math.round(s.rating||72)+'/100');
 put('policeNews',police.news);
 const chosen=police.incidents.find(x=>x.id===police.selected);
 put('policeSelected',chosen?chosen.name+' · объект: '+chosen.target+'. '+(chosen.status==='dispatched'?'Патруль уже выехал.':'Выбери действие ниже.'):'Нажми на значок преступника на карте или выбери происшествие ниже.');
 const cases=document.getElementById('policeCases');
 if(cases)cases.innerHTML=police.incidents.filter(x=>x.status==='active'||x.status==='dispatched').map(x=>
  '<div class="police-case '+(x.id===police.selected?'selected':'')+'"><b>🚘 '+x.name+'</b><br>Место: '+x.target+' · возможный ущерб $'+fmt(x.damage)+'<br>'+
  (x.status==='dispatched'?'🚔 Патруль направлен на место.':'<button type="button" data-police-select="'+x.id+'">Выбрать преступника</button> <button type="button" data-police-dispatch="'+x.id+'">Вызвать полицию</button>')+'</div>'
 ).join('')||'<div class="police-case">Сейчас происшествий нет. Патрули наблюдают за городом.</div>';
 policeRenderMarkers();
}
function policeRenderMarkers(){
 const map=document.querySelector('.mapwrap');
 if(!map)return;
 let layer=map.querySelector('.police-map-layer');
 if(!layer){layer=document.createElement('div');layer.className='police-map-layer';map.appendChild(layer);}
 layer.innerHTML=police.incidents.filter(x=>x.status==='active'||x.status==='dispatched').map(x=>
  '<button type="button" class="police-map-marker '+(x.status==='dispatched'?'police-arrived':'')+'" data-police-select="'+x.id+'" style="left:'+x.x+'%;top:'+x.y+'%" aria-label="Выбрать происшествие">'+
  (x.status==='dispatched'?'🚔':'🚘')+'<b>'+(x.status==='dispatched'?'ПАТРУЛЬ':'!')+'</b></button>'
 ).join('');
}
function policeSelect(id){
 const x=police.incidents.find(q=>q.id===Number(id));
 if(!x)return;
 police.selected=x.id;policeRender();
 const panel=document.getElementById('policePanel');
 if(panel)panel.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function policeDispatch(id){
 const x=police.incidents.find(q=>q.id===Number(id));
 if(!x||x.status!=='active')return;
 if(!police.enabled){if(typeof toast==='function')toast('Сначала включи полицейское патрулирование');return;}
 x.status='dispatched';x.dispatchAt=Date.now();
 policeLog('Полиция выехала на вызов: '+x.name+'.');
 policeRender();
 setTimeout(()=>{
  const live=police.incidents.find(q=>q.id===x.id);
  if(!live||live.status!=='dispatched')return;
  live.status='arrested';police.arrests++;
  s.rating=Math.min(100,(s.rating||72)+2);
  if(typeof save==='function')save();
  policeLog('Преступник задержан и отправлен в городскую тюрьму. Репутация города повысилась.');
  policeRender();
 },4200);
}
document.getElementById('policeToggle')?.addEventListener('click',()=>{
 police.enabled=!police.enabled;
 policeLog(police.enabled?'Полицейское патрулирование включено.':'Патрулирование приостановлено: новые вызовы не принимаются.');
 policeRender();if(typeof save==='function')save();
});
document.getElementById('policeCases')?.addEventListener('click',e=>{
 const select=e.target.closest('[data-police-select]'),dispatch=e.target.closest('[data-police-dispatch]');
 if(select)policeSelect(select.dataset.policeSelect);
 if(dispatch)policeDispatch(dispatch.dataset.policeDispatch);
});
document.querySelector('.mapwrap')?.addEventListener('click',e=>{
 const marker=e.target.closest('[data-police-select]');
 if(marker)policeSelect(marker.dataset.policeSelect);
});
function policeTick(){
 const now=Date.now();
 police.incidents=police.incidents.filter(x=>x.status!=='arrested'||now-x.dispatchAt<30000);
 if(police.enabled&&now>=police.nextAt){
  policeCreateIncident();
  police.nextAt=now+22000+Math.random()*18000;
 }
 for(const x of police.incidents){
  if(x.status==='active'&&now-x.created>35000){
   x.status='escaped';police.damage+=x.damage;
   s.cash=Math.max(0,(s.cash||0)-x.damage);
   s.rating=Math.max(0,(s.rating||72)-3);
   policeLog('Преступник скрылся. Город понёс ущерб $'+fmt(x.damage)+'.');
   if(typeof save==='function')save();
  }
 }
 police.incidents=police.incidents.filter(x=>x.status!=='escaped');
 policeRender();
}
policeRender();
setInterval(policeTick,4000);
"""
pos=s.rfind("</script>")
if pos<0: raise RuntimeError("Main game script closing tag not found")
if "Fictional city crime-management simulation." not in s:
    s=s[:pos]+js+"\n"+s[pos:]
p.write_text(s,encoding="utf-8")
print("URBAN TYCOON 4.8 police patrol, map incidents, dispatch and arrests applied")
