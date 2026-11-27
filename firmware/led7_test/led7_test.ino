// Wiring test for 0.56" LED digits driven by chained 74HCT595 chips (docs/circuits/10-12).
// No Wi-Fi needed. Every 2 s it switches between:
//   1) every digit shows its own position number (digit 1 shows 1, digit 2 shows 2, ... 10 shows 0)
//   2) every segment and decimal point ON ("8." on all digits)
//   3) segments a..g and DP one at a time on all digits (find a swapped or dead segment wire)
// The serial log prints how many chips it found on the chain (needs the return wire on RX).
//
// Pins: DATA GPIO 3, CLOCK GPIO 10, LATCH GPIO 1, OE GPIO 0, chain return RX (GPIO 20).

const int PIN_DATA = 3, PIN_CLK = 10, PIN_LAT = 1, PIN_OE = 0, PIN_RET = 20;
const bool COMMON_ANODE = true;   // your Star Glow / Sun "CA" digits. Common cathode: false
const int MAX_CHIPS = 64;
const uint8_t DIGIT[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};  // bit0 = a ... bit6 = g, bit7 = DP

int chips = 5;   // used if the return wire isn't connected

void clockBit(bool b) {
  digitalWrite(PIN_DATA, b);
  digitalWrite(PIN_CLK, HIGH); delayMicroseconds(2);
  digitalWrite(PIN_CLK, LOW);  delayMicroseconds(2);
}

// Count the chips: clear the chain, push one '1' in, and count clocks until it comes out
// of the last chip's pin 9 into RX. The digits don't change while we do this (no latch).
int countChips() {
  for (int i = 0; i < MAX_CHIPS * 8; i++) clockBit(0);
  if (digitalRead(PIN_RET)) return -1;                  // stuck high: wiring problem
  clockBit(1);
  for (int n = 1; n <= MAX_CHIPS * 8; n++) {
    if (digitalRead(PIN_RET)) return (n + 7) / 8;
    clockBit(0);
  }
  return 0;                                             // no return wire
}

// patterns[0] is digit 1 (chip #1, next to the ESP32)
void show(const uint8_t* patterns, int n) {
  for (int i = n - 1; i >= 0; i--) {                    // last chip's byte goes in first
    uint8_t v = COMMON_ANODE ? ~patterns[i] : patterns[i];
    for (int b = 7; b >= 0; b--) clockBit((v >> b) & 1); // bit7 ends up on QH (DP), bit0 on QA (a)
  }
  digitalWrite(PIN_LAT, HIGH); delayMicroseconds(2); digitalWrite(PIN_LAT, LOW);
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_OE, OUTPUT); digitalWrite(PIN_OE, HIGH);  // outputs off while we start
  pinMode(PIN_DATA, OUTPUT); pinMode(PIN_CLK, OUTPUT); pinMode(PIN_LAT, OUTPUT);
  digitalWrite(PIN_CLK, LOW); digitalWrite(PIN_LAT, LOW);
  pinMode(PIN_RET, INPUT);
  int c = countChips();
  if (c > 0) { chips = c; Serial.printf("[test] found %d chip(s) = %d digit(s) on the chain\n", c, c); }
  else if (c == 0) Serial.printf("[test] no return wire (RX): assuming %d digits\n", chips);
  else Serial.println("[test] return wire (RX) is stuck HIGH: check the 10k/20k divider");
  uint8_t blank[MAX_CHIPS] = {0};
  show(blank, MAX_CHIPS);
  digitalWrite(PIN_OE, LOW);                             // outputs on
}

void loop() {
  uint8_t p[MAX_CHIPS];
  for (int i = 0; i < chips; i++) p[i] = DIGIT[(i + 1) % 10];
  show(p, chips); Serial.println("[test] each digit shows its position"); delay(2000);
  for (int i = 0; i < chips; i++) p[i] = 0xFF;
  show(p, chips); Serial.println("[test] all segments on (8.)"); delay(2000);
  const char* names = "abcdefgP";
  for (int s = 0; s < 8; s++) {
    for (int i = 0; i < chips; i++) p[i] = 1 << s;
    show(p, chips); Serial.printf("[test] segment %c only\n", names[s]); delay(500);
  }
}
