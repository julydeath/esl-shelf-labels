// ESL PoC step 1: show "SALE" then the price on the HT1621 6-digit LCD (PDC-6X1)
// Wiring: 3V3->Vcc/LED+, GND->Gnd, GPIO7->CS, GPIO4->WR, GPIO6->Data
#include <HT1621.h>

HT1621 lcd;

const double PRICE = 49.99;
const unsigned long SALE_MS  = 1500;  // how long "SALE" stays up
const unsigned long PRICE_MS = 3000;  // how long the price stays up

void setup() {
  Serial.begin(115200);
  lcd.begin(7, 4, 6);   // CS, WR, Data
  lcd.clear();
}

void loop() {
  lcd.print(" SALE");   // leading space centres it on the 6 digits
  delay(SALE_MS);

  lcd.print(PRICE, 2);
  delay(PRICE_MS);
}
