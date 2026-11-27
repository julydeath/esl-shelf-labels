// ESL mixed app: 3 e-paper labels + 2 HT1621 LCD labels on one ESP32-C3, one phone page.
// Made from esl_epaper (which stays unchanged). Circuit 16: docs/circuits/16-esp32-3-epapers-2-lcds.svg
//
// E-paper slot 3 is switched off: its CS pin (GPIO 7) is LCD 2's CS.
// The LCDs share the e-papers' CLK (GPIO 10 = LCD WR) and DIN (GPIO 3 = LCD DATA) wires.
// Each display only listens while its own CS is LOW, so they ignore each other.
//   LCD 1: CS -> GPIO 6, WR -> GPIO 10, DATA -> GPIO 3, VCC + LED+ -> 3.3V, GND -> GND
//   LCD 2: CS -> GPIO 7, WR -> GPIO 10, DATA -> GPIO 3, VCC + LED+ -> 3.3V, GND -> GND
//
// Plug a label into any of the 4 slots and it appears on the phone page within a few
// seconds; unplug it and it disappears. No code changes needed.
//
// Board: XH-C3M (ESP32-C3-MINI-1). Wiring: docs/circuits/08-esp32-4-epapers.svg (all 30 pins drawn)
//   Shared by all e-papers:  CLK -> GPIO 10, DIN -> GPIO 3, DC -> GPIO 1, RST -> GPIO 0,
//                            VCC -> 3.3V, GND -> GND
//   Slot 1: CS -> GPIO 9,  BUSY -> RX (GPIO 20)
//   Slot 2: CS -> TX (GPIO 21), BUSY -> GPIO 8
//   Slot 3: CS -> GPIO 7,  BUSY -> GPIO 6
//   Slot 4: CS -> GPIO 5,  BUSY -> GPIO 4
// LCDs and the red RS-485 board use some of these pins: unplug them for this app.
//
// How detection works: each slot's BUSY pin has a pull-down. We send the panel a
// "software reset" command; a real panel pulls BUSY high for a moment. No panel = BUSY stays low.
//
// Panel types (2.9" / 2.13", versions) are chosen per slot on the phone page (Settings).
// Wi-Fi: secrets.h (copy secrets.example.h). 2.4 GHz only.

#define ENABLE_GxEPD2_GFX 1
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <SPI.h>
#include <GxEPD2_BW.h>
#include "HT1621m.h"   // local copy: drives pins directly (see the file)
#include "soc/gpio_reg.h"
#include "soc/gpio_sig_map.h"
#include <QRCodeGenerator.h>
#include <Fonts/FreeSans9pt7b.h>
#include <Fonts/FreeSansBold9pt7b.h>
#include <Fonts/FreeSans12pt7b.h>
#include <Fonts/FreeSansBold12pt7b.h>
#include <Fonts/FreeSansBold18pt7b.h>
#include <Fonts/FreeSansBold24pt7b.h>
#include "secrets.h"
#include "page.h"

// ---------- pins ----------
const int EPD_CLK = 10, EPD_DIN = 3, EPD_DC = 1, EPD_RST = 0;
const int SLOTS = 4;
const int CS_PIN[SLOTS]   = {9, 21, 7, 5};
const int BUSY_PIN[SLOTS] = {20, 8, 6, 4};
const bool SLOT_ON[SLOTS] = {true, true, false, true};   // slot 3 off: its CS (7) and BUSY (6) are the LCDs' CS

// ---------- LCDs (HT1621, PDC-6X1) ----------
const int LCDS = 2;
const int LCD_CS[LCDS] = {6, 7};   // LCD 1 on GPIO 6 (was 2: never reached the LCD on the bench, see LOG)
const int LCD_WR = EPD_CLK, LCD_DATA = EPD_DIN;     // shared with the e-papers
enum LMode { L_CLEAR = 0, L_PRICE = 1, L_TEXT = 2, L_SALE = 3 };
struct Lcd {
  HT1621m lcd;
  LMode mode = L_PRICE;
  String price, text;
  bool saleWord = false;
  unsigned long lastSwap = 0, identifyUntil = 0;
  bool dirty = true;
};
Lcd lcds[LCDS];
String lcdJson();

// ---------- panel types ----------
const int NTYPES = 4;
const char* TYPE_NAME[NTYPES] = {"2.9in V2", "2.9in V1", "2.13in V3/V4", "2.13in V2"};
const int DEFAULT_TYPE[SLOTS] = {0, 0, 2, 2};   // slots 1-2: 2.9", slots 3-4: 2.13"


WebServer server(80);

// ---------- label state ----------
enum Mode { M_CLEAR = 0, M_PRICE = 1, M_TEXT = 2, M_SALE = 3, M_IMAGE = 4 };

struct Slot {
  GxEPD2_GFX* d = nullptr;
  int type = 0;
  bool present = false;
  // content (saved in flash)
  Mode mode = M_PRICE;
  String name, price, was, badge, barcode, qr, text;
  bool invert = false, slides = false;
  uint8_t* img = nullptr;              // 1 bit per pixel, rows of (W+7)/8 bytes
  // live effects (not saved)
  unsigned long cdEnd = 0;             // countdown end (millis), 0 = off
  int cdShown = -1;                    // minutes (or 10 s steps) last drawn
  unsigned long identifyUntil = 0;
  unsigned long flashUntil = 0, lastFlash = 0;
  bool flashOn = false;
  int slide = 0;
  unsigned long lastSlide = 0;
  // drawing
  bool dirty = false;
  bool drawing = false;
  bool fault = false;                  // stopped answering: skipped until "Find new labels"
  int partials = 0;
  bool deepClean = false;              // next draw: full black, then full white (no ghosts)
};

