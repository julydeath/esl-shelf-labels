// Two-display wiring test. LCD on CS 7 counts 1s, LCD on CS 5 counts 2s.
#include <HT1621.h>
HT1621 a, b;   // a = CS 7 (LCD 1), b = CS 5 (LCD 2)

void setup() {
  Serial.begin(115200);
  pinMode(7, OUTPUT); digitalWrite(7, HIGH);
  pinMode(5, OUTPUT); digitalWrite(5, HIGH);
  a.begin(7, 4, 6); digitalWrite(7, HIGH);
  b.begin(5, 4, 6); digitalWrite(5, HIGH);
  a.clear(); b.clear();
}

void loop() {
  a.print("111111"); b.print("222222");
  Serial.println("LCD1=111111  LCD2=222222");
  delay(3000);
  a.print("LCD 1"); b.print("LCD 2");
  delay(3000);
}
