// Wiring test for up to 4 HT1621 LCDs on one ESP32 (docs/circuits/03-esp32-4-lcds.svg).
// LCD n shows "nnnnnn" for 3 s, then "LCD n" for 3 s, forever.
// Shared: WR = GPIO 4, DATA = GPIO 6.   CS: LCD1 = 7, LCD2 = 5, LCD3 = 10, LCD4 = 3.
// A missing LCD is harmless. If one display shows another's number, its CS wire is wrong.
#include <HT1621.h>

const int WR = 4, DATA = 6;
const int CS[4] = {7, 5, 10, 3};
HT1621 lcd[4];

void setup() {
  Serial.begin(115200);
  for (int p : CS) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }   // all inactive first
  for (int i = 0; i < 4; i++) { lcd[i].begin(CS[i], WR, DATA); digitalWrite(CS[i], HIGH); }
  for (auto& l : lcd) l.clear();
}

void loop() {
  for (int i = 0; i < 4; i++) {
    char b[8]; for (int k = 0; k < 6; k++) b[k] = '1' + i; b[6] = 0;
    lcd[i].print(b);
  }
  Serial.println("LCD1=111111 LCD2=222222 LCD3=333333 LCD4=444444");
  delay(3000);
  for (int i = 0; i < 4; i++) { char b[8]; snprintf(b, sizeof b, "LCD %d", i + 1); lcd[i].print(b); }
  delay(3000);
}
