// QUICK ESL: one 5-digit LED price label wired straight to the ESP32, controlled from a phone.
// No chips, no resistors (circuit 14). The ESP32 lights one digit at a time, 500 times a second,
// with its pins at the weakest drive strength, so the LEDs and the board stay safe for a demo.
//
// Segments (LOW = on): a 4, b 5, c 6, d 7, e 10, f 3, g 1, DP 0
// Digit COM (HIGH = on): digit 1 TX(21), 2 RX(20), 3 GPIO 2, 4 GPIO 8, 5 GPIO 9
// The chip version (more labels) is firmware/esl_led7.
//
// Wi-Fi: secrets.h (copy secrets.example.h). 2.4 GHz only.

#include "driver/gpio.h"
#include "esp_timer.h"
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include "secrets.h"
#include "page.h"

const int SEG[8] = {4, 5, 6, 7, 10, 3, 1, 0};    // a b c d e f g DP
const int COM[5] = {21, 20, 2, 8, 9};             // digit 1..5
const int DIGITS_PER_LABEL = 5;
const int MAX_CHIPS = 5;
const int MAX_LABELS = 1;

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

// ---------- display driver (multiplexing) ----------
const int chips = 5;                 // digits wired
const bool returnWire = true;        // (the page uses this name; here it just means "digits known")
int manualChips = 5;
uint8_t frame[MAX_CHIPS];            // what the digits should show (bit0 = a ... bit7 = DP)
volatile uint8_t live[MAX_CHIPS];    // copy used by the scanner
volatile int onTicks = 4;            // brightness: ticks out of 5 a digit stays lit
int cur = 0, tick = 0;

int activeChips() { return chips; }

// Runs every 400 us. Each digit gets 5 ticks (2 ms); it is lit for 'onTicks' of them.
void scan(void*) {
  if (tick == 0) {
    digitalWrite(COM[cur], LOW);
    cur = (cur + 1) % 5;
    uint8_t v = live[cur];
    for (int s = 0; s < 8; s++) digitalWrite(SEG[s], (v >> s) & 1 ? LOW : HIGH);
    digitalWrite(COM[cur], HIGH);
  } else if (tick == onTicks) {
    digitalWrite(COM[cur], LOW);
  }
  tick = (tick + 1) % 5;
}

void pushFrame() { for (int i = 0; i < MAX_CHIPS; i++) live[i] = frame[i]; }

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
  onTicks = map(brightness, 10, 255, 1, 5);        // 1..5 of 5 ticks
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
void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 3000) delay(10);
  for (int p : SEG) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); gpio_set_drive_capability((gpio_num_t)p, GPIO_DRIVE_CAP_0); }
  for (int p : COM) { pinMode(p, OUTPUT); digitalWrite(p, LOW);  gpio_set_drive_capability((gpio_num_t)p, GPIO_DRIVE_CAP_0); }
  esp_timer_create_args_t ta = {};
  ta.callback = scan; ta.name = "scan";
  esp_timer_handle_t timer; esp_timer_create(&ta, &timer); esp_timer_start_periodic(timer, 400);

  prefs.begin("leddirect", false);
  brightness = prefs.getUChar("bright", 200);
  for (int i = 0; i < MAX_LABELS; i++) load(i);

  memset(frame, 0, sizeof frame);
  if (labelCount()) render("Conn", frame, labelDigits(0), false);
  pushFrame();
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
    server.send(200, "application/json", stateJson());
  });
  server.onNotFound([]() { server.send(404, "text/plain", "Not found"); });
  server.begin();
}

unsigned long lastFrame = 0, lastLog = 0;

void loop() {
  server.handleClient();
  unsigned long now = millis();
  if (now - lastFrame > 50) { lastFrame = now; composeAll(now); pushFrame(); }
  if (now - lastLog > 30000) { lastLog = now; Serial.printf("Page: http://%s   labels: %d (%d digits)\n", ipText.c_str(), labelCount(), activeChips()); }
}
