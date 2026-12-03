# ESL bus protocol (single wire), version 1

_3 Dec 2026. Used by `firmware/bus_tag_ch32` (tags), `firmware/bus_gateway` (gateway) and `tools/esl_bus.py` (laptop). The code is in [`firmware/bus_proto/esl_bus_proto.h`](../firmware/bus_proto/esl_bus_proto.h), shared by both firmwares._

## Wire
- **One DATA wire, shared by every tag on a rail.** It is open-drain: anyone may pull it low, nobody drives it high.
- **Idle level:** high, set by a pull-up in the gateway.
  - Bench: 4.7 kΩ to 3.3 V.
  - Main box: 4.7 kΩ to 3.3 V per shelf; a 5 V option is planned (config C3).
- **UART:** 8N1, LSB first. **19,200 baud** by default; 9,600 and 38,400 can be selected (config C1).
- **Tag side:** the CH32V003's USART1 in single-wire half-duplex mode on PD5. On the tag PCBs, an AO3400A level shifter sits between PD5 and the DATA pin.
- **Gateway side:**
  - **Bench:** an ESP32 TX pin (open-drain) and an RX pin, both tied to DATA.
  - **Main box:** a 2N7002 per shelf sends; a diode-AND receives.

## Frame (both directions)
| Byte(s) | Field | Notes |
|---|---|---|
| 0x55 0x55 | Preamble | Sent by the gateway before every frame, to wake sleeping tags later. Ignored by the parser |
| 0xA5 | SOF | Start of frame |
| 1 | LEN | 5 + payload length |
| 4 | ADDR | Tag id, little-endian. Gateway → tag: the destination. Tag → gateway: the sender. `FFFFFFFF` = every tag |
| 1 | CMD | Bit 7 clear: request from the gateway. Bit 7 set: reply from a tag |
| 0–32 | PAYLOAD | |
| 2 | CRC | CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF) over LEN … PAYLOAD, big-endian |

**Timing:**
- A gap of more than **5 ms** inside a frame throws the frame away.
- A tag waits **1 ms** after the request ends, then replies.
- The gateway waits up to (time for a 41-byte frame + 25 ms) for the reply: about 46 ms at 19,200 baud.
- **Echo:** both sides hear their own frames on the shared wire. Requests have bit 7 clear and replies have it set, so each side simply ignores the other kind.

## Tag id
- **32-bit id:** the chip's 96-bit factory unique id (ESIG UNIID1-3), folded: `U1 ^ rotl(U2, 11) ^ rotl(U3, 22)`.
- **Full 96-bit id:** returned by INFO.
- No switches, no per-tag firmware.
- A 32-bit collision only matters on the same rail (about 100 tags), where it is about 1 in 10⁶.

## Commands
| CMD | Name | Request payload | Reply payload | Broadcast? |
|---|---|---|---|---|
| 0x01 | PING | — | uptime s (u32), frames ok (u16), frames bad (u16), flags (bit 0 registered, bits 1–2 baud code) | no reply |
| 0x02 | INFO | — | uid (12 bytes), firmware version (u8), tag type (0x10 dev board, 0x11 LCD tag, 0x12 e-paper tag) | no reply |
| 0x03 | ECHO | n bytes | the same n bytes | no reply |
| 0x10 | SET_TEXT | text, up to 24 ASCII bytes (price) | status (0 = ok) | yes, silent |
| 0x11 | FLASH | colour (bit 0 R, bit 1 G, bit 2 B), pattern (0 steady, 1 slow 1 Hz, 2 fast 4 Hz), level (0–2), seconds (0 = stop) | status | yes, silent |
| 0x12 | GET_TEXT | — | the stored text | no reply |
| 0x20 | DISCOVER | slots (1–64), slot ms, round | **empty reply in a random slot**, only from tags not yet registered | broadcast only |
| 0x21 | REGISTER | — | status; the tag stops answering DISCOVER | — |
| 0x22 | FORGET_ALL | — | — (every tag clears "registered") | broadcast only |
| 0x30 | SET_BAUD | code (0 = 9,600, 1 = 19,200, 2 = 38,400) | — (switch after 20 ms) | broadcast only |

## Discovery and hot plug
1. **Start:** at power-up and on `scan`, the gateway broadcasts FORGET_ALL twice.
2. **Rounds:** each round, the gateway broadcasts DISCOVER (16 slots × 8 ms).
   - Every unregistered tag picks a random slot and sends an empty reply with its id.
   - The gateway REGISTERs every id it heard cleanly.
3. **Collisions:** two tags in one slot give a bad CRC. Nothing is damaged, because the wire is open-drain. The gateway doubles the slots (up to 64) and runs another round.
4. **End:** the scan stops after a round with silence on the wire.
5. **Hot plug:** the gateway runs one small round (8 slots) every 3 s, so a new tag appears within about 3 s (test 3).
6. **Keep-alive and lost tags:**
   - The gateway pings every tag about every 10 s, spread out. After 3 missed pings it reports the tag `lost`.
   - A tag that hasn't been addressed for 60 s clears its own "registered" flag, so it rejoins by itself.
   - A tag moved to another rail powers up unregistered, so it appears on the new gateway (test 29).

## Robustness rules in the tag firmware
- **Baud fallback:** if nothing valid arrives for 15 s at another speed, the tag goes back to 19,200 baud.
- **Locate light:** it stops by itself after the requested seconds, even if the gateway goes silent (test 26).
- **Unregistered tags:** they answer only DISCOVER, and only in their slot.

## Still to add (later versions)
- **Sleep:** the tag sleeps and wakes on the preamble's falling edges; the CH32V003 needs about 200 µs to wake.
- **Display messages:** LCD segment data and e-paper pictures.
- **Firmware update over the bus.**
