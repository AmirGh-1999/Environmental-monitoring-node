# Environmental Monitoring Node (Simulation-Driven Architecture)

[![CI Tests](https://github.com/AmirGh-1999/Environmental-monitoring-node/actions/workflows/c-host-tests.yml/badge.svg)](https://github.com/AmirGh-1999/Environmental-monitoring-node/actions/workflows/c-host-tests.yml)


A robust, simulation-driven embedded telemetry node and gateway architecture targeted for industrial environmental monitoring (temperature, relative humidity, barometric pressure).

---

## 🎯 Verification Status & Evidence
- **Host Unit Tests (C / Firmware Logic):** `PASSED` (Automated via GitHub Actions)
- **Host Unit Tests (Python Gateway):** `PASSED` (11 tests covering parsing, framing, CRC-16 CCITT, stream decoding, and end-to-end pipeline)
- **End-to-End Simulation Pipeline:** `PASSED`
- **Hardware Architecture & Power Budget:** `DOCUMENTED` (`docs/hardware_architecture.md`)
- **Firmware Implementation Target:** STM32 Low-Power MCU + FreeRTOS (Architecture & Protocol Layer)

---

## 🏗️ System Architecture & Data Flow
```text
[ Sensor Node: BME280 Driver ]
│ (Raw Temperature, Humidity, Pressure)
▼
[ FreeRTOS Task: Telemetry Packaging ]
│
▼
[ Protocol Engine: CRC-16 CCITT + Sync Framing (0xAA 0x55) ]
│
│ (20-Byte Structured Byte Stream)
▼
[ Python Gateway: TelemetryStreamDecoder ] (Sync Frame Recovery & Sliding Buffer)
│
▼
[ Python Gateway: TelemetryParser ] (Endianness Unpacking, Range & Status Validation)
│
▼
[ Validated Engineering Units Output ]
---

## ⚡ Power Budget Model
The system is modeled for ultra-low-power duty-cycled telemetry ($T_{cycle} = 10\text{ s}$):
- **Active State:** Sensor read, frame build, transmission $\approx 12\text{ mA}$ for $150\text{ ms}$
- **Deep Sleep State:** Stop/Standby with RTC wakeup $\approx 15\ \mu\text{A}$ for $9850\text{ ms}$
- **Calculated Average Current ($I_{avg}$):** $\approx 243\ \mu\text{A}$
- **Estimated Operating Life:** $> 1$ year on a standard $2500\text{ mAh}$ primary cell.

Detailed breakdown available in [`docs/hardware_architecture.md`](docs/hardware_architecture.md).

---

## 🧪 Automated Testing & CI

All core logic is verified under continuous integration on every commit:
```bash
# Run C host unit tests
gcc -Wall -Wextra -std=c99 firmware/protocol.c tests/test_protocol.c -o test_runner && ./test_runner

# Run Python gateway test suite
python -m unittest discover -s tests -p "test_*.py" -v
