/* bus_gateway: ESP32-C3 gateway for the ESL single-wire bus test (POC P1, P3).
 *
 * Talks to tags on one DATA wire and to the laptop over USB (one JSON object per line).
 * Protocol on the wire: docs/BUS-PROTOCOL.md (shared code in esl_bus_proto.h).
 *
 * Bench wiring (XH-C3M board):
 *   GPIO4 (BUS_TX, open-drain) and GPIO5 (BUS_RX) -> both to the DATA wire
 *   4.7 k resistor from DATA to 3V3 (the bus pull-up; the ESP32 pins are NOT 5 V tolerant, so no 5 V pull-up here)
 *   GND -> every tag's GND
 * With the ESL-BOX main box (2N7002 sender per shelf, diode-AND receive) set BUS_TX_INVERT to 1 and BUS_TX/RX to
 * the shelf's TX pin and IO20.
 *
 * USB commands (type "help"): info, set name|aisle|side <v>, scan, list, auto on|off, ping <id>, tinfo <id>,
 * text <id|all> <text>, gettext <id>, flash <id|all> <colour> <seconds> [steady|slow|fast] [0-2],
 * stress <id> [count] [len], baud <9600|19200|38400>.
 * Build: arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/bus_gateway
 */
#include <Arduino.h>
#include <Preferences.h>
#include "driver/uart.h"
#include "hal/gpio_ll.h"
#include "esl_bus_proto.h"

#define BUS_TX_PIN     4
#define BUS_RX_PIN     5
#define BUS_TX_INVERT  0
#define FW_VERSION     1
#define MAX_TAGS       64
#define AUTO_SCAN_MS   3000      /* hot plug: one discovery round this often */
#define KEEPALIVE_MS   10000     /* ping each tag this often */
#define LOST_AFTER     3         /* missed keep-alives before a tag is reported lost */

HardwareSerial Bus(1);
Preferences prefs;
esl_parser P;

struct Tag { uint32_t id; uint32_t last_seen; uint8_t missed; };
Tag tags[MAX_TAGS];
int ntags = 0;

uint8_t baudCode = 1;
bool autoMode = true;
uint32_t lastAutoScan = 0, lastKeepalive = 0;
int keepIdx = 0;
String gwName, aisle, side;

uint8_t rxPayload[ESL_MAX_PAYLOAD];
uint8_t rxLen;
uint32_t rxAddr;

/* ------------------------------------------------------------------ bus */
void busBegin(uint8_t code) {
  Bus.end();
  Bus.setRxBufferSize(1024);
  Bus.begin(esl_baud(code), SERIAL_8N1, BUS_RX_PIN, BUS_TX_PIN);
  Bus.setRxTimeout(1);                      /* hand bytes over after 1 symbol of silence */
  gpio_ll_od_enable(&GPIO, (gpio_num_t)BUS_TX_PIN);   /* open-drain: tags can pull the line low */
  if (BUS_TX_INVERT) uart_set_line_inverse(UART_NUM_1, UART_SIGNAL_TXD_INV);
  baudCode = code;
}

void busWrite(uint32_t addr, uint8_t cmd, const uint8_t *pl, uint8_t n) {
  uint8_t buf[2 + ESL_MAX_FRAME];
  buf[0] = buf[1] = ESL_PREAMBLE;
  uint8_t len = esl_build(buf + 2, addr, cmd, pl, n);
  while (Bus.available()) Bus.read();       /* drop anything stale */
  Bus.write(buf, 2 + len);
  Bus.flush();                              /* wait until the last stop bit is out */
}

/* Wait for a reply (cmd | 0x80) from addr. Our own echo has bit 7 clear and is skipped by the check. */
bool busReply(uint32_t addr, uint8_t cmd, uint32_t timeout_ms) {
  uint32_t t0 = millis();
  esl_frame f;
  while (millis() - t0 < timeout_ms) {
    while (Bus.available()) {
      int r = esl_feed(&P, (uint8_t)Bus.read(), millis(), &f);
      if (r == 1 && f.cmd == (uint8_t)(cmd | ESL_REPLY) && (addr == ESL_BCAST || f.addr == addr)) {
        rxAddr = f.addr; rxLen = f.n; memcpy(rxPayload, f.payload, f.n);
        return true;
      }
    }
    delay(1);
  }
  return false;
}

uint32_t replyTimeout() { return esl_wire_us(ESL_MAX_FRAME, esl_baud(baudCode)) / 1000 + 25; }

