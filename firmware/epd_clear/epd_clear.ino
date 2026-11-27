// Wipes every connected e-paper to plain white and leaves it that way. No Wi-Fi.
// Same wiring as esl_epaper (circuit 8): up to 4 slots, found automatically.
//
// Each panel found gets a "deep clean": full refresh white -> black -> white -> black -> white.
// That removes the ghost/shadow left by an image that sat on the panel for days.
// Then the panel is put to sleep, so it stays white even after unplugging.
//
// Panel type per slot is read from esl_epaper's saved settings (falls back to
// slots 1-2 = 2.9" V2, slots 3-4 = 2.13" V3/V4). Saved prices are NOT erased: uploading
// esl_epaper again redraws them.
#define ENABLE_GxEPD2_GFX 1
#include <Preferences.h>
#include <SPI.h>
#include <GxEPD2_BW.h>

const int EPD_CLK = 10, EPD_DIN = 3, EPD_DC = 1, EPD_RST = 0;
const int SLOTS = 4;
const int CS_PIN[SLOTS]   = {9, 21, 7, 5};
const int BUSY_PIN[SLOTS] = {20, 8, 6, 4};
const char* TYPE_NAME[4] = {"2.9in V2", "2.9in V1", "2.13in V3/V4", "2.13in V2"};
const int DEFAULT_TYPE[SLOTS] = {0, 0, 2, 2};
// true: clean every slot even if detection finds nothing there (an empty slot just waits for
// a timeout). Useful when a panel stopped answering the detection.
const bool FORCE_ALL = true;
const SPISettings EPD_SPI(1000000, MSBFIRST, SPI_MODE0);

template <typename T> GxEPD2_GFX* panel(int cs, int busy) {
  auto* p = new GxEPD2_BW<T, T::HEIGHT>(T(cs, EPD_DC, -1, busy));
  p->epd2.selectSPI(SPI, EPD_SPI);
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

// Same detection as esl_epaper: a real panel raises BUSY briefly after a software reset.
bool probe(int i) {
  int busy = BUSY_PIN[i];
  pinMode(busy, INPUT_PULLDOWN);
  delayMicroseconds(200);
  unsigned long t = millis();
  while (digitalRead(busy) == HIGH) { if (millis() - t > 300) return false; delay(1); }
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  digitalWrite(EPD_DC, LOW);
  digitalWrite(CS_PIN[i], LOW);
  SPI.transfer(0x12);
  digitalWrite(CS_PIN[i], HIGH);
  SPI.endTransaction();
  bool seenHigh = false;
  unsigned long us = micros();
  while (micros() - us < 20000) { if (digitalRead(busy) == HIGH) { seenHigh = true; break; } }
  if (!seenHigh) return false;
  t = millis();
  while (digitalRead(busy) == HIGH) { if (millis() - t > 500) return false; delay(1); }
  return true;
}

void fill(GxEPD2_GFX* d, uint16_t col, const char* name, int slot) {
  d->setFullWindow();
  d->fillScreen(col);
  d->display(false);                      // full refresh
  Serial.printf("[clear] slot %d: %s\n", slot, name);
}

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 3000) delay(10);
  Serial.println("\n[clear] e-paper wipe starting");
  for (int i = 0; i < SLOTS; i++) { pinMode(CS_PIN[i], OUTPUT); digitalWrite(CS_PIN[i], HIGH); }
  pinMode(EPD_DC, OUTPUT);
  pinMode(EPD_RST, OUTPUT);
  digitalWrite(EPD_RST, LOW); delay(20); digitalWrite(EPD_RST, HIGH); delay(20);
  SPI.begin(EPD_CLK, -1, EPD_DIN, -1);

  // Wiring check: after a hardware reset a powered panel raises BUSY for a few ms.
  for (int i = 0; i < SLOTS; i++) pinMode(BUSY_PIN[i], INPUT_PULLDOWN);
  delay(5);
  for (int i = 0; i < SLOTS; i++) Serial.printf("[diag] slot %d BUSY at rest: %s\n", i + 1, digitalRead(BUSY_PIN[i]) ? "HIGH" : "low");
  bool high[SLOTS] = {}; int highMs[SLOTS] = {};
  digitalWrite(EPD_RST, LOW); delay(20); digitalWrite(EPD_RST, HIGH);
  unsigned long r0 = millis();
  while (millis() - r0 < 300) for (int i = 0; i < SLOTS; i++) if (digitalRead(BUSY_PIN[i])) { high[i] = true; highMs[i]++; delayMicroseconds(250); }
  for (int i = 0; i < SLOTS; i++) Serial.printf("[diag] slot %d after reset: %s\n", i + 1,
      !high[i] ? "BUSY never went HIGH (no power, no GND, RST/BUSY wire loose, or empty)" :
      digitalRead(BUSY_PIN[i]) ? "BUSY stuck HIGH (panel hung, or BUSY touching 3.3V)" : "BUSY pulsed: panel is alive");
  delay(20);

  Preferences prefs;
  prefs.begin("eslepd", true);
  int type[SLOTS];
  for (int i = 0; i < SLOTS; i++) type[i] = prefs.getUChar((String("t") + i).c_str(), DEFAULT_TYPE[i]) % 4;
  prefs.end();

  bool found[SLOTS];
  for (int i = 0; i < SLOTS; i++) {
    found[i] = probe(i);
    Serial.printf("[clear] slot %d: %s\n", i + 1, found[i] ? TYPE_NAME[type[i]] : "nothing connected");
  }
  // Each panel is set up just before it is cleaned, as esl_epaper does.
  int n = 0;
  for (int i = 0; i < SLOTS; i++) {
    if (!found[i] && !FORCE_ALL) continue;
    if (!found[i]) Serial.printf("[clear] slot %d: not detected, cleaning anyway\n", i + 1);
    unsigned long t0 = millis();
    GxEPD2_GFX* d = makePanel(type[i], CS_PIN[i], BUSY_PIN[i]);
    d->init(0, true, 10, false);
    pinMode(BUSY_PIN[i], INPUT_PULLDOWN);
    for (int k = 0; k < 2; k++) { fill(d, GxEPD_WHITE, "white", i + 1); fill(d, GxEPD_BLACK, "black", i + 1); }
    fill(d, GxEPD_WHITE, "white (final)", i + 1);
    d->hibernate();
    Serial.printf("[clear] slot %d finished in %lu s%s\n", i + 1, (millis() - t0) / 1000,
                  (millis() - t0) < 4000 ? " (too fast: probably no panel there)" : "");
    n++;
  }
  Serial.printf("[clear] done: %d e-paper(s) wiped white. Safe to unplug.\n", n);
}

void loop() {
  static unsigned long t = 0;
  if (millis() - t > 5000) { t = millis(); Serial.println("[clear] done. Safe to unplug."); }
}
