// QUICK wiring test: 0.56" common-anode LED digits wired straight to the ESP32 (circuits 13 / 14).
// No chips, no resistors. Works with 1 to 5 digits connected. No Wi-Fi needed.
// Every 2 s it switches between:
//   1) every digit counts 1 2 3 4 5 6 7 8 9 0 (one second each)
//   2) all segments + DP on ("8." everywhere)
//   3) one segment at a time a, b, c, d, e, f, g, DP (finds a wrong or loose segment wire)
//
// Segments (LOW = on): a 4, b 5, c 6, d 7, e 10, f 3, g 1, DP 0
// Digit COM (HIGH = on): digit 1 TX(21), 2 RX(20), 3 GPIO 2, 4 GPIO 8, 5 GPIO 9
// ALL_ON = true: every segment of every digit stays lit ("8." x5), to find dead digits and loose wires.
// ALL_ON = false: the counting / segment-walk test below.
const bool ALL_ON = true;

#include "driver/gpio.h"
#include "esp_timer.h"

const int SEG[8] = {4, 5, 6, 7, 10, 3, 1, 0};    // a b c d e f g DP
const int COM[5] = {21, 20, 2, 8, 9};
const uint8_t DIGIT[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

volatile uint8_t show[5];       // what each digit shows (bit0 = a ... bit7 = DP)
int cur = 0;

// Every 2 ms: switch off the current digit, set the segments for the next one, switch it on.
void scan(void*) {
  digitalWrite(COM[cur], LOW);
  cur = (cur + 1) % 5;
  uint8_t v = show[cur];
  for (int s = 0; s < 8; s++) digitalWrite(SEG[s], (v >> s) & 1 ? LOW : HIGH);
  digitalWrite(COM[cur], HIGH);
}

void setup() {
  Serial.begin(115200);
  for (int p : SEG) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); gpio_set_drive_capability((gpio_num_t)p, GPIO_DRIVE_CAP_0); }
  for (int p : COM) { pinMode(p, OUTPUT); digitalWrite(p, LOW);  gpio_set_drive_capability((gpio_num_t)p, GPIO_DRIVE_CAP_0); }
  esp_timer_create_args_t a = {};
  a.callback = scan; a.name = "scan";
  esp_timer_handle_t t; esp_timer_create(&a, &t); esp_timer_start_periodic(t, 2000);
}

void loop() {
  if (ALL_ON) {
    for (int i = 0; i < 5; i++) show[i] = 0xFF;
    Serial.println("[test] ALL_ON: every segment lit"); delay(2000);
    return;
  }
  // count 1 2 3 4 5 6 7 8 9 0 on every digit, one second each
  const int order[10] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 0};
  for (int k = 0; k < 10; k++) {
    for (int i = 0; i < 5; i++) show[i] = DIGIT[order[k]];
    Serial.printf("[test] showing %d\n", order[k]); delay(1000);
  }
  for (int i = 0; i < 5; i++) show[i] = 0xFF;
  Serial.println("[test] all segments on (8.)"); delay(1500);
  const char* names = "abcdefgP";
  for (int s = 0; s < 8; s++) {
    for (int i = 0; i < 5; i++) show[i] = 1 << s;
    Serial.printf("[test] segment %c only\n", names[s]); delay(500);
  }
}
