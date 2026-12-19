from pathlib import Path
import re

p=Path("urban_tycoon_android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

panel=r"""
<style>
.net-panel{margin:14px 0;padding:14px;border:1px solid #68418b;border-radius:16px;background:linear-gradient(145deg,#21142f,#100b19);color:#eee}
.net-panel h2{font-size:14px;margin:0 0 8px;color:#ead4ff}
.net-sub{font-size:10px;color:#bba8d1;line-height:1.5;margin:5px 0 12px}
.net-toggle{width:100%;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px;border:1px solid #7952a0;border-radius:12px;background:#1a1025;color:#fff;font-weight:800}
.net-switch{width:43px;height:24px;border-radius:20px;background:#4b3b58;position:relative;flex:none}
.net-switch:after{content:'';position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#ddd;transition:.2s}
.net-toggle.on .net-switch{background:#9333ea}.net-toggle.on .net-switch:after{left:22px;background:#fff}
.net-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:10px 0}
.net-stat{padding:9px;border-radius:10px;background:#160e20;border:1px solid #38244b}
.net-stat span{display:block;color:#a994bd;font-size:9px}.net-stat b{display:block;color:#f0d8ff;font-size:15px;margin-top:4px}
.net-actions{display:flex;flex-wrap:wrap;gap:7px;margin:9px 0}
.net-actions button{border:1px solid #765098;background:#39204e;color:#f6eaff;border-radius:9px;padding:9px 11px;font-size:10px}
.net-feed{max-height:150px;overflow:auto;padding:8px;background:#0d0913;border-radius:9px;font-size:10px;color:#d4c2e5;line-height:1.5}
.net-feed div{padding:4px 0;border-bottom:1px solid #ffffff0d}
</style>
<section class="net-panel" id="netCityPanel">
 <h2>ГОРОДСКАЯ СЕТЬ И ОБЩЕСТВЕННОЕ МНЕНИЕ</h2>
 <div class="net-sub">Управляй доступом к городской сети, развивай цифровые услуги и следи за реакцией жителей.</div>
 <button class="net-toggle" id="netToggle" type="button"><span id="netToggleLabel">Городской интернет включён</span><i class="net-switch"></i></button>
 <div class="net-grid">
  <div class="net-stat"><span>VPN-ПОДПИСКИ</span><b id="netSubs">0</b></div>
  <div class="net-stat"><span>ДОХОД ОТ VPN</span><b id="netRevenue">$0</b></div>
  <div class="net-stat"><span>ОТЗЫВЫ</span><b id="netReviews">0</b></div>
  <div class="net-stat"><span>НЕДОВОЛЬСТВО</span><b id="netDissatisfaction">0%</b></div>
 </div>
 <div class="net-sub" id="netStatus">Городская сеть работает. Жители пользуются обычным интернетом.</div>
 <div class="net-actions">
  <button type="button" id="netNegotiations">Провести переговоры</button>
  <button type="button" id="netCompensation">Компенсация жителям ($300)</button>
  <button type="button" id="netUpgrade">Улучшить сеть ($500)</button>
 </div>
 <div class="net-sub"><b>Последние события</b></div>
 <div class="net-feed" id="netFeed">Событий пока нет.</div>
</section>
"""

if 'id="netCityPanel"' not in s:
    if "</body>" not in s: raise RuntimeError("HTML body closing tag not found")
    s=s.replace("</body>",panel+"\n</body>",1)

js=r"""
// City network simulation: fictional in-game economy, not device connectivity.
if(!s.cityNetwork){
 s.cityNetwork={enabled:true,subs:0,vpnRevenue:0,reviews:0,positive:0,negative:0,dissatisfaction:12,protest:false,lastTick:Date.now(),feed:[]};
}
const net=s.cityNetwork;
function netLog(message){
 net.feed.unshift({time:Date.now(),message});
 if(net.feed.length>12)net.feed.length=12;
}
function netMoney(amount){
 s.cash=Math.max(0,(s.cash||0)+amount);
 if(typeof save==='function')save();
 if(typeof renderStats==='function')renderStats();
 if(typeof renderCommand==='function')renderCommand();
}
function netRender(){
 const put=(id,value)=>{const el=document.getElementById(id);if(el)el.textContent=value};
 put('netSubs',fmt(net.subs));
 put('netRevenue','$'+fmt(net.vpnRevenue));
 put('netReviews',fmt(net.reviews)+' (+'+net.positive+' / -'+net.negative+')');
 put('netDissatisfaction',Math.round(net.dissatisfaction)+'%');
 put('netToggleLabel',net.enabled?'Городской интернет включён':'Городской интернет отключён');
 const toggle=document.getElementById('netToggle');if(toggle)toggle.classList.toggle('on',!net.enabled);
 put('netStatus',net.enabled
  ? 'Городская сеть работает. Жители могут пользоваться обычным интернетом.'
  : 'Сеть отключена. Часть жителей оформляет виртуальные VPN-подписки, остальные отказываются или выражают недовольство.');
 const feed=document.getElementById('netFeed');
 if(feed)feed.innerHTML=net.feed.length?net.feed.map(x=>'<div>'+x.message+'</div>').join(''):'Событий пока нет.';
 const protest=document.getElementById('netNegotiations');
 if(protest)protest.textContent=net.protest?'Переговоры с протестующими':'Провести переговоры';
}
function netReview(positive,message){
 net.reviews++;
 if(positive){net.positive++;net.dissatisfaction=Math.max(0,net.dissatisfaction-2);s.rating=Math.min(100,(s.rating||70)+1);}
 else{net.negative++;net.dissatisfaction=Math.min(100,net.dissatisfaction+5);s.rating=Math.max(0,(s.rating||70)-2);}
 netLog(message);
}
function netTick(){
 const now=Date.now();
 if(now-net.lastTick<15000)return;
 net.lastTick=now;
 if(!net.enabled){
  const population=Math.max(80,typeof cityPopulation==='function'?cityPopulation():300);
  const chance=Math.random();
  if(chance<.58){
   const buyers=Math.max(1,Math.round(population*(.004+Math.random()*.009)));
   net.subs+=buyers;
   const earned=buyers*3;
   net.vpnRevenue+=earned;netMoney(earned);
   netLog('Жители оформили '+buyers+' VPN-подписок. Доход города: +$'+fmt(earned)+'.');
   if(Math.random()<.30)netReview(true,'Отзыв: «VPN выручает, когда городская сеть недоступна».');
  }else if(chance<.82){
   netReview(false,'Отзыв: «Верните обычный интернет, не хочу покупать подписку».');
  }else{
   netReview(true,'Отзыв: «Цифровые услуги города стали удобнее».');
  }
  net.dissatisfaction=Math.min(100,net.dissatisfaction+(Math.random()*2.2));
  if(net.dissatisfaction>=65&&!net.protest){
   net.protest=true;
   netLog('Начался мирный протест жителей из-за ограничений интернета. Можно начать переговоры или выплатить компенсацию.');
   if(typeof toast==='function')toast('В городе начался протест жителей');
  }
 }else{
  net.dissatisfaction=Math.max(5,net.dissatisfaction-.8);
  if(Math.random()<.25)netReview(true,'Отзыв: «Интернет снова работает, спасибо!»');
  if(net.protest&&net.dissatisfaction<35){
   net.protest=false;netLog('Протест завершился: жители заметили улучшения.');
  }
 }
 netRender();
 if(typeof save==='function')save();
}
document.getElementById('netToggle')?.addEventListener('click',()=>{
 net.enabled=!net.enabled;
 netLog(net.enabled?'Городской интернет снова включён.':'Мэр отключил городской интернет. Начались реакции жителей.');
 netRender();if(typeof save==='function')save();
});
document.getElementById('netNegotiations')?.addEventListener('click',()=>{
 if(!net.protest){netLog('Сейчас активного протеста нет.');netRender();return;}
 net.protest=false;net.dissatisfaction=Math.max(8,net.dissatisfaction-24);
 netReview(true,'Переговоры завершились соглашением. Часть жителей оставила положительные отзывы.');
 netLog('Мирное соглашение достигнуто: город пообещал улучшить связь и поддержку жителей.');
 netRender();if(typeof save==='function')save();
});
document.getElementById('netCompensation')?.addEventListener('click',()=>{
 if((s.cash||0)<300){if(typeof toast==='function')toast('Недостаточно денег: нужно $300');return;}
 netMoney(-300);net.protest=false;net.dissatisfaction=Math.max(5,net.dissatisfaction-35);
 netReview(true,'Город выплатил компенсацию. Жители оценили решение положительно.');
 netLog('Компенсации выплачены: -$300. Протест завершён.');
 netRender();if(typeof save==='function')save();
});
document.getElementById('netUpgrade')?.addEventListener('click',()=>{
 if((s.cash||0)<500){if(typeof toast==='function')toast('Недостаточно денег: нужно $500');return;}
 netMoney(-500);net.dissatisfaction=Math.max(0,net.dissatisfaction-18);
 netReview(true,'После улучшения сети жители оставили положительные отзывы.');
 netLog('Городская сеть улучшена. Недовольство снизилось.');
 netRender();if(typeof save==='function')save();
});
netRender();
setInterval(netTick,5000);
"""
# Add the feature code inside the main game script so it can access the save/economy state.
pos=s.rfind("</script>")
if pos<0: raise RuntimeError("Main game script closing tag not found")
if "City network simulation: fictional in-game economy" not in s:
    s=s[:pos]+js+"\n"+s[pos:]
p.write_text(s,encoding="utf-8")
print("URBAN TYCOON 4.7 city internet, VPN subscriptions, reviews and peaceful protests applied")
