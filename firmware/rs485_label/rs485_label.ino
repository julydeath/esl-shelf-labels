// ESL PoC step 2: a shelf label that listens on the RS-485 bus.
//
// Board: XH-C3M (ESP32-C3-MINI-1)
// LCD 1 (HT1621):  CS=7, WR=4, DATA=6
// Red MAX3485:     RO=3 (ESP32 receives), DI=0 (ESP32 sends), DE+RE=1
//
// Message format, one per line, 9600 baud:
//   01 12.49   -> label 01 shows 12.49
//   01 SALE    -> label 01 shows SALE
//   01 CLR     -> label 01 clears the display
// Messages for other IDs are ignored. Label replies "01 OK" or "01 ERR".

#include <HT1621.h>

const char* MY_ID = "01";     // change for each label on the bus

const int PIN_RX  = 3;        // red board RO
const int PIN_TX  = 0;        // red board DI
const int PIN_DIR = 1;        // red board DE + RE (LOW = listen, HIGH = talk)

const int LCD_CS = 7, LCD_WR = 4, LCD_DATA = 6;

HT1621 lcd;
String line;

void busSend(const String& msg) {
  digitalWrite(PIN_DIR, HIGH);   // talk
  delayMicroseconds(100);
  Serial1.print(msg);
  Serial1.print('\n');
  Serial1.flush();               // wait until every byte is out
  delayMicroseconds(100);
  digitalWrite(PIN_DIR, LOW);    // back to listening
}

bool isNumber(const String& s) {
  if (s.length() == 0) return false;
  bool dot = false;
  for (unsigned i = 0; i < s.length(); i++) {
    char c = s[i];
    if (c == '.' && !dot) { dot = true; continue; }
    if (c == '-' && i == 0) continue;
    if (c < '0' || c > '9') return false;
  }
  return true;
}

void handle(String msg) {
  msg.trim();
  if (msg.length() == 0) return;
  Serial.println("bus: " + msg);

  int sp = msg.indexOf(' ');
  String id   = sp < 0 ? msg : msg.substring(0, sp);
  String body = sp < 0 ? ""  : msg.substring(sp + 1);
  body.trim();

  if (id != MY_ID) return;       // not for me

  if (body.equalsIgnoreCase("CLR")) {
    lcd.clear();
  } else if (isNumber(body)) {
    lcd.print(body.toDouble(), 2);
  } else if (body.length() > 0 && body.length() <= 6) {
    body.toUpperCase();
    lcd.print(body.c_str());
  } else {
    busSend(String(MY_ID) + " ERR");
    return;
  }
  busSend(String(MY_ID) + " OK");
}

void setup() {
  Serial.begin(115200);                         // USB debug output
  pinMode(PIN_DIR, OUTPUT);
  digitalWrite(PIN_DIR, LOW);                   // start listening
  Serial1.begin(9600, SERIAL_8N1, PIN_RX, PIN_TX);

  lcd.begin(LCD_CS, LCD_WR, LCD_DATA);
  lcd.clear();
  lcd.print("ID 01");
  Serial.println("Label 01 ready, listening on RS-485");
}

void loop() {
  while (Serial1.available()) {
    char c = Serial1.read();
    if (c == '\n' || c == '\r') {
      handle(line);
      line = "";
    } else if (line.length() < 32) {
      line += c;
    }
  }
}