// What to draw: the saved content, possibly overridden by the slideshow.
struct View {
  Mode mode; String name, price, was, badge, barcode, qr, text; bool invert; bool image;
};

Slot slots[SLOTS];

// While a panel refreshes (0.5-5 s) keep answering the phone, instead of freezing.
bool serverUp = false;
void whileBusy(const void*) { if (serverUp) server.handleClient(); }

// 1 MHz instead of the library's 4 MHz: several panels on long jumper wires share CLK/DIN,
// and a slower clock gives the signals time to settle (fewer garbled pictures).
const SPISettings EPD_SPI(1000000, MSBFIRST, SPI_MODE0);

template <typename T> GxEPD2_GFX* panel(int cs, int busy) {
  auto* p = new GxEPD2_BW<T, T::HEIGHT>(T(cs, EPD_DC, -1, busy));
  p->epd2.selectSPI(SPI, EPD_SPI);
  p->epd2.setBusyCallback(whileBusy);
  return p;
}

GxEPD2_GFX* makePanel(int type, int cs, int busy) {
  switch (type) {
    case 1:  return panel<GxEPD2_290>(cs, busy);
    case 2:  return panel<GxEPD2_213_B74>(cs, busy);
    case 3:  return panel<GxEPD2_213_B73>(cs, busy);
    default: return panel<GxEPD2_290_T94_V2>(cs, busy);
  }
}

Preferences prefs;
String ipText;
unsigned long showIpUntil = 0;
bool rescanRequested = false;
int ipSlot = -1;

int W(int i) { return slots[i].d->width(); }
int H(int i) { return slots[i].d->height(); }
int imgBytes(int i) { return ((W(i) + 7) / 8) * H(i); }

// ---------- detection ----------

const char* probeWhy = "";                     // why the last probe failed (for the log)
bool probe(int i) {
  probeWhy = "slot switched off";
  if (!SLOT_ON[i]) return false;                // never touch a switched-off slot's CS (it's an LCD's)
  int busy = BUSY_PIN[i];
  pinMode(busy, INPUT_PULLDOWN);
  delayMicroseconds(200);
  unsigned long t = millis();
  while (digitalRead(busy) == HIGH) {          // panel still busy, or pin stuck high
    if (millis() - t > 300) { probeWhy = "BUSY stuck HIGH (panel hung, or BUSY wire on 3.3V)"; return false; }
    delay(1);
  }
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  digitalWrite(EPD_DC, LOW);                   // command
  digitalWrite(CS_PIN[i], LOW);
  SPI.transfer(0x12);                          // SWRESET: real panels raise BUSY briefly
  digitalWrite(CS_PIN[i], HIGH);
  SPI.endTransaction();
  bool seenHigh = false;
  unsigned long us = micros();
  while (micros() - us < 20000) { if (digitalRead(busy) == HIGH) { seenHigh = true; break; } }
  if (!seenHigh) { probeWhy = "no answer: BUSY never went HIGH (check VCC, GND, CS, BUSY, CLK/DIN/DC wires)"; return false; }
  t = millis();
  while (digitalRead(busy) == HIGH) { if (millis() - t > 500) { probeWhy = "BUSY stayed HIGH after reset"; return false; } delay(1); }
  return true;
}

void attach(int i, bool initial) {
  slots[i].d->init(0, initial, 10, false);
  slots[i].d->setRotation(1);                  // landscape
  pinMode(BUSY_PIN[i], INPUT_PULLDOWN);        // init() sets INPUT; keep the pull-down
}

void scanSlots(bool all) {
  for (int i = 0; i < SLOTS; i++) {
    Slot& S = slots[i];
    if (!all && S.present) continue;
    bool found = probe(i);
    if (found && !S.present) {
      S.present = true;
      attach(i, true);
      S.partials = 99;                         // first draw: full refresh
      S.dirty = true;
      Serial.printf("[slot] e-paper found in slot %d (%s, %dx%d)\n", i + 1, TYPE_NAME[S.type], W(i), H(i));
    } else if (found) {
      attach(i, false);                        // re-init after the probe's reset
    } else if (!found && all && SLOT_ON[i]) {
      Serial.printf("[slot] slot %d not found: %s\n", i + 1, probeWhy);
      if (S.present) { S.present = false; S.dirty = false; }
    } else if (S.present) {
      S.present = false;
      S.dirty = false;
      Serial.printf("[slot] e-paper removed from slot %d\n", i + 1);
    }
  }
}

// ---------- drawing helpers ----------

int textW(GxEPD2_GFX& d, const String& s, const GFXfont* f) {
  d.setFont(f);
  int16_t bx, by; uint16_t bw, bh;
  d.getTextBounds(s, 0, 50, &bx, &by, &bw, &bh);
  return bw + bx;
}

void textAt(GxEPD2_GFX& d, const String& s, const GFXfont* f, int x, int y, uint16_t col) {
  d.setFont(f); d.setTextColor(col); d.setCursor(x, y); d.print(s);
}