bool request(uint32_t addr, uint8_t cmd, const uint8_t *pl, uint8_t n) {
  busWrite(addr, cmd, pl, n);
  if (addr == ESL_BCAST) return true;
  return busReply(addr, cmd, replyTimeout());
}

/* ------------------------------------------------------------------ output (JSON lines) */
String hex32(uint32_t v) { char b[9]; snprintf(b, sizeof b, "%08lX", (unsigned long)v); return String(b); }
void out(const String &s) { Serial.println(s); }
String jstr(const String &s) {
  String o = "\"";
  for (size_t i = 0; i < s.length(); i++) { char c = s[i]; if (c == '"' || c == '\\') o += '\\'; if (c >= 32) o += c; }
  return o + "\"";
}
void err(const String &m) { out("{\"ev\":\"error\",\"msg\":" + jstr(m) + "}"); }
void hello() {
  out("{\"ev\":\"gw\",\"gw\":" + jstr(gwName) + ",\"aisle\":" + jstr(aisle) + ",\"side\":" + jstr(side) +
      ",\"baud\":" + String(esl_baud(baudCode)) + ",\"tags\":" + String(ntags) + ",\"auto\":" + (autoMode ? "true" : "false") +
      ",\"fw\":" + String(FW_VERSION) + "}");
}

/* ------------------------------------------------------------------ tag table */
int findTag(uint32_t id) { for (int i = 0; i < ntags; i++) if (tags[i].id == id) return i; return -1; }
void addTag(uint32_t id) {
  int i = findTag(id);
  if (i < 0 && ntags < MAX_TAGS) { tags[ntags++] = { id, millis(), 0 }; i = ntags - 1;
    out("{\"ev\":\"tag\",\"gw\":" + jstr(gwName) + ",\"id\":\"" + hex32(id) + "\",\"new\":true}"); }
  if (i >= 0) { tags[i].last_seen = millis(); tags[i].missed = 0; }
}
void dropTag(int i) {
  out("{\"ev\":\"lost\",\"gw\":" + jstr(gwName) + ",\"id\":\"" + hex32(tags[i].id) + "\"}");
  tags[i] = tags[--ntags];
}

/* ------------------------------------------------------------------ discovery */
/* One round: DISCOVER, listen through all slots, register every tag that answered cleanly.
 * Returns true if anything at all was heard (clean replies or collisions). */
bool discoverRound(uint8_t slots, uint8_t slotMs, uint8_t round, int &found, int &collisions) {
  uint8_t pl[3] = { slots, slotMs, round };
  uint16_t bad0 = P.bad;
  busWrite(ESL_BCAST, ESL_DISCOVER, pl, 3);
  uint32_t ids[64]; int nids = 0;
  uint32_t listen = 2 + (uint32_t)slots * slotMs + esl_wire_us(12, esl_baud(baudCode)) / 1000 + 5;
  uint32_t t0 = millis();
  int bytes = 0;
  esl_frame f;
  while (millis() - t0 < listen) {
    while (Bus.available()) {
      bytes++;
      if (esl_feed(&P, (uint8_t)Bus.read(), millis(), &f) == 1 && f.cmd == (ESL_DISCOVER | ESL_REPLY) && nids < 64) ids[nids++] = f.addr;
    }
    delay(1);
  }
  int echo = 2 + 9 + 3;                                     /* our own DISCOVER frame, heard back on RX */
  collisions += P.bad - bad0;
  for (int i = 0; i < nids; i++)
    if (request(ids[i], ESL_REGISTER, nullptr, 0)) { addTag(ids[i]); found++; }
  return nids > 0 || P.bad != bad0 || bytes > echo;
}

void scan(bool full) {
  uint32_t t0 = millis();
  int found = 0, collisions = 0, rounds = 0;
  if (full) { request(ESL_BCAST, ESL_FORGET_ALL, nullptr, 0); delay(5); request(ESL_BCAST, ESL_FORGET_ALL, nullptr, 0); ntags = 0; }
  uint8_t slots = 16;
  while (rounds < 40) {
    int c0 = collisions;
    bool heard = discoverRound(slots, 8, (uint8_t)rounds, found, collisions);
    rounds++;
    if (!heard) break;
    if (collisions > c0 && slots < 64) slots *= 2;          /* busy bus: spread the answers out */
  }
  out("{\"ev\":\"scan\",\"gw\":" + jstr(gwName) + ",\"found\":" + String(found) + ",\"tags\":" + String(ntags) +
      ",\"rounds\":" + String(rounds) + ",\"collisions\":" + String(collisions) + ",\"ms\":" + String(millis() - t0) + "}");
}

