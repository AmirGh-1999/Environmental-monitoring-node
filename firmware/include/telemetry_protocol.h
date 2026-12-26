#ifndef TELEMETRY_PROTOCOL_H
#define TELEMETRY_PROTOCOL_H

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Frame synchronization constants */
#define TELEMETRY_SOF_BYTE1       (0xAAU)
#define TELEMETRY_SOF_BYTE2       (0x55U)
#define TELEMETRY_EOF_BYTE        (0x0AU)

/* Protocol sizing constants */
#define TELEMETRY_PAYLOAD_SIZE    (15U)
#define TELEMETRY_FRAME_SIZE      (20U)
#define TELEMETRY_MSG_ID_PERIODIC (0x01U)

/* Sensor status bitmask flags */
#define SENSOR_STATUS_READY       (1U << 0)
#define SENSOR_STATUS_ERROR       (1U << 1)
#define SENSOR_STATUS_STALE       (1U << 2)

#pragma pack(push, 1)
/**
 * @brief 15-byte telemetry payload representation.
 * Explicitly packed (1-byte alignment) to avoid padding overhead.
 */
typedef struct {
    uint8_t  msg_id;         /* Offset 0: Message ID (0x01) */
    uint16_t sequence_num;   /* Offset 1-2: Rolling sequence counter */
    uint32_t timestamp_ms;   /* Offset 3-6: System uptime in milliseconds */
    int16_t  temperature;    /* Offset 7-8: Scaled temperature (0.01 deg C) */
    uint16_t humidity;       /* Offset 9-10: Scaled humidity (0.01 %RH) */
    uint16_t pressure;       /* Offset 11-12: Scaled pressure (0.1 hPa) */
    uint8_t  sensor_status;  /* Offset 13: Status bitmask */
    uint8_t  reserved;       /* Offset 14: Reserved byte (0x00) */
} telemetry_payload_t;
#pragma pack(pop)

/**
 * @brief Computes CRC-16/CCITT-FALSE over a given buffer.
 * Polynomial: 0x1021, Initial: 0xFFFF
 *
 * @param data Pointer to input byte array.
 * @param length Number of bytes to compute over.
 * @return Computed 16-bit CRC checksum.
 */
uint16_t telemetry_crc16(const uint8_t *data, size_t length);

/**
 * @brief Encodes a telemetry payload into a raw 20-byte wire frame.
 *
 * @param payload Pointer to source telemetry payload struct.
 * @param out_frame Destination buffer (must be at least 20 bytes).
 * @return true on success, false if pointers are NULL.
 */
bool telemetry_serialize(const telemetry_payload_t *payload, uint8_t *out_frame);

#ifdef __cplusplus
}
#endif

#endif /* TELEMETRY_PROTOCOL_H */