void textCenter(GxEPD2_GFX& d, const String& s, const GFXfont* f, int x0, int w, int y, uint16_t col) {
  textAt(d, s, f, x0 + (w - textW(d, s, f)) / 2, y, col);
}

// EAN-13 barcode, module width 2 px. code = 12 or 13 digits (check digit is recomputed).
static const char* EAN_L[10] = {"0001101","0011001","0010011","0111101","0100011","0110001","0101111","0111011","0110111","0001011"};
static const char* EAN_G[10] = {"0100111","0110011","0011011","0100001","0011101","0111001","0000101","0010001","0001001","0010111"};
static const char* EAN_P[10] = {"LLLLLL","LLGLGG","LLGGLG","LLGGGL","LGLLGG","LGGLLG","LGGGLL","LGLGLG","LGLGGL","LGGLGL"};

String eanFull(const String& code12) {
  int sum = 0;
  for (int k = 0; k < 12; k++) sum += (code12[k] - '0') * (k % 2 ? 3 : 1);
  return code12 + String((10 - sum % 10) % 10);
}

void drawEan13(GxEPD2_GFX& d, const String& code, int x, int y, int h, int maxW, uint16_t fg) {
  String c = eanFull(code.substring(0, 12));
  String bits = "101";
  const char* par = EAN_P[c[0] - '0'];
  for (int k = 1; k <= 6; k++) { int v = c[k] - '0'; bits += par[k - 1] == 'L' ? EAN_L[v] : EAN_G[v]; }
  bits += "01010";
  for (int k = 7; k <= 12; k++) { int v = c[k] - '0'; String r = EAN_L[v]; for (auto& ch : r) ch = ch == '0' ? '1' : '0'; bits += r; }
  bits += "101";
  for (unsigned m = 0; m < bits.length(); m++) if (bits[m] == '1') d.fillRect(x + m * 2, y, 2, h, fg);
  if (x + 196 + textW(d, c, &FreeSans9pt7b) <= maxW) textAt(d, c, &FreeSans9pt7b, x + 196, y + h - 4, fg);
}

int drawQr(GxEPD2_GFX& d, const String& text, int xRight, int yTop, int maxSize, uint16_t fg, uint16_t bg) {
  for (uint8_t v = 1; v <= 6; v++) {
    QRCode q;
    uint8_t buf[qrcode_getBufferSize(6)];
    if (qrcode_initText(&q, buf, v, ECC_LOW, text.c_str()) < 0) continue;
    int scale = max(1, (maxSize - 4) / q.size);
    int sz = q.size * scale + 4;
    int x0 = xRight - sz, y0 = yTop;
    d.fillRect(x0, y0, sz, sz, bg);
    for (uint8_t yy = 0; yy < q.size; yy++)
      for (uint8_t xx = 0; xx < q.size; xx++)
        if (qrcode_getModule(&q, xx, yy)) d.fillRect(x0 + 2 + xx * scale, y0 + 2 + yy * scale, scale, scale, fg);
    return sz;
  }
  return 0;
}

void drawBadge(GxEPD2_GFX& d, const String& b, int xRight, int y, uint16_t fg, uint16_t bg) {
  int w = textW(d, b, &FreeSansBold9pt7b) + 14;
  d.fillRoundRect(xRight - w, y, w, 20, 10, fg);
  textAt(d, b, &FreeSansBold9pt7b, xRight - w + 7, y + 15, bg);
}


View slideView(int i) {
  Slot& S = slots[i];
  View v{S.mode, S.name, S.price, S.was, S.badge, S.barcode, S.qr, S.text, S.invert, S.mode == M_IMAGE};
  if (!S.slides) return v;
  String demoWas = String(S.price.toDouble() * 1.25, 2);
  switch (S.slide) {
    case 0: v.mode = M_PRICE; v.badge = S.badge.length() ? S.badge : "NEW"; v.qr = ""; v.barcode = ""; v.invert = false; break;
    case 1: v.mode = M_SALE; v.was = S.was.length() ? S.was : demoWas; v.qr = ""; v.barcode = ""; v.invert = false; break;
    case 2: v.mode = M_PRICE; v.qr = S.qr.length() ? S.qr : "SHELF LABEL DEMO"; v.barcode = ""; v.badge = ""; v.invert = false; break;
    case 3: v.mode = M_PRICE; v.barcode = S.barcode.length() ? S.barcode : "590123412345"; v.qr = ""; v.badge = ""; v.invert = false; break;
    case 4: v.mode = M_TEXT; v.text = "FRESH TODAY"; v.invert = true; break;
    case 5: v.mode = M_IMAGE; v.invert = false; break;
  }
  v.image = v.mode == M_IMAGE;
  return v;
}
int slideCount(int i) { return slots[i].img ? 6 : 5; }

