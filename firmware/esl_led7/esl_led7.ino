// ESL with 0.56" LED digits: price labels of 5 digits each, controlled from a phone over Wi-Fi.
//
// Every digit has its own 74HCT595 chip; all chips form ONE chain (3 wires from the ESP32).
// The board counts the chips by itself (through the return wire on RX), so a new label shows
// up on the phone page a few seconds after you extend the chain. No code changes.
//
// Board: XH-C3M (ESP32-C3-MINI-1). Wiring: docs/circuits/10 (1 digit), 11 (1 label), 12 (4 labels)
//   DATA  -> GPIO 3  -> chip #1 pin 14          OE    -> GPIO 0  -> every chip pin 13 (+10k to 3.3V)
//   CLOCK -> GPIO 10 -> every chip pin 11       Return: last chip pin 9 -> 10k -> RX (GPIO 20) -> 20k -> GND
//   LATCH -> GPIO 1  -> every chip pin 12
//
// Wi-Fi: secrets.h (copy secrets.example.h). 2.4 GHz only.

#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include "secrets.h"
#include "page.h"

const int PIN_DATA = 3, PIN_CLK = 10, PIN_LAT = 1, PIN_OE = 0, PIN_RET = 20;
const bool COMMON_ANODE = true;     // Star Glow 056 RCA / Sun 056 CA. Common cathode digits: false
const int DIGITS_PER_LABEL = 5;
const int MAX_CHIPS = 60;           // 12 labels
const int MAX_LABELS = MAX_CHIPS / DIGITS_PER_LABEL;

// ---------- 7-segment font: bit0 = a ... bit6 = g, bit7 = decimal point ----------
uint8_t glyph(char c) {
  switch (c) {
    case '0': return 0x3F; case '1': return 0x06; case '2': return 0x5B; case '3': return 0x4F; case '4': return 0x66;
    case '5': return 0x6D; case '6': return 0x7D; case '7': return 0x07; case '8': return 0x7F; case '9': return 0x6F;
    case 'A': case 'a': return 0x77; case 'B': case 'b': return 0x7C; case 'C': return 0x39; case 'c': return 0x58;
    case 'D': case 'd': return 0x5E; case 'E': case 'e': return 0x79; case 'F': case 'f': return 0x71;
    case 'G': case 'g': return 0x3D; case 'H': return 0x76; case 'h': return 0x74; case 'I': case 'i': return 0x30;
    case 'J': case 'j': return 0x1E; case 'L': case 'l': return 0x38; case 'N': case 'n': case 'M': case 'm': return 0x54;
    case 'O': return 0x3F; case 'o': return 0x5C; case 'P': case 'p': return 0x73; case 'Q': case 'q': return 0x67;
    case 'R': case 'r': return 0x50; case 'S': case 's': return 0x6D; case 'T': case 't': return 0x78;
    case 'U': case 'V': case 'W': return 0x3E; case 'u': case 'v': case 'w': return 0x1C;
    case 'Y': case 'y': return 0x6E; case 'K': case 'k': case 'X': case 'x': return 0x76; case 'Z': case 'z': return 0x5B;
    case '-': return 0x40; case '_': return 0x08; case '=': return 0x48; case '"': return 0x22; case '\'': return 0x02;
    default: return 0x00;
  }
}

// Text -> 'n' digit patterns. A '.' lights the decimal point of the digit before it.
// right = right-align (prices), else centre (words). Returns false if it doesn't fit.
bool render(const String& s, uint8_t* out, int n, bool right) {
  uint8_t tmp[16]; int k = 0;
  for (unsigned i = 0; i < s.length(); i++) {
    char c = s[i];
    if (c == '.' || c == ',') { if (k == 0) { if (k >= 16) return false; tmp[k++] = 0; } tmp[k - 1] |= 0x80; continue; }
    if (k >= 16) return false;
    tmp[k++] = glyph(c);
  }
  if (k > n) return false;
  int pad = right ? n - k : (n - k) / 2;
  for (int i = 0; i < n; i++) out[i] = (i >= pad && i - pad < k) ? tmp[i - pad] : 0;
  return true;
}

