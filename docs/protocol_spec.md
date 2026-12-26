# Binary Telemetry Protocol Specification — Version 0.1

## 1. Overview
This document specifies the framing, packet structure, and validation rules used for UART communication between the simulated STM32 sensor node and the Linux gateway daemon.

Byte ordering is **Little-Endian** for all multi-byte integers.

---

## 2. Packet Framing

Each frame has a fixed length of 20 bytes. The fields are transmitted in this order:

| Byte index | Field | Length | Value / description |
| :---: | :--- | :---: | :--- |
| 0 | SOF byte 1 | 1 byte | `0xAA` |
| 1 | SOF byte 2 | 1 byte | `0x55` |
| 2–16 | Payload | 15 bytes | Telemetry data, defined in Section 3 |
| 17–18 | CRC-16/CCITT-FALSE | 2 bytes | CRC over payload bytes 2–16; low byte first |
| 19 | EOF | 1 byte | `0x0A` (`\n`) |

**Total frame length: 20 bytes.**

All multi-byte integers are little-endian. The CRC uses polynomial `0x1021` and initial value `0xFFFF`.

## 3. Payload Structure (15 Bytes)

| Byte Index | Field Name | Data Type | Scaling / Unit | Description |
| :---: | :--- | :--- | :--- | :--- |
| `2` | `msg_id` | `uint8_t` | `0x01` | Message type (0x01 = Periodic Telemetry) |
| `3-4` | `sequence_num` | `uint16_t` | `0 - 65535` | Monotonically incrementing packet counter |
| `5-8` | `timestamp_ms` | `uint32_t` | Milliseconds | MCU uptime since boot |
| `9-10` | `temperature` | `int16_t` | `0.01 °C` | Signed scaled integer (`2534` = 25.34 °C) |
| `11-12` | `humidity` | `uint16_t` | `0.01 %RH` | Unsigned scaled integer (`4520` = 45.20 %RH) |
| `13-14` | `pressure` | `uint16_t` | `0.1 hPa` | Scaled integer (`10132` = 1013.2 hPa) |
| `15` | `sensor_status` | `uint8_t` | Bitmask | Bit 0: Ready, Bit 1: Error, Bit 2: Stale |
| `16` | `reserved` | `uint8_t` | `0x00` | Reserved for alignment / future use |

---

## 4. Parser Validation Rules (Linux Gateway)

1. **Framing Sync:** The parser scans incoming bytes sequentially until it matches the 2-byte preamble `0xAA 0x55`.
2. **Frame Boundary:** The parser verifies that the 20th byte (index 19) is `0x0A`. If not, frame is discarded as out-of-sync.
3. **CRC Verification:** The gateway calculates CRC-16 over the 15 payload bytes (index 2 through 16). If the calculated value does not match the received CRC at index 17–18, the frame is rejected and a checksum error is logged.
4. **Sequence Discontinuity:** The gateway compares `sequence_num` against the previous valid frame to log packet loss or duplicates.
5. **Sensor Health Flag:** If `sensor_status` has Bit 1 set (Error), the gateway logs a hardware fault and does not propagate invalid readings to the MQTT network.
