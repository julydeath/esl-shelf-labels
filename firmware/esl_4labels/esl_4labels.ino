// ESL demo, 4 labels on one ESP32: 2 x 7-segment LCD + 2 x 2.9" e-paper,
// all controlled from one phone web page over Wi-Fi.
//
// Board: XH-C3M (ESP32-C3-MINI-1).  Wiring: see docs/circuits/06-esp32-2-lcds-2-epapers.svg (e-paper only: 04 / 05)
//
//   7-segment LCDs (HT1621)            2.9" e-paper modules (Waveshare 12956)
//   WR   -> GPIO 4  (both LCDs)        CLK  -> GPIO 10 (both e-papers)
//   DATA -> GPIO 6  (both LCDs)        DIN  -> GPIO 3  (both)
//   CS   -> GPIO 7  (LCD 1)            DC   -> GPIO 1  (both)
//   CS   -> GPIO 5  (LCD 2)            RST  -> GPIO 0  (both)
//                                      CS   -> GPIO 9  (e-paper 1) / GPIO 21 "TX" (e-paper 2)
//                                      BUSY -> GPIO 20 "RX" (e-paper 1) / GPIO 8 (e-paper 2)
//
// The red RS-485 board also uses GPIO 0/1/3, so unplug it for this demo.
//
// Wi-Fi name/password: secrets.h (copy secrets.example.h). 2.4 GHz only.
// Phone: same Wi-Fi (or be the hotspot), open http://<IP>. The IP is shown on LCD 1
// and on e-paper 1 at startup, and printed on the serial log.

#define ENABLE_GxEPD2_GFX 1   // lets both e-papers share one drawing function
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <SPI.h>
#include <HT1621.h>
#include <GxEPD2_BW.h>
#include <Fonts/FreeSans9pt7b.h>
#include <Fonts/FreeSans12pt7b.h>
#include <Fonts/FreeSansBold12pt7b.h>
#include <Fonts/FreeSansBold18pt7b.h>
#include <Fonts/FreeSansBold24pt7b.h>
#include "secrets.h"

// ---------- pins ----------
const int LCD_WR = 4, LCD_DATA = 6;
const int LCD_CS[2] = {7, 5};

const int EPD_CLK = 10, EPD_DIN = 3, EPD_DC = 1, EPD_RST = 0;
const int EPD_CS[2]   = {9, 21};
const int EPD_BUSY[2] = {20, 8};

// Waveshare 2.9" module, SKU 12956. Current stock is "V2" (SSD1680 chip).
// If the screen stays blank or garbled and your module is an old V1, swap the
// driver line below for:  #define EPD_DRIVER GxEPD2_290
#define EPD_DRIVER GxEPD2_290_T94_V2

// RST is shared by both e-papers, so the library gets -1 and we pulse it ourselves once.
GxEPD2_BW<EPD_DRIVER, EPD_DRIVER::HEIGHT> epd1(EPD_DRIVER(EPD_CS[0], EPD_DC, -1, EPD_BUSY[0]));
GxEPD2_BW<EPD_DRIVER, EPD_DRIVER::HEIGHT> epd2(EPD_DRIVER(EPD_CS[1], EPD_DC, -1, EPD_BUSY[1]));
GxEPD2_GFX* epds[2] = {&epd1, &epd2};

// ---------- labels ----------
const int N = 4;                       // 0,1 = LCD   2,3 = e-paper
enum Kind { LCD = 0, EPD = 1 };
enum Mode { M_CLEAR = 0, M_PRICE = 1, M_TEXT = 2, M_SALE = 3 };

struct Label {
  Kind kind;
  int dev;                             // which LCD / which e-paper (0 or 1)
  Mode mode = M_PRICE;
  String price, text, name;
  // LCD only: SALE alternates the word and the price
  bool saleShowingWord = false;
  unsigned long lastSwap = 0;
  unsigned long identifyUntil = 0;
  // e-paper only: redraw pending, partial refresh counter
  bool dirty = false;
  int partials = 0;
};

