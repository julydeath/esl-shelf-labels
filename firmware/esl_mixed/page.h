// The phone web page (own file so the Arduino tools leave it alone).
#pragma once
#include <Arduino.h>

const char PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shelf labels</title>
<style>
:root{--bg:#f5f5f3;--card:#fff;--fg:#1d1d1b;--mut:#6b6b66;--line:#ddd;--acc:#1f6feb;--sale:#c2410c;--paper:#ecebe4;--ink:#111;--ok:#2f7d32}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--card:#1f1f1d;--fg:#ecebe6;--mut:#9c9a92;--line:#33332f;--acc:#58a6ff;--sale:#fb923c;--ok:#6cc070}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.4 -apple-system,system-ui,sans-serif}
main{max-width:560px;margin:0 auto;padding:16px}
h1{font-size:20px;font-weight:600;margin:4px 0 2px}.sub{color:var(--mut);font-size:14px;margin-bottom:14px}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--ok);margin-right:6px;animation:p 2s infinite}@keyframes p{50%{opacity:.3}}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:14px}
.card.new{animation:n 1.5s}@keyframes n{0%{box-shadow:0 0 0 4px var(--acc)}100%{box-shadow:none}}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px}
.top b{font-size:17px}.kind{font-size:12px;color:var(--mut);border:1px solid var(--line);border-radius:20px;padding:2px 8px;margin-left:6px;font-weight:400}
.epd{background:var(--paper);color:var(--ink);border-radius:4px;margin-bottom:12px;position:relative;overflow:hidden;border:7px solid #2a2a28;font-family:Helvetica,Arial,sans-serif}
.epd.inv{background:var(--ink);color:var(--paper)}
.epd .ban{background:currentColor;display:flex;justify-content:space-between;padding:0 6px;font-weight:800;font-size:4.2cqw}
.epd .ban span{color:var(--paper)}.epd.inv .ban span{color:var(--ink)}
.epd{container-type:inline-size}
.epd .nm{font-size:4.6cqw;padding:2px 6px 1px;margin:0 4px;border-bottom:1px solid currentColor;white-space:nowrap;overflow:hidden}
.epd .row2{display:flex;justify-content:space-between;align-items:flex-end;padding:0 6px}
.epd .pr{font-weight:800;font-size:13cqw;line-height:1.1}
.epd .was{font-size:5cqw;text-decoration:line-through;text-decoration-thickness:2px;align-self:flex-start}
.epd .bdg{position:absolute;right:6px;top:4px;background:currentColor;border-radius:20px;padding:0 8px;font-size:3.6cqw;font-weight:800}.epd .bdg span{color:var(--paper)}.epd.inv .bdg span{color:var(--ink)}
.epd .qr{position:absolute;right:4px;top:4px;width:30%;aspect-ratio:1;background:repeating-conic-gradient(currentColor 0 25%,transparent 0 50%) 0 0/16% 16%;outline:3px solid currentColor;outline-offset:-3px}
.epd .bc{position:absolute;left:6px;bottom:4px;width:64%;height:16%;background:repeating-linear-gradient(90deg,currentColor 0 2px,transparent 2px 4px,currentColor 4px 5px,transparent 5px 8px)}
.epd .cd{position:absolute;left:0;right:0;bottom:0;background:currentColor;text-align:center;font-weight:700;font-size:3.8cqw}.epd .cd span{color:var(--paper)}.epd.inv .cd span{color:var(--ink)}
.epd .msg,.epd .ph{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:8cqw;text-align:center}
.epd .ph img{width:100%;height:100%;image-rendering:pixelated}.epd .ph{font-size:5cqw;font-weight:400}
.epd .num{position:absolute;right:4px;bottom:1px;font-size:3cqw}
.row{display:flex;gap:8px;margin-bottom:8px;align-items:center}
input,select{flex:1;min-width:0;font-size:16px;padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--fg)}
input[type=checkbox]{flex:0;width:20px;height:20px}
button{font-size:15px;padding:9px 12px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--fg);white-space:nowrap}
button.pri{background:var(--acc);border-color:var(--acc);color:#fff}button.sale{color:var(--sale);border-color:var(--sale)}
.small{font-size:13px;padding:6px 10px}
details{border-top:1px solid var(--line);padding:8px 0 0;margin-top:8px}summary{cursor:pointer;font-weight:600;font-size:15px;margin-bottom:8px}
.hint{font-size:12px;color:var(--mut);margin:-2px 0 8px}
.empty{text-align:center;color:var(--mut);padding:40px 10px}
.chip{font-size:12px;border-radius:20px;padding:2px 9px;white-space:nowrap}.chip.ok{color:var(--ok);border:1px solid var(--ok)}
.chip.up{color:var(--acc);border:1px solid var(--acc)}.chip.up:before{content:"";display:inline-block;width:9px;height:9px;margin-right:5px;border:2px solid var(--acc);border-right-color:transparent;border-radius:50%;animation:sp .8s linear infinite;vertical-align:-1px}@keyframes sp{to{transform:rotate(360deg)}}
.chip.bad{color:#fff;background:#c62828}.fault{background:#fdecea;color:#8a1c1c;border-radius:10px;padding:8px 10px;font-size:13px;margin-bottom:10px;display:none}
button:active{transform:scale(.96)}button:disabled{opacity:.5}
.lcd{background:#9fae8a;color:#1b2414;border-radius:6px;border:7px solid #2a2a28;margin-bottom:12px;text-align:right;padding:6px 12px;font:700 44px/1.1 "Courier New",monospace;letter-spacing:4px;min-height:64px;white-space:pre;overflow:hidden}
#toast{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:var(--fg);color:var(--bg);padding:8px 14px;border-radius:20px;font-size:14px;opacity:0;transition:opacity .2s;max-width:90%}
</style></head><body><main>
<h1>Shelf labels</h1><div class="sub" id="st"><span class="dot"></span>Looking for labels…</div>
<div class="row"><button style="flex:1" onclick="rescan()">Find new labels</button></div>
<div class="hint">Plugged in a new label? Tap this. Every label flashes once while the board resets them.</div>
<div id="cards"></div><div id="lcdcards"></div></main><div id="toast"></div>
<script>
const $=id=>document.getElementById(id);let S=null,shown='',photos={};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function toast(m){const t=$('toast');t.textContent=m;t.style.opacity=1;clearTimeout(t._h);t._h=setTimeout(()=>t.style.opacity=0,2200)}
const BADGES=['','NEW','HOT','FRESH','BEST','LIMITED','-10%','-20%','-50%','2 FOR 1'];
function card(L,types){const n=L.slot;return `<div class="card" id="c${n}"><div class="top"><b>Label ${n}<span class="kind">${esc(types[L.type])}</span></b><span class="chip ok" id="ch${n}">On shelf ✓</span><button class="small" onclick="act(${n},'identify')">Identify</button></div>
<div class="fault" id="fa${n}">This label stopped answering, so the board skips it to keep everything else fast. Check its wires (CS, BUSY, VCC, GND), then tap <b>Find new labels</b>.</div>
<div class="epd" id="v${n}" style="aspect-ratio:${L.w}/${L.h}"></div>
<div class="row"><input id="n${n}" maxlength="24" placeholder="Product name"></div>
<div class="row"><input id="p${n}" inputmode="decimal" placeholder="Price e.g. 12.49"><button class="pri" onclick="basic(${n})">Update</button></div>
<div class="row"><input id="w${n}" inputmode="decimal" placeholder="Old price e.g. 15.99"><button class="sale" onclick="act(${n},'sale',$('w${n}').value)">Show as SALE</button></div>
<div class="row"><button style="flex:1" onclick="act(${n},'unsale')">End sale</button><button style="flex:1" onclick="act(${n},'clear')">Clear label</button></div>
<details><summary>Extras: badge, barcode, QR code</summary>
<div class="row"><select id="b${n}">${BADGES.map(b=>`<option value="${b}">${b||'No badge'}</option>`).join('')}</select><button onclick="act(${n},'badge',$('b${n}').value)">Set badge</button></div>
<div class="row"><input id="bc${n}" inputmode="numeric" maxlength="13" placeholder="Barcode, 12-13 digits"><button onclick="act(${n},'barcode',$('bc${n}').value)">Set</button></div>
<div class="hint">EAN-13, e.g. 590123412345. Leave empty and press Set to remove.</div>
<div class="row"><input id="q${n}" maxlength="80" placeholder="QR text or link"><button onclick="act(${n},'qr',$('q${n}').value)">Set</button></div>
<div class="row"><label style="display:flex;gap:8px;align-items:center;flex:1"><input type="checkbox" id="i${n}" onchange="act(${n},'invert',this.checked?1:0)"> White on black</label></div>
</details>
<details><summary>Photo</summary>
<div class="row"><input type="file" id="f${n}" accept="image/*" onchange="pick(${n},${L.w},${L.h})"></div>
<canvas id="cv${n}" width="${L.w}" height="${L.h}" style="width:100%;image-rendering:pixelated;display:none;border:1px solid var(--line);margin-bottom:8px"></canvas>
<div class="row"><button class="pri" style="flex:1" id="sb${n}" disabled onclick="sendPhoto(${n})">Send photo to label</button><button onclick="act(${n},'image')">Show last photo</button></div>
<div class="hint">Converted to black and white dots on your phone, then sent (about 5 KB).</div>
</details>
<details><summary>Animations</summary>
<div class="row"><input id="m${n}" inputmode="numeric" placeholder="Minutes e.g. 15"><button onclick="act(${n},'countdown',$('m${n}').value||0)">Start countdown</button></div>
<div class="row"><button style="flex:1" onclick="act(${n},'countdown',0)">Stop countdown</button><button style="flex:1" onclick="act(${n},'flash')">Flash 30 s</button></div>
<div class="row"><label style="display:flex;gap:8px;align-items:center;flex:1"><input type="checkbox" id="sl${n}" onchange="act(${n},'slides',this.checked?1:0)"> Slideshow (price, sale, QR, barcode, message…)</label></div>
<div class="hint">E-paper changes in about 1 second, so animations step slowly. That's normal.</div>
</details>
<details><summary>Message</summary>
<div class="row"><input id="t${n}" maxlength="20" placeholder="e.g. Back soon"><button onclick="act(${n},'text',$('t${n}').value)">Show</button></div>
</details>
<details><summary>Settings</summary>
<div class="row"><select id="ty${n}">${types.map((t,k)=>`<option value="${k}" ${k==L.type?'selected':''}>${esc(t)}</option>`).join('')}</select><button onclick="setType(${n})">Save</button></div>
<div class="hint">Pick the panel that's plugged into this slot. The board restarts (about 20 s).</div>
</details></div>`}
function view(L){const pr=(+L.price).toFixed(2);let h='',cls='epd'+(L.inv?' inv':'');
if(L.mode==2)h=`<div class="msg">${esc(L.text)}</div>`;
else if(L.mode==4)h=`<div class="ph">${photos[L.slot]?`<img src="${photos[L.slot]}">`:'Photo'}</div>`;
else if(L.mode==1||L.mode==3){const sale=L.mode==3,was=+L.was;
if(sale)h+=`<div class="ban"><span>SALE</span><span>${was>+L.price?'-'+Math.round((was-L.price)*100/was)+'%':''}</span></div>`;
if(L.qr)h+='<div class="qr"></div>';else if(L.badge)h+=`<div class="bdg"><span>${esc(L.badge)}</span></div>`;
if(L.name)h+=`<div class="nm" style="${L.qr?'margin-right:33%':''}">${esc(L.name)}</div>`;
h+=`<div class="row2" style="${L.qr?'margin-right:33%':''}"><div class="pr">${pr}</div>${sale&&L.was?`<div class="was">${(+L.was).toFixed(2)}</div>`:''}</div>`;
if(L.cd)h+=`<div class="cd"><span>OFFER ENDS IN ${L.cd>=60?Math.ceil(L.cd/60)+' MIN':L.cd+' SEC'}</span></div>`;else if(L.barcode)h+='<div class="bc"></div>';}
h+=L.mode?`<div class="num">${L.slot}</div>`:'';const el=$('v'+L.slot);el.className=cls;el.innerHTML=h;
const ch=$('ch'+L.slot);ch.className='chip '+(L.fault?'bad':L.pending?'up':'ok');ch.textContent=L.fault?'Not answering':L.pending?'Updating shelf…':'On shelf ✓';$('fa'+L.slot).style.display=L.fault?'block':'none'}
function fill(L){const f=(id,v)=>{const e=$(id);if(e&&document.activeElement!==e&&!e.value)e.placeholder=v};
f('n'+L.slot,L.name||'Product name');f('p'+L.slot,'Price e.g. '+L.price);if(L.was)f('w'+L.slot,'Old price e.g. '+L.was);
const b=$('b'+L.slot);if(b&&document.activeElement!==b)b.value=L.badge;$('i'+L.slot).checked=L.inv;$('sl'+L.slot).checked=L.slides;
if(L.barcode)f('bc'+L.slot,L.barcode);if(L.qr)f('q'+L.slot,L.qr)}
function lcdCard(L){const n=L.n;return `<div class="card"><div class="top"><b>LCD ${n}<span class="kind">7-segment LCD</span></b><button class="small" onclick="lcd(${n},'identify')">Identify</button></div>
<div class="lcd" id="lv${n}"></div>
<div class="row"><input id="lp${n}" inputmode="decimal" placeholder="Price e.g. 12.49"><button class="pri" onclick="lcd(${n},'price',$('lp${n}').value)">Update</button></div>
<div class="row"><button class="sale" style="flex:1" onclick="lcd(${n},'sale',$('lp${n}').value)">Show as SALE</button><button style="flex:1" onclick="lcd(${n},'unsale')">End sale</button><button style="flex:1" onclick="lcd(${n},'clear')">Clear</button></div>
<div class="row"><input id="lt${n}" maxlength="6" placeholder="Message, up to 6 letters"><button onclick="lcd(${n},'text',$('lt${n}').value)">Show</button></div>
<div class="hint">Changes instantly. SALE alternates with the price.</div></div>`}
let lcdBuilt=false;
function lcdView(L){const pr=(+L.price).toFixed(2);let t='';if(L.mode==1)t=pr;else if(L.mode==2)t=L.text;else if(L.mode==3)t=(Math.floor(Date.now()/1500)%2)?'SALE':pr;
$('lv'+L.n).textContent=t||' ';const p=$('lp'+L.n);if(document.activeElement!==p&&!p.value)p.placeholder='Price e.g. '+L.price}
setInterval(()=>{if(S&&S.lcds)S.lcds.forEach(lcdView)},500);
async function lcd(n,m,v){const q=new URLSearchParams({l:n,m});if(v!==undefined&&v!=='')q.set('v',v);const b=btnOf();if(b)b.disabled=true;
try{const r=await fetch('/api/lcd?'+q);const j=await r.json();if(!r.ok){toast(j.error||'Error');return}show(j);if(m!='identify')toast('LCD '+n+' updated');if(m=='price'||m=='sale')$('lp'+n).value='';if(m=='text')$('lt'+n).value=''}
catch(e){toast('Board not reachable')}finally{if(b)b.disabled=false}}
function show(s){S=s;if(s.lcds){if(!lcdBuilt){$('lcdcards').innerHTML=s.lcds.map(lcdCard).join('');lcdBuilt=true}s.lcds.forEach(lcdView)}const live=s.labels.filter(L=>L.present);const key=live.map(L=>L.slot+':'+L.type).join(',');
$('st').innerHTML=`<span class="dot"></span>${live.length} e-paper${live.length==1?'':'s'} + ${(s.lcds||[]).length} LCDs · new ones: plug in, then tap Find new labels`;
if(key!==shown){const before=shown.split(',').map(x=>x.split(':')[0]);
$('cards').innerHTML=live.length?live.map(L=>card(L,s.types)).join(''):'<div class="empty">No e-paper labels found yet.<br>Plug one in, then tap Find new labels.</div>';
if(shown)live.forEach(L=>{if(!before.includes(String(L.slot))){$('c'+L.slot).classList.add('new');toast('Label '+L.slot+' connected')}});shown=key}
live.forEach(L=>{view(L);fill(L)})}
function btnOf(){const e=window.event;return e&&e.target&&e.target.closest?e.target.closest('button'):null}
async function call(q){const b=btnOf();if(b){b.disabled=true;b._t=b.textContent;b.textContent='Sending…'}try{const r=await fetch('/api/set?'+q);const j=await r.json();if(!r.ok){toast(j.error||'Error');return null}if(j.restart){toast('Restarting the board…');return null}show(j);return j}catch(e){toast('Board not reachable');return null}finally{if(b){b.disabled=false;b.textContent=b._t}}}
async function act(n,m,v){const q=new URLSearchParams({s:n,m});if(v!==undefined)q.set('v',v);if(await call(q))toast('Sent to label '+n+' · updating the shelf…');}
async function basic(n){const q=new URLSearchParams({s:n,m:'basic',price:$('p'+n).value.trim()});const nm=$('n'+n).value.trim();if(nm)q.set('name',nm);
if(!nm&&!$('p'+n).value.trim()){toast('Type a name or a price first');return}if(await call(q)){toast('Label '+n+' updated');$('p'+n).value='';$('n'+n).value=''}}
async function setType(n){if(!confirm('Save panel type and restart the board?'))return;await call(new URLSearchParams({s:n,m:'type',v:$('ty'+n).value}));setTimeout(()=>location.reload(),20000)}
function pick(n,W,H){const f=$('f'+n).files[0];if(!f)return;const img=new Image();img.onload=()=>{const c=$('cv'+n),x=c.getContext('2d');
const s=Math.max(W/img.width,H/img.height),w=img.width*s,h=img.height*s;x.fillStyle='#fff';x.fillRect(0,0,W,H);x.drawImage(img,(W-w)/2,(H-h)/2,w,h);
const d=x.getImageData(0,0,W,H),g=new Float32Array(W*H);for(let i=0;i<W*H;i++)g[i]=.299*d.data[4*i]+.587*d.data[4*i+1]+.114*d.data[4*i+2];
for(let y=0;y<H;y++)for(let X=0;X<W;X++){const i=y*W+X,o=g[i],v=o<128?0:255,e=o-v;g[i]=v;
if(X+1<W)g[i+1]+=e*7/16;if(y+1<H){if(X>0)g[i+W-1]+=e*3/16;g[i+W]+=e*5/16;if(X+1<W)g[i+W+1]+=e/16}}
for(let i=0;i<W*H;i++){const v=g[i]<128?0:255;d.data[4*i]=d.data[4*i+1]=d.data[4*i+2]=v;d.data[4*i+3]=255}
x.putImageData(d,0,0);c.style.display='block';c._g=g;c._W=W;c._H=H;$('sb'+n).disabled=false};img.src=URL.createObjectURL(f)}
async function sendPhoto(n){const c=$('cv'+n),W=c._W,H=c._H,g=c._g,bpr=Math.ceil(W/8);let hex='';
for(let y=0;y<H;y++)for(let b=0;b<bpr;b++){let v=0;for(let k=0;k<8;k++){const X=b*8+k;if(X<W&&g[y*W+X]<128)v|=128>>k}hex+=(v<16?'0':'')+v.toString(16)}
toast('Sending photo…');try{const r=await fetch('/api/image?s='+n,{method:'POST',headers:{'Content-Type':'text/plain'},body:hex});const j=await r.json();
if(!r.ok){toast(j.error||'Error');return}photos[n]=c.toDataURL();show(j);toast('Photo sent to label '+n)}catch(e){toast('Board not reachable')}}
async function rescan(){toast('Looking for labels… (about 10 s)');try{await fetch('/api/rescan')}catch(e){}setTimeout(poll,8000);setTimeout(poll,15000)}
async function poll(){try{const r=await fetch('/api/state');show(await r.json())}catch(e){}
const busy=S&&S.labels.some(L=>L.present&&L.pending);setTimeout(poll,busy?1000:3000)}
poll();
</script></body></html>)HTML";
