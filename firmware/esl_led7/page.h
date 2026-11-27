// The phone web page (own file so the Arduino tools leave it alone).
#pragma once
#include <Arduino.h>

const char PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shelf labels</title>
<style>
:root{--bg:#f5f5f3;--card:#fff;--fg:#1d1d1b;--mut:#6b6b66;--line:#ddd;--acc:#1f6feb;--sale:#c2410c;--ok:#2f7d32}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--card:#1f1f1d;--fg:#ecebe6;--mut:#9c9a92;--line:#33332f;--acc:#58a6ff;--sale:#fb923c;--ok:#6cc070}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.4 -apple-system,system-ui,sans-serif}
main{max-width:560px;margin:0 auto;padding:16px}
h1{font-size:20px;font-weight:600;margin:4px 0 2px}.sub{color:var(--mut);font-size:14px;margin-bottom:12px}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--ok);margin-right:6px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:14px}
.card.new{animation:n 1.5s}@keyframes n{0%{box-shadow:0 0 0 4px var(--acc)}100%{box-shadow:none}}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px}.top b{font-size:17px}
.kind{font-size:12px;color:var(--mut);border:1px solid var(--line);border-radius:20px;padding:2px 8px;margin-left:6px;font-weight:400}
.leds{background:#0d0d0d;border-radius:8px;padding:10px 8px;display:flex;gap:6px;justify-content:center;margin-bottom:12px}
.leds svg{width:17%;max-width:72px}.leds .off{fill:#262626}
.row{display:flex;gap:8px;margin-bottom:8px;align-items:center}
input,select{flex:1;min-width:0;font-size:16px;padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--fg)}
input[type=checkbox]{flex:0;width:20px;height:20px}input[type=range]{padding:0}
button{font-size:15px;padding:9px 12px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--fg);white-space:nowrap}
button.pri{background:var(--acc);border-color:var(--acc);color:#fff}button.sale{color:var(--sale);border-color:var(--sale)}
button:active{transform:scale(.96)}button:disabled{opacity:.5}.small{font-size:13px;padding:6px 10px}
details{border-top:1px solid var(--line);padding:8px 0 0;margin-top:8px}summary{cursor:pointer;font-weight:600;font-size:15px;margin-bottom:8px}
.hint{font-size:12px;color:var(--mut);margin:-2px 0 8px}.empty{text-align:center;color:var(--mut);padding:30px 10px}
.warn{background:#fff4e5;color:#7a4100;border-radius:10px;padding:8px 10px;font-size:13px;margin-bottom:12px}
#toast{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:var(--fg);color:var(--bg);padding:8px 14px;border-radius:20px;font-size:14px;opacity:0;transition:opacity .2s;max-width:90%}
</style></head><body><main>
<h1>Shelf labels</h1><div class="sub" id="st"><span class="dot"></span>Connecting…</div>
<div class="warn" id="nw" style="display:none">No return wire found, so the board can't count the digits by itself. Connect the last chip's pin 9 to RX (10k/20k divider), or set the number of digits here:
<div class="row" style="margin:6px 0 0"><input id="mc" inputmode="numeric" placeholder="Digits, e.g. 5"><button onclick="manual()">Save</button></div></div>
<div class="card"><div class="row" style="margin:0"><span style="font-size:14px;white-space:nowrap">Brightness</span><input type="range" id="br" min="10" max="255" onchange="bright(this.value)"></div></div>
<div id="cards"></div></main><div id="toast"></div>
<script>
const $=id=>document.getElementById(id);let S=null,shown='';
// same font as the board: bit0=a .. bit6=g, bit7=DP
const G={'0':0x3F,'1':0x06,'2':0x5B,'3':0x4F,'4':0x66,'5':0x6D,'6':0x7D,'7':0x07,'8':0x7F,'9':0x6F,A:0x77,B:0x7C,C:0x39,c:0x58,D:0x5E,E:0x79,F:0x71,G:0x3D,H:0x76,h:0x74,I:0x30,J:0x1E,L:0x38,N:0x54,M:0x54,O:0x3F,o:0x5C,P:0x73,Q:0x67,R:0x50,S:0x6D,T:0x78,U:0x3E,V:0x3E,W:0x3E,u:0x1C,Y:0x6E,K:0x76,X:0x76,Z:0x5B,'-':0x40,'_':0x08,' ':0};
const gl=c=>G[c]!==undefined?G[c]:(G[c.toUpperCase()]!==undefined?G[c.toUpperCase()]:0);
function pat(s,n,right){const t=[];for(const c of String(s)){if(c=='.'||c==','){if(!t.length)t.push(0);t[t.length-1]|=0x80}else t.push(gl(c))}
if(t.length>n)return Array(n).fill(0x40);const pad=right?n-t.length:Math.floor((n-t.length)/2);return Array.from({length:n},(_,i)=>i>=pad&&i-pad<t.length?t[i-pad]:0)}
function seg(v,col){const on=b=>v&(1<<b)?`fill="${col}"`:'class="off"';
return `<svg viewBox="0 0 60 100"><rect x="12" y="4" width="34" height="8" rx="3" ${on(0)}/><rect x="46" y="12" width="8" height="34" rx="3" ${on(1)}/><rect x="46" y="54" width="8" height="34" rx="3" ${on(2)}/>
<rect x="12" y="88" width="34" height="8" rx="3" ${on(3)}/><rect x="4" y="54" width="8" height="34" rx="3" ${on(4)}/><rect x="4" y="12" width="8" height="34" rx="3" ${on(5)}/>
<rect x="12" y="46" width="34" height="8" rx="3" ${on(6)}/><circle cx="56" cy="93" r="4" ${on(7)}/></svg>`}
const COL={red:'#ff3b2f',green:'#36e05a'};
const WORDS=['SALE','OFFEr','nEU','HOT','FrESH','2for1','dEAL','-50'];
function toast(m){const t=$('toast');t.textContent=m;t.style.opacity=1;clearTimeout(t._h);t._h=setTimeout(()=>t.style.opacity=0,2200)}
function card(L){const n=L.n;return `<div class="card" id="c${n}"><div class="top"><b>Label ${n}<span class="kind">${L.digits} LED digits</span></b><button class="small" onclick="act(${n},'identify')">Identify</button></div>
<div class="leds" id="v${n}"></div>
<div class="row"><input id="p${n}" inputmode="decimal" placeholder="Price e.g. 149.99"><button class="pri" onclick="act(${n},'price',$('p${n}').value)">Set price</button></div>
<div class="row"><select id="w${n}">${WORDS.map(w=>`<option>${w}</option>`).join('')}</select><button class="sale" onclick="act(${n},'alt',$('w${n}').value)">Show word + price</button></div>
<div class="row"><button style="flex:1" onclick="act(${n},'noalt')">Price only</button><button style="flex:1" onclick="act(${n},'clear')">Clear</button></div>
<div class="row"><label style="display:flex;gap:8px;align-items:center;flex:1"><input type="checkbox" id="b${n}" onchange="act(${n},'blink',this.checked?1:0)"> Blink (grab attention)</label></div>
<details><summary>Message and colour</summary>
<div class="row"><input id="t${n}" maxlength="10" placeholder="Up to ${L.digits} letters, e.g. CLOSE"><button onclick="act(${n},'text',$('t${n}').value)">Show</button></div>
<div class="hint">7-segment digits can't show every letter (no K, M, W, X); they're replaced with the closest shape.</div>
<div class="row"><span style="font-size:14px">LED colour</span><select id="co${n}" onchange="act(${n},'color',this.value)"><option value="red">Red</option><option value="green">Green</option></select></div>
</details></div>`}
let tick=0;
function view(L){const col=COL[L.color]||COL.red;let p;const ph=Math.floor(tick/3)%3;
if(L.mode==0)p=Array(L.digits).fill(0);else if(L.mode==2)p=pat(L.text,L.digits,false);else if(L.mode==3&&ph==0)p=pat(L.word,L.digits,false);else p=pat(L.price,L.digits,true);
if(L.blink&&tick%2)p=p.map(()=>0);$('v'+L.n).innerHTML=p.map(v=>seg(v,col)).join('')}
function show(s){S=s;const key=s.labels.map(L=>L.n+':'+L.digits).join(',');
$('st').innerHTML=`<span class="dot"></span>${s.labels.length} label${s.labels.length==1?'':'s'} · ${s.chips} digits found${s.returnWire?' (counted automatically)':''}`;
$('nw').style.display=s.returnWire?'none':'block';if(document.activeElement!==$('br'))$('br').value=s.bright;
if(key!==shown){const before=shown.split(',').map(x=>x.split(':')[0]);
$('cards').innerHTML=s.labels.length?s.labels.map(card).join(''):'<div class="empty">No digits found yet. Check the chain wiring (Circuit 10).</div>';
if(shown)s.labels.forEach(L=>{if(!before.includes(String(L.n))){$('c'+L.n).classList.add('new');toast('Label '+L.n+' connected')}});shown=key}
s.labels.forEach(L=>{view(L);$('b'+L.n).checked=L.blink;$('co'+L.n).value=L.color;const p=$('p'+L.n);if(document.activeElement!==p&&!p.value)p.placeholder='Price e.g. '+L.price;
if(L.mode==3)$('w'+L.n).value=WORDS.includes(L.word)?L.word:$('w'+L.n).value})}
function btnOf(){const e=window.event;return e&&e.target&&e.target.closest?e.target.closest('button'):null}
async function call(url){const b=btnOf();if(b){b.disabled=true}try{const r=await fetch(url);const j=await r.json();if(!r.ok){toast(j.error||'Error');return null}show(j);return j}
catch(e){toast('Board not reachable');return null}finally{if(b)b.disabled=false}}
async function act(n,m,v){const q=new URLSearchParams({l:n,m});if(v!==undefined)q.set('v',v);if(await call('/api/set?'+q)&&m!='identify'&&m!='color')toast('Label '+n+' updated');
if(m=='price')$('p'+n).value=''}
async function bright(v){await call('/api/bright?v='+v)}
async function manual(){await call('/api/manual?v='+$('mc').value)}
async function poll(){try{const r=await fetch('/api/state');show(await r.json())}catch(e){}}
poll();setInterval(poll,3000);setInterval(()=>{tick++;if(S)S.labels.forEach(view)},500);
</script></body></html>)HTML";