void paint(int i) {
  Slot& S = slots[i];
  GxEPD2_GFX& d = *S.d;
  const int w = W(i), h = H(i);
  bool identify = millis() < S.identifyUntil;
  View v = slideView(i);
  bool inv = v.invert ^ (S.flashUntil && S.flashOn);
  uint16_t fg = inv ? GxEPD_WHITE : GxEPD_BLACK, bg = inv ? GxEPD_BLACK : GxEPD_WHITE;
  d.fillScreen(bg);

  if (identify) {
    d.fillScreen(GxEPD_BLACK);
    textCenter(d, "LABEL " + String(i + 1), &FreeSansBold24pt7b, 0, w, h / 2 + 10, GxEPD_WHITE);
    textCenter(d, TYPE_NAME[S.type], &FreeSans9pt7b, 0, w, h - 10, GxEPD_WHITE);
    return;
  }
  if (millis() < showIpUntil && i == ipSlot) {
    textCenter(d, "Open on your phone:", &FreeSansBold12pt7b, 0, w, 45, fg);
    textCenter(d, "http://" + ipText, &FreeSans12pt7b, 0, w, 85, fg);
    return;
  }
  if (v.mode == M_CLEAR) return;
  if (v.mode == M_IMAGE) {
    if (S.img) d.drawBitmap(0, 0, S.img, w, h, fg);
    else textCenter(d, "No photo yet", &FreeSans12pt7b, 0, w, h / 2, fg);
    return;
  }
  if (v.mode == M_TEXT) {
    const GFXfont* f = textW(d, v.text, &FreeSansBold18pt7b) <= w - 10 ? &FreeSansBold18pt7b : &FreeSansBold12pt7b;
    textCenter(d, v.text, f, 0, w, h / 2 + 12, fg);
    return;
  }

  // PRICE / SALE layout
  int top = 0;
  bool sale = v.mode == M_SALE;
  if (sale) {
    d.fillRect(0, 0, w, 24, fg);
    textAt(d, "SALE", &FreeSansBold12pt7b, 6, 19, bg);
    double was = v.was.toDouble(), now = v.price.toDouble();
    if (was > now && was > 0) textAt(d, "-" + String((int)round((was - now) * 100 / was)) + "%", &FreeSansBold12pt7b, w - 6 - textW(d, "-00%", &FreeSansBold12pt7b), 19, bg);
    top = 24;
  }
  int bottom = h;
  if (S.cdEnd) {                                          // countdown strip at the bottom
    long left = (long)(S.cdEnd - millis()) / 1000;
    if (left < 0) left = 0;
    char buf[40];
    if (left >= 60) snprintf(buf, sizeof buf, "OFFER ENDS IN %ld MIN", (left + 59) / 60);
    else snprintf(buf, sizeof buf, "OFFER ENDS IN %ld SEC", left);
    d.fillRect(0, h - 20, w, 20, fg);
    textCenter(d, buf, &FreeSansBold9pt7b, 0, w, h - 5, bg);
    bottom = h - 20;
  } else if (v.barcode.length() >= 12) {
    drawEan13(d, v.barcode, 4, h - 24, 22, w, fg);
    bottom = h - 26;
  }
  int right = w;
  if (v.qr.length()) right -= drawQr(d, v.qr, w - 2, top + 2, min(bottom - top - 4, 90), fg, bg) + 4;
  if (v.badge.length() && !v.qr.length()) drawBadge(d, v.badge, w - 4, top + 4, fg, bg);
  int nameY = top + 20;
  if (v.name.length()) {
    textAt(d, v.name, h < 125 || right < w ? &FreeSans9pt7b : &FreeSans12pt7b, 6, nameY, fg);
    d.drawFastHLine(6, nameY + 5, right - 12, fg);
  }
  // price: biggest font that fits
  const GFXfont* pf = &FreeSansBold24pt7b;
  int avail = right - 12;
  if (textW(d, v.price, pf) > avail || bottom - nameY < 46) pf = &FreeSansBold18pt7b;
  int py = bottom - 8;
  int px = 6;
  if (sale && v.was.length()) {                           // old price, crossed out
    String o = v.was;
    int ow = textW(d, o, &FreeSans12pt7b);
    int ox = right - 6 - ow, oy = nameY + 22;
    textAt(d, o, &FreeSans12pt7b, ox, oy, fg);
    d.drawLine(ox - 2, oy - 6, ox + ow + 2, oy - 6, fg);
    d.drawLine(ox - 2, oy - 5, ox + ow + 2, oy - 5, fg);
  }
  textAt(d, v.price, pf, px, py, fg);
  textAt(d, String(i + 1), &FreeSans9pt7b, w - 12, bottom - 3, fg);
}

void drawSlot(int i) {
  Slot& S = slots[i];
  if (!S.present || S.fault) return;
  if (S.deepClean) {                                     // "Clear": wipe ghosts with a black pass
    S.deepClean = false;
    S.d->setFullWindow();
    S.d->fillScreen(GxEPD_BLACK);
    S.d->display(false);
    S.partials = 99;                                     // and the white pass below is full too
  }
  paint(i);
  bool partial = S.partials < 8;
  S.drawing = true;
  unsigned long t = millis();
  S.d->display(partial);
  S.d->powerOff();
  S.drawing = false;
  unsigned long ms = millis() - t;
  S.partials = partial ? S.partials + 1 : 0;
  Serial.printf("[epd] slot %d drawn (%s, %lu ms)\n", i + 1, partial ? "partial" : "full", ms);
  if (ms < 40) {                                         // no BUSY at all: panel is gone
    S.present = false;
    Serial.printf("[slot] e-paper removed from slot %d (no answer while drawing)\n", i + 1);
  } else if (ms > 12000) {                               // BUSY never ended: panel is confused
    S.fault = true;
    S.slides = false; S.flashUntil = 0; S.cdEnd = 0;     // stop anything that would redraw it
    Serial.printf("[slot] slot %d is not answering (refresh timed out); skipped until Find new labels\n", i + 1);
  }
}