// ---------- chain ----------
int chips = 0;                 // found on the chain (0 = none / no return wire)
int manualChips = 0;           // used when there's no return wire (set on the page)
bool returnWire = false;
uint8_t frame[MAX_CHIPS];      // frame[0] = digit 1 (chip #1, next to the ESP32)

void clockBit(bool b) {
  digitalWrite(PIN_DATA, b);
  digitalWrite(PIN_CLK, HIGH); delayMicroseconds(1);
  digitalWrite(PIN_CLK, LOW);  delayMicroseconds(1);
}

// Push a single '1' through and count clocks until it appears on the return wire.
// The digits keep showing their picture meanwhile (we don't pulse LATCH).
int countChips() {
  for (int i = 0; i < MAX_CHIPS * 8; i++) clockBit(0);
  if (digitalRead(PIN_RET)) return -1;
  clockBit(1);
  for (int n = 1; n <= MAX_CHIPS * 8; n++) {
    if (digitalRead(PIN_RET)) return (n + 7) / 8;
    clockBit(0);
  }
  return 0;
}

int activeChips() { return returnWire ? chips : manualChips; }

void pushFrame() {
  int n = activeChips();
  for (int i = n - 1; i >= 0; i--) {
    uint8_t v = COMMON_ANODE ? ~frame[i] : frame[i];
    for (int b = 7; b >= 0; b--) clockBit((v >> b) & 1);
  }
  digitalWrite(PIN_LAT, HIGH); delayMicroseconds(1); digitalWrite(PIN_LAT, LOW);
}

// ---------- labels ----------
enum Mode { M_CLEAR = 0, M_PRICE = 1, M_TEXT = 2, M_ALT = 3 };   // ALT: word <-> price (e.g. SALE)

struct Label {
  Mode mode = M_PRICE;
  String price = "49.99", text = "", word = "SALE", color = "red";
  bool blink = false;
  unsigned long identifyUntil = 0;
};
Label labels[MAX_LABELS];
Preferences prefs;
WebServer server(80);
String ipText;
int brightness = 200;          // 10..255
unsigned long bootMsgUntil = 0, bootMsgStart = 0;
String bootMsg[4];

int labelCount() { int n = activeChips(); return (n + DIGITS_PER_LABEL - 1) / DIGITS_PER_LABEL; }
int labelDigits(int i) { int n = activeChips() - i * DIGITS_PER_LABEL; return n < DIGITS_PER_LABEL ? n : DIGITS_PER_LABEL; }

void composeLabel(int i, unsigned long now, uint8_t* out) {
  Label& L = labels[i];
  int n = labelDigits(i);
  for (int k = 0; k < n; k++) out[k] = 0;
  if (now < L.identifyUntil) { render("L" + String(i + 1), out, n, false); if ((now / 300) % 2) for (int k = 0; k < n; k++) out[k] = 0; return; }
  if (i == 0 && now < bootMsgUntil) { render(bootMsg[((now - bootMsgStart) / 1200) % 4], out, n, true); return; }
  switch (L.mode) {
    case M_CLEAR: return;
    case M_PRICE: render(L.price, out, n, true); break;
    case M_TEXT:  render(L.text, out, n, false); break;
    case M_ALT:   if ((now / 1500) % 3 == 0) render(L.word, out, n, false); else render(L.price, out, n, true); break;
  }
  if (L.blink && (now / 500) % 2) for (int k = 0; k < n; k++) out[k] = 0;
}

void composeAll(unsigned long now) {
  memset(frame, 0, sizeof frame);
  for (int i = 0; i < labelCount(); i++) composeLabel(i, now, frame + i * DIGITS_PER_LABEL);
}

void setBrightness(int b) {
  brightness = constrain(b, 10, 255);
  ledcWrite(PIN_OE, 255 - brightness);           // OE is active LOW: more LOW time = brighter
}