Label labels[N];
HT1621 lcds[2];
WebServer server(80);
Preferences prefs;
String ipText;

// ---------- LCD drawing ----------

void drawLcd(int i) {
  Label& L = labels[i];
  HT1621& lcd = lcds[L.dev];
  if (millis() < L.identifyUntil) { char b[8]; snprintf(b, sizeof b, "LABEL%d", i + 1); lcd.print(b); return; }
  switch (L.mode) {
    case M_CLEAR: lcd.clear(); break;
    case M_PRICE: lcd.print(L.price.toDouble(), 2); break;
    case M_TEXT:  lcd.print(L.text.c_str()); break;
    case M_SALE:  if (L.saleShowingWord) lcd.print(" SALE"); else lcd.print(L.price.toDouble(), 2); break;
  }
}

// ---------- e-paper drawing (296 x 128, landscape) ----------

void centerText(GxEPD2_GFX& d, const String& s, const GFXfont* f, int16_t baselineY, int16_t x0 = 0, int16_t w = 296) {
  d.setFont(f);
  int16_t bx, by; uint16_t bw, bh;
  d.getTextBounds(s, 0, baselineY, &bx, &by, &bw, &bh);
  d.setCursor(x0 + (w - (int)bw) / 2 - bx, baselineY);
  d.print(s);
}

void paintEpd(GxEPD2_GFX& d, int i) {
  Label& L = labels[i];
  const int W = d.width(), H = d.height();
  d.fillScreen(GxEPD_WHITE);
  d.setTextColor(GxEPD_BLACK);

  if (millis() < L.identifyUntil) {                 // Identify: big inverted label number
    d.fillScreen(GxEPD_BLACK);
    d.setTextColor(GxEPD_WHITE);
    centerText(d, "LABEL " + String(i + 1), &FreeSansBold24pt7b, 80);
    return;
  }
  if (L.mode == M_CLEAR) return;

  if (L.mode == M_TEXT) {
    centerText(d, L.text, &FreeSansBold18pt7b, 76);
  } else {                                          // PRICE or SALE
    int top = 0;
    if (L.mode == M_SALE) {                         // black SALE banner across the top
      d.fillRect(0, 0, W, 34, GxEPD_BLACK);
      d.setTextColor(GxEPD_WHITE);
      centerText(d, "SALE", &FreeSansBold18pt7b, 29);
      d.setTextColor(GxEPD_BLACK);
      top = 34;
    }
    if (L.name.length()) {
      d.setFont(&FreeSans12pt7b);
      d.setCursor(8, top + 24);
      d.print(L.name);
      d.drawFastHLine(8, top + 32, W - 16, GxEPD_BLACK);
    }
    int priceY = L.mode == M_SALE ? H - 12 : (L.name.length() ? H - 18 : 84);
    centerText(d, L.price, &FreeSansBold24pt7b, priceY);
  }
  // tiny label number, bottom-right
  d.setFont(&FreeSans9pt7b);
  d.setTextColor(GxEPD_BLACK);
  d.setCursor(W - 22, H - 4);
  d.print(i + 1);
}

void drawEpd(int i) {
  Label& L = labels[i];
  GxEPD2_GFX& d = *epds[L.dev];
  paintEpd(d, i);
  // Partial refresh is fast (~0.5 s) and doesn't flash; a full refresh every
  // 8 updates clears any ghosting.
  bool partial = L.partials < 8;
  unsigned long t0 = millis();
  d.display(partial);
  d.powerOff();
  L.partials = partial ? L.partials + 1 : 0;
  Serial.printf("[epd] label %d drawn (%s, %lu ms)\n", i + 1, partial ? "partial" : "full", millis() - t0);
}

void drawLabel(int i) {
  if (labels[i].kind == LCD) drawLcd(i);
  else labels[i].dirty = true;          // e-paper is slow: draw from loop(), after the reply is sent
}

// ---------- storage ----------