// ---------- storage ----------

String key(const char* k, int i) { return String(k) + i; }

void save(int i) {
  Slot& S = slots[i];
  prefs.putUChar(key("m", i).c_str(), S.mode);
  prefs.putString(key("n", i).c_str(), S.name);
  prefs.putString(key("p", i).c_str(), S.price);
  prefs.putString(key("w", i).c_str(), S.was);
  prefs.putString(key("b", i).c_str(), S.badge);
  prefs.putString(key("c", i).c_str(), S.barcode);
  prefs.putString(key("q", i).c_str(), S.qr);
  prefs.putString(key("x", i).c_str(), S.text);
  prefs.putBool(key("i", i).c_str(), S.invert);
  prefs.putBool(key("s", i).c_str(), S.slides);
}

void load(int i) {
  static const char* defName[SLOTS]  = {"Basmati Rice 1kg", "Fresh Milk 1L", "Olive Oil 500ml", "Brown Bread"};
  static const char* defPrice[SLOTS] = {"89.00", "4.99", "12.49", "2.75"};
  Slot& S = slots[i];
  S.type    = prefs.getUChar(key("t", i).c_str(), DEFAULT_TYPE[i]) % NTYPES;
  S.mode    = (Mode)prefs.getUChar(key("m", i).c_str(), M_PRICE);
  S.name    = prefs.getString(key("n", i).c_str(), defName[i]);
  S.price   = prefs.getString(key("p", i).c_str(), defPrice[i]);
  S.was     = prefs.getString(key("w", i).c_str(), "");
  S.badge   = prefs.getString(key("b", i).c_str(), "");
  S.barcode = prefs.getString(key("c", i).c_str(), "");
  S.qr      = prefs.getString(key("q", i).c_str(), "");
  S.text    = prefs.getString(key("x", i).c_str(), "");
  S.invert  = prefs.getBool(key("i", i).c_str(), false);
  S.slides  = prefs.getBool(key("s", i).c_str(), false);
  S.d = makePanel(S.type, CS_PIN[i], BUSY_PIN[i]);
  size_t n = prefs.getBytesLength(key("g", i).c_str());
  if (n == (size_t)imgBytes(i)) { S.img = (uint8_t*)malloc(n); prefs.getBytes(key("g", i).c_str(), S.img, n); }
  if (S.mode == M_IMAGE && !S.img) S.mode = M_PRICE;
}

// ---------- validation ----------

bool validPrice(const String& s) {
  if (s.length() == 0 || s.length() > 7) return false;
  int dots = 0;
  for (char c : s) { if (c == '.') { if (++dots > 1) return false; } else if (c < '0' || c > '9') return false; }
  return s.toDouble() <= 9999.99;
}
String clean(String s, unsigned maxLen) {
  s.trim();
  String o;
  for (char c : s) { if (c >= 32 && c <= 126 && c != '"' && c != '\\') o += c; if (o.length() == maxLen) break; }
  return o;
}

// ---------- web ----------

String stateJson() {
  String j = "{\"ip\":\"" + ipText + "\",\"types\":[";
  for (int t = 0; t < NTYPES; t++) j += String(t ? "," : "") + "\"" + TYPE_NAME[t] + "\"";
  j += "],\"labels\":[";
  for (int i = 0; i < SLOTS; i++) {
    Slot& S = slots[i];
    long cd = S.cdEnd ? max(0L, (long)(S.cdEnd - millis()) / 1000) : 0;
    if (i) j += ",";
    j += "{\"slot\":" + String(i + 1) + ",\"present\":" + (S.present ? "true" : "false") +
         ",\"type\":" + S.type + ",\"w\":" + W(i) + ",\"h\":" + H(i) + ",\"mode\":" + S.mode +
         ",\"name\":\"" + S.name + "\",\"price\":\"" + S.price + "\",\"was\":\"" + S.was +
         "\",\"badge\":\"" + S.badge + "\",\"barcode\":\"" + S.barcode + "\",\"qr\":\"" + S.qr +
         "\",\"text\":\"" + S.text + "\",\"inv\":" + (S.invert ? "true" : "false") +
         ",\"slides\":" + (S.slides ? "true" : "false") + ",\"img\":" + (S.img ? "true" : "false") +
         ",\"cd\":" + cd + ",\"flash\":" + (S.flashUntil ? "true" : "false") +
         ",\"pending\":" + ((S.dirty || S.drawing) ? "true" : "false") + ",\"fault\":" + (S.fault ? "true" : "false") + "}";
  }
  return j + "]" + lcdJson() + "}";
}

void sendError(const String& m) { server.send(400, "application/json", "{\"error\":\"" + m + "\"}"); }