// ---------- storage ----------
String key(const char* k, int i) { return String(k) + i; }
void save(int i) {
  Label& L = labels[i];
  prefs.putUChar(key("m", i).c_str(), L.mode);
  prefs.putString(key("p", i).c_str(), L.price);
  prefs.putString(key("t", i).c_str(), L.text);
  prefs.putString(key("w", i).c_str(), L.word);
  prefs.putString(key("c", i).c_str(), L.color);
  prefs.putBool(key("b", i).c_str(), L.blink);
}
void load(int i) {
  static const char* defPrice[4] = {"49.99", "12.49", "89.00", "4.99"};
  Label& L = labels[i];
  L.mode  = (Mode)prefs.getUChar(key("m", i).c_str(), M_PRICE);
  L.price = prefs.getString(key("p", i).c_str(), defPrice[i % 4]);
  L.text  = prefs.getString(key("t", i).c_str(), "");
  L.word  = prefs.getString(key("w", i).c_str(), "SALE");
  L.color = prefs.getString(key("c", i).c_str(), i % 2 ? "green" : "red");
  L.blink = prefs.getBool(key("b", i).c_str(), false);
}

// ---------- validation ----------
bool validPrice(const String& s, int digits) {
  if (!s.length()) return false;
  int dots = 0, nd = 0;
  for (char c : s) { if (c == '.') { if (++dots > 1) return false; } else if (c >= '0' && c <= '9') nd++; else return false; }
  return nd >= 1 && nd <= digits;
}
String cleanWord(String s, int digits) {
  s.trim();
  String o; int nd = 0;
  for (char c : s) {
    if (c == '.' ) { if (o.length()) o += c; continue; }
    if (isalnum(c) || c == ' ' || c == '-' || c == '_') { if (nd == digits) break; o += c; nd++; }
  }
  return o;
}

// ---------- web ----------
String stateJson() {
  String j = "{\"ip\":\"" + ipText + "\",\"chips\":" + activeChips() + ",\"returnWire\":" + (returnWire ? "true" : "false") +
             ",\"manual\":" + manualChips + ",\"bright\":" + brightness + ",\"per\":" + DIGITS_PER_LABEL + ",\"labels\":[";
  for (int i = 0; i < labelCount(); i++) {
    Label& L = labels[i];
    if (i) j += ",";
    j += "{\"n\":" + String(i + 1) + ",\"digits\":" + labelDigits(i) + ",\"mode\":" + L.mode + ",\"price\":\"" + L.price +
         "\",\"text\":\"" + L.text + "\",\"word\":\"" + L.word + "\",\"color\":\"" + L.color + "\",\"blink\":" + (L.blink ? "true" : "false") + "}";
  }
  return j + "]}";
}
void sendError(const String& m) { server.send(400, "application/json", "{\"error\":\"" + m + "\"}"); }

void handleSet() {
  int l = server.arg("l").toInt();
  String m = server.arg("m"), v = server.arg("v");
  v.trim();
  Serial.println("[http] label " + String(l) + " " + m + " " + v);
  if (l < 1 || l > labelCount()) return sendError("Unknown label");
  int i = l - 1, n = labelDigits(i);
  Label& L = labels[i];
  if (m == "price") {
    if (!validPrice(v, n)) return sendError("Price: up to " + String(n) + " digits, e.g. 149.99");
    L.price = v; if (L.mode != M_ALT) L.mode = M_PRICE;
  } else if (m == "alt") {
    String w = cleanWord(v.length() ? v : L.word, n);
    if (!w.length()) return sendError("Pick a word");
    L.word = w; L.mode = M_ALT;
  } else if (m == "noalt") {
    L.mode = M_PRICE;
  } else if (m == "text") {
    String t = cleanWord(v, n);
    if (!t.length()) return sendError("Type up to " + String(n) + " letters or numbers");
    L.text = t; L.mode = M_TEXT;
  } else if (m == "blink") {
    L.blink = v == "1";
  } else if (m == "color") {
    L.color = v == "green" ? "green" : "red";
  } else if (m == "clear") {
    L.mode = M_CLEAR; L.blink = false;
  } else if (m == "identify") {
    L.identifyUntil = millis() + 3000;
    server.send(200, "application/json", stateJson());
    return;
  } else {
    return sendError("Unknown action");
  }
  save(i);
  server.send(200, "application/json", stateJson());
}

