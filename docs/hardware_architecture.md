# Hardware Architecture and Power Analysis

Project: Simulation-Driven Environmental Monitoring Node
Status: DESIGNED (Host and Analytical Validation)
Target Microcontroller: STM32L432KC (ARM Cortex-M4, Ultra-low-power)
Primary Sensor: Bosch Sensortec BME280 (Temperature, Humidity, Pressure via I2C)

============================================================
1. System Power Domains and Regulation
============================================================

Industrial 24V DC Input (9V to 36V Tolerant)
    |
    v
Step-Down Buck Regulator (e.g., LMR14006 / LM2596-3.3)
    |
    +---> VDD (3.3V Logic Rail)
             |
             +---> MCU: STM32L432KC (Core, I2C1, USART2)
             +---> Sensor: BME280 (VDD and VDDIO)
             +---> Transceiver: UART-to-RS485 / USB-UART

============================================================
2. Power Consumption Modeling (at 3.3V)
============================================================

State Breakdown:
- Run / Sampling: 11.2 mA for 15 ms (MCU active at 80 MHz, BME280 forced mode)
- Telemetry TX:   14.5 mA for 5 ms (MCU active, UART TX at 115200 baud)
- Stop 2 (Sleep): 2.1 uA for 980 ms (MCU Stop 2 mode, RTC running, sensor sleep)

Duty-Cycle Calculation (Period = 1.0 second):
- Run Energy:   11.2 mA * 0.015 s = 0.1680 mA*s
- TX Energy:    14.5 mA * 0.005 s = 0.0725 mA*s
- Sleep Energy: 0.0021 mA * 0.980 s = 0.00206 mA*s

Total Charge per cycle: 0.24256 mA*s
Average Current (I_avg): ~243 uA (0.243 mA)
Average Power (P_avg):   3.3V * 0.243 mA = ~0.80 mW

============================================================
3. Pin Mapping and Interfaces
============================================================

- PB6:  I2C1_SCL  -> BME280 SCL (Sensor Clock, 4.7k pull-up to 3.3V)
- PB7:  I2C1_SDA  -> BME280 SDA (Sensor Data, 4.7k pull-up to 3.3V)
- PA2:  USART2_TX -> Serial Telemetry TX to Gateway (115200 baud, 8N1)
- PA15: USART2_RX -> Serial Command RX (Optional)
- PH3:  BOOT0     -> 10k pull-down to GND
- NRST: RESET     -> 100nF capacitor to GND + tactile button
