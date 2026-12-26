#include "telemetry_protocol.h"

uint16_t telemetry_crc16(const uint8_t *data, size_t length)
{
    uint16_t crc = 0xFFFFU;

    if (data == NULL) {
        return 0U;
    }

    for (size_t i = 0; i < length; ++i) {
        crc ^= (uint16_t)((uint16_t)data[i] << 8U);
        for (uint8_t bit = 0; bit < 8U; ++bit) {
            if ((crc & 0x8000U) != 0U) {
                crc = (uint16_t)((crc << 1U) ^ 0x1021U);
            } else {
                crc = (uint16_t)(crc << 1U);
            }
        }
    }

    return crc;
}

bool telemetry_serialize(const telemetry_payload_t *payload, uint8_t *out_frame)
{
    if ((payload == NULL) || (out_frame == NULL)) {
        return false;
    }

    /* Preamble / Start of Frame */
    out_frame[0] = TELEMETRY_SOF_BYTE1;
    out_frame[1] = TELEMETRY_SOF_BYTE2;

    /* Payload serialization (explicit little-endian packing) */
    out_frame[2] = payload->msg_id;

    out_frame[3] = (uint8_t)(payload->sequence_num & 0xFFU);
    out_frame[4] = (uint8_t)((payload->sequence_num >> 8U) & 0xFFU);

    out_frame[5] = (uint8_t)(payload->timestamp_ms & 0xFFU);
    out_frame[6] = (uint8_t)((payload->timestamp_ms >> 8U) & 0xFFU);
    out_frame[7] = (uint8_t)((payload->timestamp_ms >> 16U) & 0xFFU);
    out_frame[8] = (uint8_t)((payload->timestamp_ms >> 24U) & 0xFFU);

    out_frame[9]  = (uint8_t)((uint16_t)payload->temperature & 0xFFU);
    out_frame[10] = (uint8_t)(((uint16_t)payload->temperature >> 8U) & 0xFFU);

    out_frame[11] = (uint8_t)(payload->humidity & 0xFFU);
    out_frame[12] = (uint8_t)((payload->humidity >> 8U) & 0xFFU);

    out_frame[13] = (uint8_t)(payload->pressure & 0xFFU);
    out_frame[14] = (uint8_t)((payload->pressure >> 8U) & 0xFFU);

    out_frame[15] = payload->sensor_status;
    out_frame[16] = payload->reserved;

    /* Calculate CRC-16 strictly over the 15 payload bytes (index 2 to 16) */
    uint16_t crc = telemetry_crc16(&out_frame[2], TELEMETRY_PAYLOAD_SIZE);

    /* Little-endian CRC insertion */
    out_frame[17] = (uint8_t)(crc & 0xFFU);
    out_frame[18] = (uint8_t)((crc >> 8U) & 0xFFU);

    /* End of Frame marker */
    out_frame[19] = TELEMETRY_EOF_BYTE;

    return true;
}