void saveLabel(int i) {
  String k = String(i);
  prefs.putUChar(("m" + k).c_str(), labels[i].mode);
  prefs.putString(("p" + k).c_str(), labels[i].price);
  prefs.putString(("t" + k).c_str(), labels[i].text);
  prefs.putString(("n" + k).c_str(), labels[i].name);
}

void loadLabel(int i) {
  static const char* defPrice[N] = {"49.99", "12.49", "89.00", "4.99"};
  static const char* defName[N]  = {"", "", "Basmati Rice 1kg", "Fresh Milk 1L"};
  String k = String(i);
  labels[i].mode  = (Mode)prefs.getUChar(("m" + k).c_str(), M_PRICE);
  labels[i].price = prefs.getString(("p" + k).c_str(), defPrice[i]);
  labels[i].text  = prefs.getString(("t" + k).c_str(), "");
  labels[i].name  = prefs.getString(("n" + k).c_str(), defName[i]);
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

// LCD: 6 chars, A-Z 0-9 space - _ (7-segment can't do much else)
String cleanLcdText(String s) {
  s.trim(); s.toUpperCase();
  String out;
  for (char c : s) {
    if ((c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == ' ' || c == '-' || c == '_') out += c;
    if (out.length() == 6) break;
  }
  return out;
}

// e-paper: printable ASCII except " and \ (keeps the JSON simple), up to maxLen
String cleanEpdText(String s, unsigned maxLen) {
  s.trim();
  String out;
  for (char c : s) {
    if (c >= 32 && c <= 126 && c != '"' && c != '\\') out += c;
    if (out.length() == maxLen) break;
  }
  return out;
}

// ---------- web page ----------

#include "page.h"   // the phone web page

String stateJson() {
  String j = "{\"labels\":[";
  for (int i = 0; i < N; i++) {
    if (i) j += ",";
    j += "{\"type\":\"" + String(labels[i].kind == LCD ? "lcd" : "epd") + "\",\"mode\":" + String(labels[i].mode) +
         ",\"price\":\"" + labels[i].price + "\",\"text\":\"" + labels[i].text +
         "\",\"name\":\"" + labels[i].name + "\"}";
  }
  return j + "]}";
}

void sendError(const String& msg) { server.send(400, "application/json", "{\"error\":\"" + msg + "\"}"); }

void handleSet() {
  int s = server.arg("s").toInt();
  String m = server.arg("m"), v = server.arg("v");
  v.trim();
  Serial.println("[http] button: s=" + String(s) + " m=" + m + " v=" + v);
  if (s < 1 || s > N) return sendError("Unknown label");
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
    String t = L.kind == LCD ? cleanLcdText(v) : cleanEpdText(v, 12);
    if (!t.length()) return sendError(L.kind == LCD ? "Use letters and numbers only" : "Enter some text");
    L.text = t;
    L.mode = M_TEXT;
  } else if (m == "name") {
    if (L.kind == LCD) return sendError("7-segment LCDs can't show names");
    L.name = cleanEpdText(v, 20);
    if (L.mode != M_SALE) L.mode = M_PRICE;
  } else if (m == "clear") {
    L.mode = M_CLEAR;
  } else if (m == "identify") {
    L.identifyUntil = millis() + (L.kind == LCD ? 2500 : 4000);
  } else {
    return sendError("Unknown action");
  }

  if (m != "identify") saveLabel(i);
  drawLabel(i);
  server.send(200, "application/json", stateJson());
}

// ---------- startup ----------

void showIpOnLcd1(IPAddress ip) {
  for (int k = 0; k < 4; k++) {
    char buf[8];
    snprintf(buf, sizeof buf, "IP%4d", ip[k]);
    lcds[0].print(buf);
    delay(1200);
  }
}

void epdMessage(int dev, const String& line1, const String& line2) {
  GxEPD2_GFX& d = *epds[dev];
  d.fillScreen(GxEPD_WHITE);
  d.setTextColor(GxEPD_BLACK);
  centerText(d, line1, &FreeSansBold12pt7b, 52);
  centerText(d, line2, &FreeSans12pt7b, 90);
  d.display(false);
  d.powerOff();
}

void setup() {
  Serial.begin(115200);
  delay(300);

  // LCDs: keep both CS lines HIGH (inactive) before talking to either.
  for (int p : LCD_CS) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }
  for (int k = 0; k < 2; k++) { lcds[k].begin(LCD_CS[k], LCD_WR, LCD_DATA); digitalWrite(LCD_CS[k], HIGH); }
  for (int k = 0; k < 2; k++) { lcds[k].clear(); lcds[k].print("CONN"); }

  // E-papers: both CS HIGH, one shared reset pulse, then init each.
  for (int p : EPD_CS) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }
  pinMode(EPD_RST, OUTPUT);
  digitalWrite(EPD_RST, HIGH); delay(10);
  digitalWrite(EPD_RST, LOW);  delay(10);
  digitalWrite(EPD_RST, HIGH); delay(10);
  SPI.begin(EPD_CLK, -1, EPD_DIN, -1);           // SCK, MISO (unused), MOSI, SS (we drive CS ourselves)
  for (int k = 0; k < 2; k++) {
    epds[k]->init(0, true, 10, false);
    epds[k]->setRotation(1);                     // landscape, 296 x 128
  }

  for (int i = 0; i < N; i++) {
    labels[i].kind = i < 2 ? LCD : EPD;
    labels[i].dev = i % 2;
  }
  prefs.begin("esl4", false);
  for (int i = 0; i < N; i++) loadLabel(i);

  epdMessage(0, "Connecting to Wi-Fi", WIFI_SSID);

  WiFi.mode(WIFI_STA);
  WiFi.setHostname("shelf");
  WiFi.onEvent([](WiFiEvent_t e, WiFiEventInfo_t info) {
    Serial.printf("[wifi] join failed, reason code %d\n", info.wifi_sta_disconnected.reason);
  }, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
  while (WiFi.status() != WL_CONNECTED) {
    lcds[0].print("NO NET");
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    WiFi.setTxPower(WIFI_POWER_8_5dBm);          // cheap C3 boards behave better at lower power
    Serial.print("[wifi] joining");
    unsigned long t0 = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) { delay(300); Serial.print("."); }
    Serial.println();
    if (WiFi.status() != WL_CONNECTED) { WiFi.disconnect(); delay(500); }
  }
  IPAddress ip = WiFi.localIP();
  ipText = ip.toString();
  Serial.printf("Connected. Open http://%s\n", ipText.c_str());

  server.on("/", []() {
    Serial.println("[http] page requested by " + server.client().remoteIP().toString());
    server.send_P(200, "text/html", PAGE);
  });
  server.on("/api/state", []() { server.send(200, "application/json", stateJson()); });
  server.on("/api/set", handleSet);
  server.onNotFound([]() { server.send(404, "text/plain", "Not found"); });
  server.begin();

  epdMessage(0, "Open on your phone:", "http://" + ipText);
  showIpOnLcd1(ip);
  for (int i = 0; i < N; i++) drawLabel(i);
}

unsigned long lastIpPrint = 0;

void loop() {
  server.handleClient();
  unsigned long now = millis();

  for (int i = 0; i < N; i++) {
    Label& L = labels[i];
    if (L.identifyUntil && now >= L.identifyUntil) { L.identifyUntil = 0; drawLabel(i); }
    // LCD SALE: alternate the word and the price. (E-paper shows both at once.)
    if (L.kind == LCD && L.mode == M_SALE && !L.identifyUntil) {
      unsigned long hold = L.saleShowingWord ? 1500 : 3000;
      if (now - L.lastSwap >= hold) { L.saleShowingWord = !L.saleShowingWord; L.lastSwap = now; drawLcd(i); }
    }
  }
  // E-paper redraws happen here, one per loop, so the web page stays responsive.
  for (int i = 0; i < N; i++) {
    if (labels[i].kind == EPD && labels[i].dirty) { labels[i].dirty = false; drawEpd(i); break; }
  }

  if (now - lastIpPrint > 30000) { lastIpPrint = now; Serial.printf("Page: http://%s\n", ipText.c_str()); }
}