// ---------- setup / loop ----------
void scanChain(bool log) {
  int c = countChips();
  bool rw = c > 0;
  if (rw != returnWire || (rw && c != chips)) {
    int before = labelCount();
    returnWire = rw;
    if (rw) chips = min(c, MAX_CHIPS);
    Serial.printf("[chain] %s: %d chip(s) = %d label(s)\n", rw ? "return wire OK" : "no return wire", activeChips(), labelCount());
    for (int i = before; i < labelCount(); i++) Serial.printf("[chain] label %d connected\n", i + 1);
  } else if (log && c < 0) {
    Serial.println("[chain] return wire stuck HIGH: check the 10k/20k divider on RX");
  }
}

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 3000) delay(10);
  pinMode(PIN_DATA, OUTPUT); pinMode(PIN_CLK, OUTPUT); pinMode(PIN_LAT, OUTPUT);
  digitalWrite(PIN_CLK, LOW); digitalWrite(PIN_LAT, LOW);
  pinMode(PIN_RET, INPUT);
  pinMode(PIN_OE, OUTPUT); digitalWrite(PIN_OE, HIGH);   // digits off until the first picture is ready

  prefs.begin("led7", false);
  manualChips = prefs.getUChar("manual", DIGITS_PER_LABEL);
  brightness = prefs.getUChar("bright", 200);
  for (int i = 0; i < MAX_LABELS; i++) load(i);
  scanChain(true);

  memset(frame, 0, sizeof frame);
  if (labelCount()) render("Conn", frame, labelDigits(0), false);
  pushFrame();
  ledcAttach(PIN_OE, 2000, 8);
  setBrightness(brightness);

  WiFi.mode(WIFI_STA);
  WiFi.setHostname("shelf");
  while (WiFi.status() != WL_CONNECTED) {
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    WiFi.setTxPower(WIFI_POWER_8_5dBm);
    Serial.print("[wifi] joining");
    unsigned long t0 = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) { delay(300); Serial.print("."); }
    Serial.println();
    if (WiFi.status() != WL_CONNECTED) { WiFi.disconnect(); delay(500); }
  }
  WiFi.setAutoReconnect(true);
  IPAddress ip = WiFi.localIP();
  ipText = ip.toString();
  Serial.printf("Connected. Open http://%s\n", ipText.c_str());
  MDNS.begin("shelf");
  for (int k = 0; k < 4; k++) bootMsg[k] = (k == 0 ? "IP " : "") + String(ip[k]);
  bootMsgStart = millis();
  bootMsgUntil = bootMsgStart + 4 * 1200 * 2;          // label 1 shows the IP, twice

  server.on("/", []() { Serial.println("[http] page"); server.send_P(200, "text/html", PAGE); });
  server.on("/api/state", []() { server.send(200, "application/json", stateJson()); });
  server.on("/api/set", handleSet);
  server.on("/api/bright", []() {
    setBrightness(server.arg("v").toInt()); prefs.putUChar("bright", brightness);
    server.send(200, "application/json", stateJson());
  });
  server.on("/api/manual", []() {
    manualChips = constrain(server.arg("v").toInt(), 1, MAX_CHIPS); prefs.putUChar("manual", manualChips);
    server.send(200, "application/json", stateJson());
  });
  server.onNotFound([]() { server.send(404, "text/plain", "Not found"); });
  server.begin();
}

unsigned long lastFrame = 0, lastScan = 0, lastLog = 0;

void loop() {
  server.handleClient();
  unsigned long now = millis();
  if (now - lastScan > 3000) { lastScan = now; scanChain(false); }   // new label? (no flicker)
  if (now - lastFrame > 50) { lastFrame = now; composeAll(now); pushFrame(); }
  if (now - lastLog > 30000) { lastLog = now; Serial.printf("Page: http://%s   labels: %d (%d digits)\n", ipText.c_str(), labelCount(), activeChips()); }
}