/* ------------------------------------------------------------------ commands */
bool parseId(const String &s, uint32_t &id) {
  if (s == "all") { id = ESL_BCAST; return true; }
  char *end; id = strtoul(s.c_str(), &end, 16);
  return *end == 0 && s.length() > 0;
}

String word(String &line) {
  line.trim();
  int sp = line.indexOf(' ');
  String w = sp < 0 ? line : line.substring(0, sp);
  line = sp < 0 ? "" : line.substring(sp + 1);
  return w;
}

void timeout(const char *cmd, uint32_t id) { out(String("{\"ev\":\"timeout\",\"cmd\":\"") + cmd + "\",\"id\":\"" + hex32(id) + "\"}"); }
void ack(const char *cmd, uint32_t id) { out(String("{\"ev\":\"ack\",\"cmd\":\"") + cmd + "\",\"id\":\"" + hex32(id) + "\"}"); }

void cmdPing(uint32_t id) {
  if (!request(id, ESL_PING, nullptr, 0) || rxLen < 9) { timeout("ping", id); return; }
  uint32_t up = rxPayload[0] | rxPayload[1] << 8 | rxPayload[2] << 16 | (uint32_t)rxPayload[3] << 24;
  out("{\"ev\":\"pong\",\"id\":\"" + hex32(id) + "\",\"uptime\":" + String(up) + ",\"ok\":" + String(rxPayload[4] | rxPayload[5] << 8) +
      ",\"bad\":" + String(rxPayload[6] | rxPayload[7] << 8) + ",\"registered\":" + String(rxPayload[8] & 1) + "}");
  addTag(id);
}

void cmdStress(uint32_t id, uint32_t count, uint8_t len) {
  if (len < 1) len = 1;
  if (len > ESL_MAX_PAYLOAD) len = ESL_MAX_PAYLOAD;
  uint32_t ok = 0, to = 0, mism = 0, t0 = millis();
  uint16_t bad0 = P.bad;
  uint8_t pl[ESL_MAX_PAYLOAD];
  for (uint32_t i = 1; i <= count; i++) {
    for (uint8_t k = 0; k < len; k++) pl[k] = (uint8_t)esp_random();
    if (!request(id, ESL_ECHO, pl, len)) to++;
    else if (rxLen != len || memcmp(rxPayload, pl, len) != 0) mism++;
    else ok++;
    if (i % 1000 == 0 || i == count)
      out("{\"ev\":\"stress\",\"id\":\"" + hex32(id) + "\",\"sent\":" + String(i) + ",\"ok\":" + String(ok) + ",\"timeout\":" + String(to) +
          ",\"mismatch\":" + String(mism) + ",\"badcrc\":" + String((uint16_t)(P.bad - bad0)) + ",\"baud\":" + String(esl_baud(baudCode)) +
          ",\"len\":" + String(len) + ",\"ms\":" + String(millis() - t0) + (i == count ? ",\"done\":true" : "") + "}");
    if (Serial.available() && Serial.peek() == 'x') { Serial.read(); out("{\"ev\":\"stress\",\"stopped\":true}"); return; }
  }
}

