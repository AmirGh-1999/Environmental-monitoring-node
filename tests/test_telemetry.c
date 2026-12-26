#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <assert.h>
#include <string.h>
#include "../firmware/include/telemetry_protocol.h"

static void test_crc_known_vector(void)
{
    /* Known standard test vector for CRC-16/CCITT-FALSE on "123456789" */
    const uint8_t test_vector[] = "123456789";
    uint16_t crc = telemetry_crc16(test_vector, 9);
    assert(crc == 0x29B1);
    printf("[PASS] CRC-16/CCITT-FALSE vector verified (0x29B1).\n");
}

static void test_serialization_structure(void)
{
    telemetry_payload_t payload = {
        .msg_id = TELEMETRY_MSG_ID_PERIODIC,
        .sequence_num = 1,
        .timestamp_ms = 1000,
        .temperature = 2500,   /* 25.00 deg C */
        .humidity = 5000,      /* 50.00 %RH */
        .pressure = 10132,     /* 1013.2 hPa */
        .sensor_status = SENSOR_STATUS_READY,
        .reserved = 0x00
    };

    uint8_t frame[TELEMETRY_FRAME_SIZE];
    bool ok = telemetry_serialize(&payload, frame);
    assert(ok == true);

    /* Framing checks */
    assert(frame[0] == 0xAA);
    assert(frame[1] == 0x55);
    assert(frame[19] == 0x0A);

    /* Payload check */
    assert(frame[2] == 0x01);
    assert(frame[3] == 0x01 && frame[4] == 0x00); /* sequence 1 (little-endian) */

    /* Verify CRC integrity over payload (offset 2..16) */
    uint16_t computed_crc = telemetry_crc16(&frame[2], TELEMETRY_PAYLOAD_SIZE);
    uint16_t packed_crc = (uint16_t)frame[17] | ((uint16_t)frame[18] << 8);
    assert(computed_crc == packed_crc);

    printf("[PASS] Frame serialization and CRC embedding verified.\n");
}

int main(void)
{
    printf("Running Host Unit Tests for Telemetry Protocol...\n");
    test_crc_known_vector();
    test_serialization_structure();
    printf("All host tests passed successfully!\n");
    return 0;
}
