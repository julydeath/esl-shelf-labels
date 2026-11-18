// The phone web page (kept in its own file so the Arduino tools leave it alone).
#pragma once
#include <Arduino.h>

const char PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shelf labels</title>
<style>
:root{--bg:#f5f5f3;--card:#fff;--fg:#1d1d1b;--mut:#6b6b66;--line:#ddd;--acc:#1f6feb;--lcd:#c9d6b8;--seg:#1c2414;--sale:#c2410c;--paper:#ecebe4;--ink:#111}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--card:#1f1f1d;--fg:#ecebe6;--mut:#9c9a92;--line:#33332f;--acc:#58a6ff;--lcd:#2b3524;--seg:#d6f0b0;--sale:#fb923c;--paper:#d9d8d0;--ink:#111}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.4 -apple-system,system-ui,sans-serif}
main{max-width:560px;margin:0 auto;padding:16px}
h1{font-size:20px;font-weight:600;margin:4px 0 2px}.sub{color:var(--mut);font-size:14px;margin-bottom:12px}
.tabs{display:flex;gap:6px;margin-bottom:14px}.tabs button{flex:1}.tabs button.on{background:var(--fg);color:var(--bg);border-color:var(--fg)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:14px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px}
.top b{font-size:17px}.kind{font-size:12px;color:var(--mut);border:1px solid var(--line);border-radius:20px;padding:2px 8px;margin-left:6px;font-weight:400}
.lcd{background:var(--lcd);color:var(--seg);font:600 30px/1 ui-monospace,Menlo,monospace;letter-spacing:4px;text-align:right;padding:12px 14px;border-radius:8px;margin-bottom:12px;min-height:56px}
.epd{background:var(--paper);color:var(--ink);border-radius:6px;margin-bottom:12px;aspect-ratio:296/128;position:relative;overflow:hidden;border:6px solid #2a2a28}
.epd .banner{background:var(--ink);color:var(--paper);font-weight:800;text-align:center;font-size:clamp(16px,5vw,24px);padding:2px 0}
.epd .nm{font-size:clamp(13px,4vw,18px);padding:4px 8px 2px;border-bottom:1px solid var(--ink);margin:0 6px;white-space:nowrap;overflow:hidden}
.epd .pr{font-weight:800;text-align:center;font-size:clamp(28px,10vw,46px);line-height:1.15}
.epd .msg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:clamp(20px,7vw,32px)}
.epd .num{position:absolute;right:6px;bottom:2px;font-size:11px}
.row{display:flex;gap:8px;margin-bottom:8px}
input{flex:1;min-width:0;font-size:17px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--fg)}
button{font-size:15px;padding:10px 12px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--fg);white-space:nowrap}
button.pri{background:var(--acc);border-color:var(--acc);color:#fff}button.sale{color:var(--sale);border-color:var(--sale)}
.small{font-size:13px;padding:6px 10px}.note{font-size:12px;color:var(--mut);margin-top:-2px}
#toast{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:var(--fg);color:var(--bg);padding:8px 14px;border-radius:20px;font-size:14px;opacity:0;transition:opacity .2s}
</style></head><body><main>
<h1>Shelf labels</h1><div class="sub">2 segment LCDs and 2 e-paper labels on one ESP32.</div>
<div class="tabs"><button class="on" data-f="all">All</button><button data-f="lcd">7-segment LCD</button><button data-f="epd">E-paper</button></div>
<div id="cards"></div></main><div id="toast"></div>
<script>
const KIND=['lcd','lcd','epd','epd'];let S=null;
const $=id=>document.getElementById(id);
function lcdCard(i){return `<div class="card" data-k="lcd"><div class="top"><b>Label ${i+1}<span class="kind">7-segment LCD</span></b><button class="small" onclick="act(${i},'identify')">Identify</button></div>
<div class="lcd" id="v${i}">&nbsp;</div>
<div class="row"><input id="p${i}" inputmode="decimal" placeholder="Price e.g. 12.49"><button class="pri" onclick="act(${i},'price')">Set price</button></div>
<div class="row"><button class="sale" style="flex:1" onclick="act(${i},'sale')">SALE + price</button><button style="flex:1" onclick="act(${i},'clear')">Clear</button></div>
<div class="row"><input id="t${i}" maxlength="6" placeholder="Text, max 6 e.g. OFFER"><button onclick="act(${i},'text')">Show text</button></div></div>`}
function epdCard(i){return `<div class="card" data-k="epd"><div class="top"><b>Label ${i+1}<span class="kind">E-paper 2.9"</span></b><button class="small" onclick="act(${i},'identify')">Identify</button></div>
<div class="epd" id="v${i}"></div>
<div class="row"><input id="n${i}" maxlength="20" placeholder="Product name"><button onclick="act(${i},'name')">Set name</button></div>
<div class="row"><input id="p${i}" inputmode="decimal" placeholder="Price e.g. 12.49"><button class="pri" onclick="act(${i},'price')">Set price</button></div>
<div class="row"><button class="sale" style="flex:1" onclick="act(${i},'sale')">SALE + price</button><button style="flex:1" onclick="act(${i},'clear')">Clear</button></div>
<div class="row"><input id="t${i}" maxlength="12" placeholder="Message, max 12"><button onclick="act(${i},'text')">Show text</button></div>
<div class="note">E-paper takes about 1 second to change. That's normal.</div></div>`}
$('cards').innerHTML=KIND.map((k,i)=>k=='lcd'?lcdCard(i):epdCard(i)).join('');
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x==b));
const f=b.dataset.f;document.querySelectorAll('.card').forEach(c=>c.style.display=(f=='all'||c.dataset.k==f)?'':'none')});
function toast(m){const t=$('toast');t.textContent=m;t.style.opacity=1;clearTimeout(t._h);t._h=setTimeout(()=>t.style.opacity=0,1800)}
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function show(s){S=s;s.labels.forEach((L,i)=>{const el=$('v'+i),pr=(+L.price).toFixed(2);
if(KIND[i]=='lcd'){let v='';if(L.mode==1)v=pr;else if(L.mode==2)v=L.text;else if(L.mode==3)v='SALE '+pr;el.textContent=v||' ';}
else{let h='';if(L.mode==2)h=`<div class="msg">${esc(L.text)}</div>`;else if(L.mode==1||L.mode==3)h=(L.mode==3?'<div class="banner">SALE</div>':'')+(L.name?`<div class="nm">${esc(L.name)}</div>`:'')+`<div class="pr">${pr}</div>`;
el.innerHTML=h+(L.mode?`<div class="num">${i+1}</div>`:'');}
const p=$('p'+i);if(document.activeElement!==p&&!p.value)p.placeholder='Price e.g. '+L.price;
const n=$('n'+i);if(n&&document.activeElement!==n&&!n.value)n.placeholder=L.name||'Product name';})}
async function act(i,m){const q=new URLSearchParams({s:i+1,m});
if(m=='price'||m=='sale'){const v=$('p'+i).value.trim();if(v)q.set('v',v);else if(m=='price'){toast('Enter a price first');return}}
if(m=='text'){const v=$('t'+i).value.trim();if(!v){toast('Enter some text first');return}q.set('v',v)}
if(m=='name'){q.set('v',$('n'+i).value.trim())}
try{const r=await fetch('/api/set?'+q);const j=await r.json();if(!r.ok){toast(j.error||'Error');return}show(j);toast('Label '+(i+1)+' updated');
if(m=='price'||m=='name')$((m=='price'?'p':'n')+i).value='';}catch(e){toast('Label not reachable')}}
async function poll(){try{const r=await fetch('/api/state');show(await r.json())}catch(e){}}
poll();setInterval(poll,3000);
</script></body></html>)HTML";