void handleLine(String line) {
  String c = word(line);
  uint32_t id;
  if (c == "" ) return;
  if (c == "help") {
    out("{\"ev\":\"help\",\"cmds\":\"info | set name|aisle|side <v> | scan | list | auto on|off | ping <id> | tinfo <id> | "
        "text <id|all> <text> | gettext <id> | flash <id|all> <r|g|b|y|c|m|w|off> <s> [steady|slow|fast] [0-2] | stress <id> [count] [len] | baud <rate>\"}");
  } else if (c == "info") {
    hello();
  } else if (c == "set") {
    String k = word(line); line.trim();
    if (k == "name") gwName = line; else if (k == "aisle") aisle = line; else if (k == "side") side = line; else { err("set name|aisle|side <value>"); return; }
    prefs.putString(k.c_str(), line);
    hello();
  } else if (c == "scan") {
    scan(true);
  } else if (c == "list") {
    String s = "{\"ev\":\"list\",\"gw\":" + jstr(gwName) + ",\"aisle\":" + jstr(aisle) + ",\"side\":" + jstr(side) + ",\"tags\":[";
    for (int i = 0; i < ntags; i++) s += (i ? ",\"" : "\"") + hex32(tags[i].id) + "\"";
    out(s + "]}");
  } else if (c == "auto") {
    autoMode = word(line) != "off"; hello();
  } else if (c == "ping" && parseId(word(line), id)) {
    cmdPing(id);
  } else if (c == "tinfo" && parseId(word(line), id)) {
    if (!request(id, ESL_INFO, nullptr, 0) || rxLen < 14) { timeout("tinfo", id); return; }
    String u; for (int i = 0; i < 12; i++) { char b[3]; snprintf(b, 3, "%02X", rxPayload[i]); u += b; }
    out("{\"ev\":\"tinfo\",\"id\":\"" + hex32(id) + "\",\"uid\":\"" + u + "\",\"fw\":" + String(rxPayload[12]) + ",\"type\":" + String(rxPayload[13]) + "}");
  } else if (c == "text" && parseId(word(line), id)) {
    line.trim();
    uint8_t n = line.length() > 24 ? 24 : line.length();
    if (request(id, ESL_SET_TEXT, (const uint8_t *)line.c_str(), n)) ack("text", id); else timeout("text", id);
  } else if (c == "gettext" && parseId(word(line), id)) {
    if (!request(id, ESL_GET_TEXT, nullptr, 0)) { timeout("gettext", id); return; }
    String t; for (int i = 0; i < rxLen; i++) t += (char)rxPayload[i];
    out("{\"ev\":\"text\",\"id\":\"" + hex32(id) + "\",\"text\":" + jstr(t) + "}");
  } else if (c == "flash" && parseId(word(line), id)) {
    String col = word(line); uint32_t secs = word(line).toInt(); String pat = word(line); String lev = word(line);
    const char *names = "-rgybmcw"; int ci = col == "off" ? 0 : String(names).indexOf(col.charAt(0));
    if (ci < 0) { err("colour r g b y c m w off"); return; }
    uint8_t pl[4] = { (uint8_t)(col == "off" ? 0 : ci), (uint8_t)(pat == "slow" ? 1 : pat == "fast" ? 2 : 0),
                      (uint8_t)(lev.length() ? lev.toInt() : 2), (uint8_t)(col == "off" ? 0 : (secs > 255 ? 255 : secs)) };
    if (request(id, ESL_FLASH, pl, 4)) ack("flash", id); else timeout("flash", id);
  } else if (c == "stress" && parseId(word(line), id)) {
    String n = word(line), l = word(line);
    cmdStress(id, n.length() ? n.toInt() : 10000, l.length() ? l.toInt() : 8);
  } else if (c == "baud") {
    uint32_t b = word(line).toInt(); uint8_t code = b == 9600 ? 0 : b == 38400 ? 2 : b == 19200 ? 1 : 0xFF;
    if (code == 0xFF) { err("baud 9600 | 19200 | 38400"); return; }
    request(ESL_BCAST, ESL_SET_BAUD, &code, 1); delay(5); request(ESL_BCAST, ESL_SET_BAUD, &code, 1);
    delay(40); busBegin(code); hello();
  } else {
    err("unknown or incomplete command: " + c + " (type help)");
  }
}

/* ------------------------------------------------------------------ setup / loop */
void setup() {
  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);                 /* never stall when no laptop is listening */
  prefs.begin("eslgw", false);
  gwName = prefs.getString("name", "GW-" + hex32((uint32_t)ESP.getEfuseMac()).substring(4));
  aisle = prefs.getString("aisle", "?");
  side = prefs.getString("side", "?");
  esl_parser_init(&P);
  busBegin(1);
  delay(300);
  hello();
  scan(true);
}

String lineBuf;
void loop() {
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { if (lineBuf.length()) { handleLine(lineBuf); lineBuf = ""; } }
    else if (lineBuf.length() < 120) lineBuf += ch;
  }
  if (!autoMode) return;
  uint32_t now = millis();
  if (now - lastAutoScan > AUTO_SCAN_MS) {           /* hot plug: new tags answer within a few seconds */
    lastAutoScan = now;
    int found = 0, coll = 0;
    discoverRound(8, 8, 0, found, coll);
  }
  if (ntags && now - lastKeepalive > KEEPALIVE_MS / (ntags ? ntags : 1)) {   /* spread pings over the period */
    lastKeepalive = now;
    if (keepIdx >= ntags) keepIdx = 0;
    Tag &t = tags[keepIdx];
    if (request(t.id, ESL_PING, nullptr, 0)) { t.missed = 0; t.last_seen = now; keepIdx++; }
    else if (++t.missed >= LOST_AFTER) dropTag(keepIdx);
    else keepIdx++;
  }
}
