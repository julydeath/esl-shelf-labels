// ESL demo: one ESP32 drives two shelf LCDs, controlled from a phone over Wi-Fi.
//
// Board: XH-C3M (ESP32-C3-MINI-1)
// LCD 1 (shelf 1): CS=7, WR=4, DATA=6
// LCD 2 (shelf 2): CS=5, WR=4, DATA=6   (WR and DATA shared with LCD 1)
//
// Phone: be on the same Wi-Fi (or be the hotspot), open http://<IP shown on LCD 1 at startup>.
// Wi-Fi name/password go in secrets.h (copy secrets.example.h). 2.4 GHz only.

// 1 = ESP32 makes its own Wi-Fi "ShelfLabels-Demo" (experimental, see README)
// 0 = join the Wi-Fi in secrets.h, retrying until it works (what we use)
//     Its own-network mode worked for joining but phones could not load the page reliably.
#define USE_OWN_HOTSPOT 0

#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <DNSServer.h>
#include <Preferences.h>
#include <HT1621.h>
#include "secrets.h"

const int PIN_WR = 4, PIN_DATA = 6;
const int CS_PINS[2] = {7, 5};

const char* AP_NAME = "ShelfLabels-Demo";
const char* AP_PASS = "shelf1234";

enum Mode { M_CLEAR = 0, M_PRICE = 1, M_TEXT = 2, M_SALE = 3 };

struct Label {
  HT1621 lcd;
  Mode mode = M_CLEAR;
  String price = "";      // e.g. "12.49"
  String text = "";       // up to 6 chars
  bool saleShowingWord = false;
  unsigned long lastSwap = 0;
  unsigned long identifyUntil = 0;
};

Label labels[2];
WebServer server(80);
DNSServer dns;
bool apMode = false;
Preferences prefs;
String ipText;

// ---------- display ----------

void drawLabel(int i) {
  Label& L = labels[i];
  if (millis() < L.identifyUntil) { L.lcd.print(i == 0 ? "SHELF1" : "SHELF2"); return; }
  switch (L.mode) {
    case M_CLEAR: L.lcd.clear(); break;
    case M_PRICE: L.lcd.print(L.price.toDouble(), 2); break;
    case M_TEXT:  L.lcd.print(L.text.c_str()); break;
    case M_SALE:
      if (L.saleShowingWord) L.lcd.print(" SALE");
      else L.lcd.print(L.price.toDouble(), 2);
      break;
  }
}

void saveLabel(int i) {
  String k = String(i);
  prefs.putUChar(("m" + k).c_str(), labels[i].mode);
  prefs.putString(("p" + k).c_str(), labels[i].price);
  prefs.putString(("t" + k).c_str(), labels[i].text);
}

void loadLabel(int i) {
  String k = String(i);
  labels[i].mode  = (Mode)prefs.getUChar(("m" + k).c_str(), M_PRICE);
  labels[i].price = prefs.getString(("p" + k).c_str(), i == 0 ? "49.99" : "12.49");
  labels[i].text  = prefs.getString(("t" + k).c_str(), "");
}

// ---------- validation ----------

bool validPrice(const String& s) {
  if (s.length() == 0 || s.length() > 7) return false;
  int dots = 0;
  for (char c : s) {
    if (c == '.') { if (++dots > 1) return false; }
    else if (c < '0' || c > '9') return false;
  }
  double v = s.toDouble();
  return v >= 0 && v <= 9999.99;
}