void handleSet() {
  int s = server.arg("s").toInt();
  String m = server.arg("m"), v = server.arg("v");
  v.trim();
  Serial.println("[http] " + m + " slot " + String(s) + " v=" + v);
  if (s < 1 || s > SLOTS) return sendError("Unknown label");
  int i = s - 1;
  Slot& S = slots[i];
  bool keep = true;   // save to flash

  if (m == "basic") {
    String p = server.arg("price"); p.trim();
    if (p.length()) { if (!validPrice(p)) return sendError("Price must be a number up to 9999.99"); S.price = String(p.toDouble(), 2); }
    if (server.hasArg("name")) S.name = clean(server.arg("name"), 24);
    if (S.mode != M_SALE) S.mode = M_PRICE;
  } else if (m == "sale") {
    if (!validPrice(v)) return sendError("Enter the old price, e.g. 12.99");
    S.was = String(v.toDouble(), 2); S.mode = M_SALE;
  } else if (m == "unsale") {
    S.was = ""; S.mode = M_PRICE;
  } else if (m == "badge") {
    S.badge = clean(v, 8);
  } else if (m == "barcode") {
    String c;
    for (char ch : v) if (ch >= '0' && ch <= '9') c += ch;
    if (c.length() && c.length() != 12 && c.length() != 13) return sendError("Barcode: 12 or 13 digits (EAN-13)");
    S.barcode = c.substring(0, 12);
  } else if (m == "qr") {
    S.qr = clean(v, 80);
  } else if (m == "invert") {
    S.invert = v == "1";
  } else if (m == "text") {
    String t = clean(v, 20);
    if (!t.length()) return sendError("Enter a message");
    S.text = t; S.mode = M_TEXT;
  } else if (m == "image") {
    if (!S.img) return sendError("Send a photo first");
    S.mode = M_IMAGE;
  } else if (m == "clear") {
    S.mode = M_CLEAR; S.slides = false; S.cdEnd = 0;
    S.deepClean = true;                                  // partial refresh leaves faint ghosts
  } else if (m == "identify") {
    S.identifyUntil = millis() + 4000; keep = false;
  } else if (m == "countdown") {
    int mins = v.toInt();
    if (mins < 0 || mins > 600) return sendError("Minutes: 1 to 600 (0 stops it)");
    S.cdEnd = mins ? millis() + mins * 60000UL : 0; S.cdShown = -1; keep = false;
  } else if (m == "flash") {
    S.flashUntil = millis() + 30000; S.lastFlash = 0; S.flashOn = false; keep = false;
  } else if (m == "slides") {
    S.slides = v == "1"; S.slide = 0; S.lastSlide = millis();
  } else if (m == "type") {
    int t = v.toInt();
    if (t < 0 || t >= NTYPES) return sendError("Unknown panel type");
    prefs.putUChar(key("t", i).c_str(), t);
    if (S.img) { prefs.remove(key("g", i).c_str()); }   // photo size depends on the panel
    server.send(200, "application/json", "{\"restart\":true}");
    delay(300);
    ESP.restart();
  } else {
    return sendError("Unknown action");
  }
  if (keep) { save(i); S.partials = 99; }     // new content = new layout: full refresh, no ghosts
  S.dirty = true;
  server.send(200, "application/json", stateJson());
}

int hexv(char c) { return c <= '9' ? c - '0' : (c | 32) - 'a' + 10; }

void handleImage() {
  int s = server.arg("s").toInt();
  if (s < 1 || s > SLOTS) return sendError("Unknown label");
  int i = s - 1;
  Slot& S = slots[i];
  const String& body = server.arg("plain");
  int n = imgBytes(i);
  if ((int)body.length() != n * 2) return sendError("Photo has the wrong size for this panel; reload the page");
  if (!S.img) S.img = (uint8_t*)malloc(n);
  for (int k = 0; k < n; k++) S.img[k] = (hexv(body[2 * k]) << 4) | hexv(body[2 * k + 1]);
  prefs.putBytes(key("g", i).c_str(), S.img, n);
  S.mode = M_IMAGE; S.slides = false;
  save(i);
  S.dirty = true;
  S.partials = 99;                             // full refresh for a new photo
  Serial.printf("[http] photo for slot %d (%d bytes)\n", s, n);
  server.send(200, "application/json", stateJson());
}

// ---------- LCDs ----------

// The SPI hardware owns GPIO 10 and 3 for the e-papers (through the GPIO matrix). For an LCD write,
// switch just those two pins to plain GPIO output, bit-bang the LCD, then put back the exact SPI
// routing. The SPI driver itself is never stopped. Only called from loop(), never mid e-paper update.
// (SPI.end()/begin() + digitalWrite didn't work: after the first e-paper update the core blocked it.)
template <typename F> void withLcdPins(F f) {
  const int pins[2] = {LCD_WR, LCD_DATA};
  uint32_t saved[2];
  for (int k = 0; k < 2; k++) {
    saved[k] = REG_READ(GPIO_FUNC0_OUT_SEL_CFG_REG + 4 * pins[k]);
    REG_WRITE(GPIO_FUNC0_OUT_SEL_CFG_REG + 4 * pins[k], SIG_GPIO_OUT_IDX);
  }
  gpio_set_level((gpio_num_t)LCD_WR, 1);
  f();
  for (int k = 0; k < 2; k++) REG_WRITE(GPIO_FUNC0_OUT_SEL_CFG_REG + 4 * pins[k], saved[k]);
}

