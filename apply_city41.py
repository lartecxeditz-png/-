from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

events = r"""
const civicEvents=[
 {id:'shop',title:'Жителям нужен мини-маркет',building:'shop',cost:220,prerequisite:null,reward:250,why:'Открой небольшой магазин рядом с первыми улицами.'},
 {id:'house',title:'Нужен первый жилой дом',building:'house',cost:350,prerequisite:'shop',reward:350,why:'Построй жильё для первых жителей города.'},
 {id:'apartments',title:'Пора строить апартаменты',building:'apartments',cost:2200,prerequisite:'house',reward:550,why:'Город растёт — пора добавить современное жильё.'},
 {id:'carwash',title:'Жителям нужна автомойка',building:'carwash',cost:650,prerequisite:'apartments',reward:450,why:'Добавь полезный сервис для автомобилистов.'},
 {id:'restaurant',title:'Откройте ресторан',building:'restaurant',cost:1800,prerequisite:'carwash',reward:500,why:'Жители хотят больше мест для отдыха и встреч.'},
 {id:'park',title:'Горожане просят парк',building:'park',cost:4200,prerequisite:'restaurant',reward:700,why:'Добавь зелёную зону для прогулок.'},
 {id:'hotel',title:'Городу нужен отель',building:'hotel',cost:7800,prerequisite:'park',reward:1000,why:'Принимай гостей и развивай туризм.'},
 {id:'school',title:'Жителям нужна школа',building:'school',cost:9500,prerequisite:'hotel',reward:1200,why:'Обеспечь образование для новых семей.'},
 {id:'library',title:'Откройте библиотеку',building:'library',cost:12500,prerequisite:'school',reward:1500,why:'Развивай культуру и образование.'},
 {id:'firestation',title:'Требуется пожарная часть',building:'firestation',cost:14500,prerequisite:'library',reward:1800,why:'Усиль безопасность растущего города.'},
 {id:'museum',title:'Городу нужен музей',building:'museum',cost:18000,prerequisite:'firestation',reward:2200,why:'Добавь культурную достопримечательность.'},
 {id:'office',title:'Пора открыть бизнес-центр',building:'office',cost:25000,prerequisite:'museum',reward:3000,why:'Привлеки крупные компании и новые рабочие места.'},
 {id:'hospital',title:'Нужна новая больница',building:'hospital',cost:42000,prerequisite:'office',reward:4500,why:'Обеспечь жителей медицинской помощью.'},
 {id:'factory',title:'Время открыть фабрику',building:'factory',cost:68000,prerequisite:'hospital',reward:6500,why:'Развивай производство и рабочие места.'},
 {id:'tower',title:'Постройте городскую башню',building:'tower',cost:120000,prerequisite:'factory',reward:10000,why:'Создай новую достопримечательность.'},
 {id:'stadium',title:'Жители хотят стадион',building:'stadium',cost:550000,prerequisite:'tower',reward:25000,why:'Проводите большие городские события.'},
 {id:'airport',title:'Городу нужен аэропорт',building:'airport',cost:850000,prerequisite:'stadium',reward:40000,why:'Открой воздушные ворота мегаполиса.'}
];
function hasCivicBuilding(id){return Object.values(s.plots).includes(id)}
function nextCivicEvent(){
 for(const e of civicEvents){
  if(hasCivicBuilding(e.building))continue;
  if(e.prerequisite&&!hasCivicBuilding(e.prerequisite))return null;
  return e;
 }
 return null;
}
function startCivicEvent(){
 const e=nextCivicEvent();
 if(!e){s.cityEvent=null;renderCivicEvent();return}
 if(s.cash<e.cost){s.cityEvent=null;renderCivicEvent();return}
 s.cityEvent={...e,deadline:0,done:false};
 note('Новый запрос жителей: '+e.title);
 renderCivicEvent();
}
function renderCivicEvent(){
 const el=$('cityEvent');if(!el)return;
 const e=s.cityEvent;
 if(!e){
  const next=nextCivicEvent();
  if(!next){el.innerHTML='<b>Город развивается отлично!</b><br>Все текущие запросы выполнены. Новые появятся по мере развития.';$('eventTimer').textContent='ВСЁ В ПОРЯДКЕ';return}
  const missing=Math.max(0,next.cost-s.cash);
  el.innerHTML='<b>Следующая цель: '+next.title+'</b><br>'+next.why+'<br><span class="eventreward">Стоимость: $'+fmt(next.cost)+'</span><br><small>'+(missing>0?'Нужно накопить ещё $'+fmt(missing):'Можно начинать строительство')+'. Штрафа за ожидание нет.</small>';
  $('eventTimer').textContent=missing>0?'КОПИМ':'ГОТОВО К СТАРТУ';return;
 }
 if(e.done){
  el.innerHTML='<b>Запрос выполнен!</b><br>Жители благодарят мэра. Награда: $'+fmt(e.reward)+' и +6 к рейтингу.';
  $('eventTimer').textContent='ВЫПОЛНЕНО';return;
 }
 const b=buildings.find(x=>x.id===e.building);
 el.innerHTML='<b>'+e.title+'</b><br>'+e.why+'<br><span class="eventreward">Награда: $'+fmt(e.reward)+' · +6 рейтинга</span><br><small>Постройка: '+(b?.name||e.building)+' · стоимость $'+fmt(e.cost)+'</small><br><small>Без таймера и без штрафа за ожидание.</small>';
 $('eventTimer').textContent='ТВОЯ ЦЕЛЬ';
}
function tickCivicEvent(now){
 if(!s.cityEvent){
  if(!s.nextEventAt)s.nextEventAt=now+18000;
  if(now>=s.nextEventAt){
   const next=nextCivicEvent();
   if(next&&s.cash>=next.cost){startCivicEvent();s.nextEventAt=now+45000}
   else s.nextEventAt=now+5000;
  }
  renderCivicEvent();return;
 }
 const e=s.cityEvent;
 if(e.done){
  if(now>=(s.nextEventAt||0)){s.cityEvent=null;s.nextEventAt=now+12000}
  renderCivicEvent();return;
 }
 if(hasCivicBuilding(e.building)){
  e.done=true;s.cash+=e.reward;s.rating=Math.min(100,(s.rating||72)+6);
  note('Запрос жителей выполнен: '+e.title+' · награда $'+fmt(e.reward));
  toast('Жители довольны! +6 к рейтингу');
  beep(980,.18);s.nextEventAt=now+35000;save();
 }
 renderCivicEvent();
}
"""
s,n=re.subn(r"const civicEvents=\[.*?\nfunction drawDistricts\(\)",lambda m:events+"\nfunction drawDistricts()",s,count=1,flags=re.S)
if n!=1: raise RuntimeError("Could not replace civic event system")

# Discard legacy impossible random tasks from older saves.
s=s.replace("let tab='all',ac=null,toastTimer=null;", "if(s.cityEvent&&s.cityEvent.cost===undefined){s.cityEvent=null;s.nextEventAt=Date.now()+12000;}\nlet tab='all',ac=null,toastTimer=null;")

# Tablet graphics tuning: lower pixel fill-rate and avoid rebuilding the full scene at 60 FPS.
s=s.replace("const r=canvas.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2.5);","const r=canvas.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,1.5);")
s=s.replace("if(now-lastFrame<16){requestAnimationFrame(frame);return}lastFrame=now;","if(now-lastFrame<24){requestAnimationFrame(frame);return}lastFrame=now;")

p.write_text(s,encoding="utf-8")
print("URBAN TYCOON 4.1 progression and performance patch applied")
