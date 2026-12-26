# Environmental Monitoring Node & Gateway (Simulation-Driven)

A simulation-driven embedded systems portfolio project targeting an industrial environmental monitoring node and local gateway.

> **Project Status:** Active Development (Host-Tested & Emulated Scope)  
> **Target Platform:** STM32F407 (ARM Cortex-M4) + Linux Gateway  
> **Simulation Strategy:** Host-compiled C test harnesses & Renode emulation. No physical hardware manufactured.

---

## 1. System Overview

The system models a distributed monitoring architecture:
- **Sensor Node (Firmware):** Reads environmental metrics (BME280 sensor model), packages measurements into a framed telemetry protocol, and transmits frames via UART.
- **Linux Gateway:** Receives raw UART stream, parses and validates checksums/framing, logs data locally, and publishes metrics to an MQTT broker.
- **Hardware Design (EDA):** Altium Designer 2-layer schematic and PCB design (STM32 MCU, buck regulator, TVS/ESD protection, sensor interface) documented with full DRC and manufacturing output packages.

---

## 2. Evidence & Status Matrix

| Component | Target Artifact | Current Status | Verification Method |
| :--- | :--- | :--- | :--- |
| **Telemetry Protocol** | Frame parser & serializer | In Progress | C test harness (`gcc`, host-run) |
| **Node Firmware** | STM32 FreeRTOS application | Planned | Renode emulation / host stub |
| **Linux Gateway** | Python/C telemetry daemon | Planned | Automated pipeline test |
| **Sensor Interface** | BME280 driver logic | Planned | Simulated fault injection |
| **PCB Design** | 2-layer Altium project | Planned | Altium DRC & Gerber verification |

---

## 3. Engineering Documentation

- [System Requirements Specification](docs/requirements.md)

---

## 4. Verification Policy

This project follows an explicit verification standard:
- `HOST-TESTED`: Validated on development PC using automated unit/integration tests.
- `EMULATED`: Executed in an instruction-accurate virtual platform (Renode).
- `DESIGNED`: Circuit and board layouts validated through DRC and engineering rule checks.
- `PHYSICALLY TESTED`: Not claimed; physical production is out of scope.