void lcdPaint(int i) {
  Lcd& L = lcds[i];
  if (millis() < L.identifyUntil) { L.lcd.print(i == 0 ? " LCd 1" : " LCd 2"); return; }
  switch (L.mode) {
    case L_CLEAR: L.lcd.clear(); break;
    case L_PRICE: L.lcd.print(L.price.toDouble(), 2); break;
    case L_TEXT:  L.lcd.print(L.text.c_str()); break;
    case L_SALE:  if (L.saleWord) L.lcd.print(" SALE"); else L.lcd.print(L.price.toDouble(), 2); break;
  }
}

void lcdMessage(const char* a, const char* b) {
  withLcdPins([&]() { lcds[0].lcd.print(a); lcds[1].lcd.print(b); });
}

void lcdSave(int i) {
  String k = String(i);
  prefs.putUChar(("lm" + k).c_str(), lcds[i].mode);
  prefs.putString(("lp" + k).c_str(), lcds[i].price);
  prefs.putString(("lt" + k).c_str(), lcds[i].text);
}

void lcdLoad(int i) {
  String k = String(i);
  lcds[i].mode  = (LMode)(prefs.getUChar(("lm" + k).c_str(), L_PRICE) % 4);
  lcds[i].price = prefs.getString(("lp" + k).c_str(), i == 0 ? "49.99" : "12.49");
  lcds[i].text  = prefs.getString(("lt" + k).c_str(), "");
}

String lcdJson() {
  String j = ",\"lcds\":[";
  for (int i = 0; i < LCDS; i++) {
    Lcd& L = lcds[i];
    j += String(i ? "," : "") + "{\"n\":" + (i + 1) + ",\"mode\":" + L.mode + ",\"price\":\"" + L.price +
         "\",\"text\":\"" + L.text + "\"}";
  }
  return j + "]";
}

// /api/lcd?l=1..2&m=price|sale|unsale|text|clear|identify&v=...
void handleLcd() {
  int n = server.arg("l").toInt();
  String m = server.arg("m"), v = server.arg("v");
  v.trim();
  Serial.println("[http] lcd " + String(n) + " " + m + " v=" + v);
  if (n < 1 || n > LCDS) return sendError("Unknown LCD");
  Lcd& L = lcds[n - 1];
  bool keep = true;
  if (m == "price" || m == "sale") {
    if (v.length()) { if (!validPrice(v) || v.toDouble() > 9999.99) return sendError("Price like 12.49 (up to 9999.99)"); L.price = v; }
    L.mode = m == "sale" ? L_SALE : L_PRICE; L.saleWord = false; L.lastSwap = millis();
  } else if (m == "unsale") {
    L.mode = L_PRICE;
  } else if (m == "text") {
    String t = clean(v, 6);
    if (!t.length()) return sendError("Enter up to 6 letters");
    L.text = t; L.mode = L_TEXT;
  } else if (m == "clear") {
    L.mode = L_CLEAR;
  } else if (m == "identify") {
    L.identifyUntil = millis() + 3000; keep = false;
  } else return sendError("Unknown action");
  if (keep) lcdSave(n - 1);
  L.dirty = true;
  server.send(200, "application/json", stateJson());
}

// ---------- startup ----------

void message(int i, const String& a, const String& b) {
  GxEPD2_GFX& d = *slots[i].d;
  d.fillScreen(GxEPD_WHITE);
  textCenter(d, a, &FreeSansBold12pt7b, 0, W(i), 50, GxEPD_BLACK);
  textCenter(d, b, &FreeSans12pt7b, 0, W(i), 88, GxEPD_BLACK);
  d.display(false);
  d.powerOff();
}

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 3000) delay(10);   // let the USB log catch the start-up lines
  for (int i = 0; i < SLOTS; i++) { pinMode(CS_PIN[i], OUTPUT); digitalWrite(CS_PIN[i], HIGH); }
  pinMode(EPD_DC, OUTPUT);
  pinMode(EPD_RST, OUTPUT);
  digitalWrite(EPD_RST, LOW); delay(20); digitalWrite(EPD_RST, HIGH); delay(20);
  for (int i = 0; i < LCDS; i++) { pinMode(LCD_CS[i], OUTPUT); digitalWrite(LCD_CS[i], HIGH); }
  SPI.begin(EPD_CLK, -1, EPD_DIN, -1);

  prefs.begin("eslepd", false);
  for (int i = 0; i < LCDS; i++) lcdLoad(i);
  withLcdPins([]() { for (int i = 0; i < LCDS; i++) { lcds[i].lcd.begin(LCD_CS[i], LCD_WR, LCD_DATA); lcds[i].lcd.clear(); } });
  lcdMessage("111111", "222222");               // which LCD is which: 1 = CS GPIO 6, 2 = CS GPIO 7
  delay(2000);
  lcdMessage("  CONN", "  CONN");
  for (int i = 0; i < SLOTS; i++) load(i);
  scanSlots(true);
  for (int i = 0; i < SLOTS; i++) if (slots[i].present && ipSlot < 0) ipSlot = i;
  int n = 0; for (auto& S : slots) n += S.present;
  Serial.printf("[slot] %d e-paper(s) found at startup\n", n);
  if (ipSlot >= 0) message(ipSlot, "Connecting to Wi-Fi", WIFI_SSID);

  WiFi.mode(WIFI_STA);
  WiFi.setHostname("shelf");
  WiFi.onEvent([](WiFiEvent_t e, WiFiEventInfo_t info) {
    Serial.printf("[wifi] disconnected, reason %d\n", info.wifi_sta_disconnected.reason);
  }, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
  while (WiFi.status() != WL_CONNECTED) {
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    WiFi.setTxPower(WIFI_POWER_8_5dBm);
    { String l; for (int i = 0; i < SLOTS; i++) if (slots[i].present) l += String(i + 1) + " "; Serial.println("[slot] labels connected: " + (l.length() ? l : String("none"))); }
    Serial.print("[wifi] joining");
    unsigned long t0 = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) { delay(300); Serial.print("."); }
    Serial.println();
    if (WiFi.status() != WL_CONNECTED) { WiFi.disconnect(); delay(500); }
  }
  WiFi.setAutoReconnect(true);
  ipText = WiFi.localIP().toString();
  Serial.printf("Connected. Open http://%s\n", ipText.c_str());
  MDNS.begin("shelf");
  MDNS.addService("http", "tcp", 80);

  server.on("/", []() { Serial.println("[http] page"); server.send_P(200, "text/html", PAGE); });
  server.on("/api/state", []() { server.send(200, "application/json", stateJson()); });
  server.on("/api/set", handleSet);
  server.on("/api/image", HTTP_POST, handleImage);
  server.on("/api/lcd", handleLcd);
  server.on("/api/rescan", []() { rescanRequested = true; server.send(200, "application/json", stateJson()); });
  server.onNotFound([]() { server.send(404, "text/plain", "Not found"); });
  server.begin();
  serverUp = true;

  showIpUntil = millis() + 20000;                // IP stays on the first label for 20 s
  for (int i = 0; i < SLOTS; i++) slots[i].dirty = true;
  for (int i = 0; i < LCDS; i++) lcds[i].dirty = true;
}

