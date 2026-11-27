// Wiring test for the two 2.9" e-papers (docs/circuits/05-esp32-2-epapers.svg). No Wi-Fi needed.
// E-paper 1 shows a big "1", e-paper 2 a big "2", then the serial log reports how long
// each took. A draw that takes ~10 s or more means that display never answered (BUSY timeout):
// check its CS and BUSY wires first, then VCC/GND.
#define ENABLE_GxEPD2_GFX 1
#include <SPI.h>
#include <GxEPD2_BW.h>
#include <Fonts/FreeSansBold24pt7b.h>
#include <Fonts/FreeSans12pt7b.h>

const int CLK = 10, DIN = 3, DC = 1, RST = 0;
const int CS[2] = {9, 21}, BUSY_PIN[2] = {20, 8};
#define EPD_DRIVER GxEPD2_290_T94_V2     // old V1 module: GxEPD2_290

GxEPD2_BW<EPD_DRIVER, EPD_DRIVER::HEIGHT> e1(EPD_DRIVER(CS[0], DC, -1, BUSY_PIN[0]));
GxEPD2_BW<EPD_DRIVER, EPD_DRIVER::HEIGHT> e2(EPD_DRIVER(CS[1], DC, -1, BUSY_PIN[1]));
GxEPD2_GFX* e[2] = {&e1, &e2};

void draw(int k) {
  GxEPD2_GFX& d = *e[k];
  d.setRotation(1);
  d.fillScreen(GxEPD_WHITE);
  d.setTextColor(GxEPD_BLACK);
  d.drawRect(2, 2, d.width() - 4, d.height() - 4, GxEPD_BLACK);
  d.setFont(&FreeSansBold24pt7b);
  d.setCursor(20, 70);
  d.print("E-PAPER ");
  d.print(k + 1);
  d.setFont(&FreeSans12pt7b);
  d.setCursor(20, 105);
  d.print(k == 0 ? "CS 9  BUSY RX(20)" : "CS TX(21)  BUSY 8");
  Serial.printf("[test] e-paper %d: BUSY pin reads %d before drawing\n", k + 1, digitalRead(BUSY_PIN[k]));
  unsigned long t = millis();
  d.display(false);
  d.powerOff();
  unsigned long ms = millis() - t;
  Serial.printf("[test] e-paper %d drawn in %lu ms %s\n", k + 1, ms, ms > 9000 ? "<-- TIMEOUT: display did not answer" : "(OK)");
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  for (int p : CS) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }
  pinMode(RST, OUTPUT);
  digitalWrite(RST, LOW); delay(20); digitalWrite(RST, HIGH); delay(20);
  SPI.begin(CLK, -1, DIN, -1);
  e1.init(115200, true, 10, false);
  e2.init(115200, true, 10, false);
}

void loop() {
  draw(0);
  draw(1);
  Serial.println("[test] done, repeating in 20 s");
  delay(20000);
}
