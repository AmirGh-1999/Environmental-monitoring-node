# Requirements — Version 0.1

## Scope
This is a simulation-driven engineering portfolio project,
not a certified industrial monitoring product.

## Functional requirements
R1. Produce one measurement event approximately every second.
R2. Each event includes a sequence number, MCU uptime,
    sensor status, and available measurements.
R3. The gateway rejects malformed records and logs the reason.
R4. A missing or failed sensor reading is marked as an error;
    the previous valid reading must not be presented as new data.
R5. Valid received events are logged locally and published to
    a local MQTT broker.

## Validation plan
T1. Run the protocol parser against valid and malformed records.
T2. Check sequence numbers and identify missing or duplicate records.
T3. Inject a simulated sensor failure and inspect the gateway output.
T4. Demonstrate local MQTT publication and subscription.
T5. Save the firmware emulator log and document its limitations.
T6. Save schematic and PCB rule-check reports when design is complete.

## Out of scope
- Physical manufacture and bring-up
- Industrial certification or 24 V field-input qualification
- Claims of hard real-time performance on physical hardware

## Open technical question
Confirm whether the chosen STM32/BME280 sensor-bus configuration
works in the selected emulator. If not, retain the host-tested
sensor-driver interface and clearly label sensor data as simulated.