unsigned long lastScan = 0, lastFullScan = 0, lastLog = 0;

// "Find new labels": a newly plugged panel only answers after a hardware reset, and RST is
// shared, so every panel is reset, set up again and fully redrawn (one flash each).
void fullRescan() {
  Serial.println("[slot] full rescan with reset");
  digitalWrite(EPD_RST, LOW); delay(20); digitalWrite(EPD_RST, HIGH); delay(20);
  for (int i = 0; i < SLOTS; i++) { slots[i].present = false; slots[i].fault = false; }
  scanSlots(true);
  for (int i = 0; i < SLOTS; i++) if (slots[i].present) { slots[i].partials = 99; slots[i].dirty = true; }
}

void loop() {
  server.handleClient();
  unsigned long now = millis();

  for (int i = 0; i < SLOTS; i++) {
    Slot& S = slots[i];
    if (!S.present) continue;
    if (S.identifyUntil && now >= S.identifyUntil) { S.identifyUntil = 0; S.dirty = true; }
    if (showIpUntil && now >= showIpUntil && i == ipSlot) S.dirty = true;
    if (S.flashUntil) {
      if (now >= S.flashUntil) { S.flashUntil = 0; S.flashOn = false; S.dirty = true; }
      else if (now - S.lastFlash >= 3000) { S.lastFlash = now; S.flashOn = !S.flashOn; S.dirty = true; }
    }
    if (S.cdEnd) {
      long left = (long)(S.cdEnd - now) / 1000;
      if (left <= 0) { S.cdEnd = 0; S.dirty = true; Serial.printf("[epd] slot %d countdown ended\n", i + 1); }
      else { int step = left >= 60 ? (left + 59) / 60 : 1000 + left / 10; if (step != S.cdShown) { S.cdShown = step; S.dirty = true; } }
    }
    if (S.slides && now - S.lastSlide >= 12000) { S.lastSlide = now; S.slide = (S.slide + 1) % slideCount(i); S.partials = 99; S.dirty = true; }
  }
  if (showIpUntil && now >= showIpUntil) showIpUntil = 0;

  // LCDs: SALE alternates with the price every 1.5 s; drawing takes well under 1 ms
  bool lcdDirty = false;
  for (int i = 0; i < LCDS; i++) {
    Lcd& L = lcds[i];
    if (L.mode == L_SALE && now - L.lastSwap >= 1500) { L.lastSwap = now; L.saleWord = !L.saleWord; L.dirty = true; }
    if (L.identifyUntil && now >= L.identifyUntil) { L.identifyUntil = 0; L.dirty = true; }
    lcdDirty |= L.dirty;
  }
  if (lcdDirty) withLcdPins([]() { for (int i = 0; i < LCDS; i++) if (lcds[i].dirty) { lcds[i].dirty = false; lcdPaint(i); } });

  // one e-paper redraw per loop, so the page stays responsive
  for (int i = 0; i < SLOTS; i++) if (slots[i].present && slots[i].dirty) { slots[i].dirty = false; drawSlot(i); break; }

  // hot-plug: look for new panels every 3 s, re-check connected ones every 20 s
  bool busy = false; for (auto& S : slots) busy |= S.dirty;
  if (!busy && now - lastScan > 3000) {        // check empty slots only; connected labels are never touched
    lastScan = now;
    scanSlots(false);
  }
  if (rescanRequested) { rescanRequested = false; fullRescan(); }
  if (now - lastLog > 30000) {
    lastLog = now;
    int n = 0; for (auto& S : slots) n += S.present;
    Serial.printf("Page: http://%s   labels connected: %d\n", ipText.c_str(), n);
  }
}