String cleanText(String s) {
  s.trim();
  s.toUpperCase();
  String out;
  for (char c : s) {
    if ((c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == ' ' || c == '-' || c == '_') out += c;
    if (out.length() == 6) break;
  }
  return out;
}

// ---------- web ----------

const char PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shelf labels</title>
<style>
:root{--bg:#f5f5f3;--card:#fff;--fg:#1d1d1b;--mut:#6b6b66;--line:#ddd;--acc:#1f6feb;--lcd:#c9d6b8;--seg:#1c2414;--sale:#c2410c}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--card:#1f1f1d;--fg:#ecebe6;--mut:#9c9a92;--line:#33332f;--acc:#58a6ff;--lcd:#2b3524;--seg:#d6f0b0;--sale:#fb923c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.4 -apple-system,system-ui,sans-serif}
main{max-width:520px;margin:0 auto;padding:16px}
h1{font-size:20px;font-weight:600;margin:4px 0 2px}.sub{color:var(--mut);font-size:14px;margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:14px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.top b{font-size:17px}.lcd{background:var(--lcd);color:var(--seg);font:600 30px/1 ui-monospace,Menlo,monospace;letter-spacing:4px;text-align:right;padding:12px 14px;border-radius:8px;margin-bottom:12px;min-height:56px}
.row{display:flex;gap:8px;margin-bottom:8px}
input{flex:1;min-width:0;font-size:18px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--fg)}
button{font-size:15px;padding:10px 12px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--fg);white-space:nowrap}
button.pri{background:var(--acc);border-color:var(--acc);color:#fff}button.sale{color:var(--sale);border-color:var(--sale)}
.small{font-size:13px;padding:6px 10px}
#toast{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:var(--fg);color:var(--bg);padding:8px 14px;border-radius:20px;font-size:14px;opacity:0;transition:opacity .2s}
</style></head><body><main>
<h1>Shelf labels</h1><div class="sub">Changes appear on the shelf instantly.</div>
<div id="cards"></div></main><div id="toast"></div>
<script>
const N=2;
function card(i){return `<div class="card"><div class="top"><b>Shelf ${i+1}</b><button class="small" onclick="act(${i},'identify')">Identify</button></div>
<div class="lcd" id="lcd${i}">&nbsp;</div>
<div class="row"><input id="p${i}" inputmode="decimal" placeholder="Price e.g. 12.49"><button class="pri" onclick="act(${i},'price')">Set price</button></div>
<div class="row"><button class="sale" style="flex:1" onclick="act(${i},'sale')">SALE + price</button><button style="flex:1" onclick="act(${i},'clear')">Clear</button></div>
<div class="row"><input id="t${i}" maxlength="6" placeholder="Text, max 6 e.g. OFFER"><button onclick="act(${i},'text')">Show text</button></div></div>`}
document.getElementById('cards').innerHTML=[...Array(N).keys()].map(card).join('');
function toast(m){const t=document.getElementById('toast');t.textContent=m;t.style.opacity=1;clearTimeout(t._h);t._h=setTimeout(()=>t.style.opacity=0,1800)}
function show(s){s.labels.forEach((L,i)=>{let v='';if(L.mode==1)v=(+L.price).toFixed(2);else if(L.mode==2)v=L.text;else if(L.mode==3)v='SALE '+(+L.price).toFixed(2);
document.getElementById('lcd'+i).textContent=v||' ';const p=document.getElementById('p'+i);if(document.activeElement!==p&&!p.value)p.placeholder='Price e.g. '+L.price;})}
async function act(i,m){const q=new URLSearchParams({s:i+1,m});
if(m=='price'||m=='sale'){const v=document.getElementById('p'+i).value.trim();if(v)q.set('v',v);else if(m=='price'){toast('Enter a price first');return}}
if(m=='text'){const v=document.getElementById('t'+i).value.trim();if(!v){toast('Enter some text first');return}q.set('v',v)}
try{const r=await fetch('/api/set?'+q);const j=await r.json();if(!r.ok){toast(j.error||'Error');return}show(j);toast('Shelf '+(i+1)+' updated');
if(m=='price')document.getElementById('p'+i).value='';}catch(e){toast('Label not reachable')}}
async function poll(){try{const r=await fetch('/api/state');show(await r.json())}catch(e){}}
poll();setInterval(poll,3000);
</script></body></html>)HTML";

String stateJson() {
  String j = "{\"labels\":[";
  for (int i = 0; i < 2; i++) {
    if (i) j += ",";
    j += "{\"mode\":" + String(labels[i].mode) + ",\"price\":\"" + labels[i].price +
         "\",\"text\":\"" + labels[i].text + "\"}";
  }
  return j + "]}";
}

void sendError(const String& msg) {
  server.send(400, "application/json", "{\"error\":\"" + msg + "\"}");
}

void handleSet() {
  int s = server.arg("s").toInt();
  String m = server.arg("m");
  String v = server.arg("v");
  v.trim();
  if (s < 1 || s > 2) return sendError("Unknown shelf");
  int i = s - 1;
  Label& L = labels[i];

  if (m == "price") {
    if (!validPrice(v)) return sendError("Price must be a number up to 9999.99");
    L.price = String(v.toDouble(), 2);
    L.mode = M_PRICE;
  } else if (m == "sale") {
    if (v.length()) {
      if (!validPrice(v)) return sendError("Price must be a number up to 9999.99");
      L.price = String(v.toDouble(), 2);
    }
    L.mode = M_SALE;
    L.saleShowingWord = true;
    L.lastSwap = millis();
  } else if (m == "text") {
    String t = cleanText(v);
    if (!t.length()) return sendError("Use letters and numbers only");
    L.text = t;
    L.mode = M_TEXT;
  } else if (m == "clear") {
    L.mode = M_CLEAR;
  } else if (m == "identify") {
    L.identifyUntil = millis() + 2500;
  } else {
    return sendError("Unknown action");
  }

  if (m != "identify") saveLabel(i);
  drawLabel(i);
  Serial.printf("Shelf %d -> %s %s\n", s, m.c_str(), v.c_str());
  server.send(200, "application/json", stateJson());
}

// ---------- startup ----------

void showIpOnLcd1(IPAddress ip) {
  for (int k = 0; k < 4; k++) {
    char buf[8];
    snprintf(buf, sizeof buf, "IP%4d", ip[k]);
    labels[0].lcd.print(buf);
    delay(1200);
  }
}

void setup() {
  Serial.begin(115200);

  // Keep both CS lines inactive (HIGH) before talking to either LCD.
  for (int p : CS_PINS) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }
  for (int i = 0; i < 2; i++) {
    labels[i].lcd.begin(CS_PINS[i], PIN_WR, PIN_DATA);
    digitalWrite(CS_PINS[i], HIGH);
  }
  for (int i = 0; i < 2; i++) labels[i].lcd.clear();
  labels[0].lcd.print("CONN");
  labels[1].lcd.print("CONN");

  prefs.begin("esl", false);
  for (int i = 0; i < 2; i++) loadLabel(i);

  if (!USE_OWN_HOTSPOT) {
    WiFi.mode(WIFI_STA);
    WiFi.setHostname("shelf");
    WiFi.onEvent([](WiFiEvent_t e, WiFiEventInfo_t info) {
      Serial.printf("[wifi] join failed, reason code %d\n", info.wifi_sta_disconnected.reason);
    }, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
    // Keep trying the hotspot; never start our own network in this mode.
    while (WiFi.status() != WL_CONNECTED) {
      int n = WiFi.scanNetworks();
      bool seen = false;
      for (int i = 0; i < n; i++) if (WiFi.SSID(i) == WIFI_SSID) {
        seen = true;
        Serial.printf("[wifi] hotspot visible: channel %d, signal %d dBm, security %d\n", WiFi.channel(i), WiFi.RSSI(i), WiFi.encryptionType(i));
      }
      if (!seen) {
        Serial.printf("[wifi] hotspot NOT visible (%d networks seen, name length %d)\n", n, (int)strlen(WIFI_SSID));
        for (int i = 0; i < n; i++) Serial.printf("[scan] ch%2d %4d dBm  %s\n", WiFi.channel(i), WiFi.RSSI(i), WiFi.SSID(i).c_str());
      }
      labels[0].lcd.print("NO NET");
      WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
      WiFi.setTxPower(WIFI_POWER_8_5dBm);
      Serial.print("[wifi] joining hotspot");
      unsigned long t0 = millis();
      while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) { delay(300); Serial.print("."); }
      Serial.println();
      if (WiFi.status() != WL_CONNECTED) { WiFi.disconnect(); delay(500); }
    }
  }

  IPAddress ip;
  if (!USE_OWN_HOTSPOT && WiFi.status() == WL_CONNECTED) {
    ip = WiFi.localIP();
    Serial.printf("Connected. Open http://shelf.local or http://%s\n", ip.toString().c_str());
  } else {
    Serial.println("Starting own network " + String(AP_NAME));
    WiFi.disconnect(true);
    WiFi.mode(WIFI_AP);
    WiFi.softAP(AP_NAME, AP_PASS, 6);
    // Cheap ESP32-C3 boards garble big packets at full power; lower power fixes it.
    WiFi.setTxPower(WIFI_POWER_8_5dBm);
    ip = WiFi.softAPIP();
    // Answer every name lookup with our own address, so phones pop the page up on join.
    dns.start(53, "*", ip);
    apMode = true;
    labels[0].lcd.print("AP");
    delay(1500);
    Serial.printf("Join \"%s\" (password %s), open http://%s\n", AP_NAME, AP_PASS, ip.toString().c_str());
  }
  ipText = ip.toString();
  MDNS.begin("shelf");
  MDNS.addService("http", "tcp", 80);

  WiFi.onEvent([](WiFiEvent_t e, WiFiEventInfo_t info) {
    if (e == ARDUINO_EVENT_WIFI_AP_STACONNECTED)  Serial.println("[wifi] a phone joined the network");
    if (e == ARDUINO_EVENT_WIFI_AP_STAIPASSIGNED) Serial.println("[wifi] phone got address " + IPAddress(info.wifi_ap_staipassigned.ip.addr).toString());
    if (e == ARDUINO_EVENT_WIFI_AP_STADISCONNECTED) Serial.println("[wifi] a phone left the network");
  });

  server.on("/", []() {
    Serial.println("[http] page requested by " + server.client().remoteIP().toString());
    server.send_P(200, "text/html", PAGE);
    Serial.println("[http] page sent");
  });
  server.on("/hi", []() { Serial.println("[http] tiny test page sent"); server.send(200, "text/html", "<h1>Hello from the shelf board</h1>"); });
  server.on("/api/state", []() { server.send(200, "application/json", stateJson()); });
  server.on("/api/set", []() {
    Serial.println("[http] button: s=" + server.arg("s") + " m=" + server.arg("m") + " v=" + server.arg("v"));
    handleSet();
  });

  // Answer the phone's "do I have internet?" checks with "yes", so the phone
  // keeps this Wi-Fi as its main network and the browser can reach us.
  auto online204 = []() { Serial.println("[http] phone internet check (" + server.uri() + ")"); server.send(204, "text/plain", ""); };
  auto appleOk   = []() { Serial.println("[http] phone internet check (" + server.uri() + ")");
                          server.send(200, "text/html", "<HTML><HEAD><TITLE>Success</TITLE></HEAD><BODY>Success</BODY></HTML>"); };
  server.on("/generate_204", online204);
  server.on("/gen_204", online204);
  server.on("/hotspot-detect.html", appleOk);
  server.on("/library/test/success.html", appleOk);
  server.on("/connecttest.txt", []() { server.send(200, "text/plain", "Microsoft Connect Test"); });
  server.on("/ncsi.txt", []() { server.send(200, "text/plain", "Microsoft NCSI"); });

  server.onNotFound([]() {
    Serial.println("[http] other request: " + server.hostHeader() + server.uri());
    if (apMode) {   // phone "is there internet?" checks land here: send them to our page
      server.sendHeader("Location", "http://" + ipText + "/", true);
      server.send(302, "text/plain", "");
    } else {
      server.send(404, "text/plain", "Not found");
    }
  });
  server.begin();

  showIpOnLcd1(ip);
  for (int i = 0; i < 2; i++) drawLabel(i);
}

unsigned long lastIpPrint = 0;

void loop() {
  if (apMode) dns.processNextRequest();
  server.handleClient();

  unsigned long now = millis();
  for (int i = 0; i < 2; i++) {
    Label& L = labels[i];
    if (L.identifyUntil && now >= L.identifyUntil) { L.identifyUntil = 0; drawLabel(i); }
    if (L.mode == M_SALE && !L.identifyUntil) {
      unsigned long hold = L.saleShowingWord ? 1500 : 3000;
      if (now - L.lastSwap >= hold) {
        L.saleShowingWord = !L.saleShowingWord;
        L.lastSwap = now;
        drawLabel(i);
      }
    }
  }

  if (now - lastIpPrint > 30000) {   // handy if you open the serial monitor late
    lastIpPrint = now;
    Serial.printf("Page: http://%s   phones connected: %d\n", ipText.c_str(), WiFi.softAPgetStationNum());
  }
}
