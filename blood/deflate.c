#include <stdint.h>
#include <zlib.h>

// Blood's deflate_level always sets BFINAL. For a streamed entry, end each
// independent chunk on a byte boundary without terminating the DEFLATE stream.
// No zlib state or borrowed buffer survives this call.
uint64_t zwi_deflate_block(const uint8_t *src, size_t len, uint8_t *dst,
                           size_t capacity, uint8_t level, uint8_t last) {
    z_stream stream = {0};
    if (len > UINT32_MAX || capacity > UINT32_MAX ||
        deflateInit2(&stream, level, Z_DEFLATED, -MAX_WBITS, 8, Z_DEFAULT_STRATEGY) != Z_OK)
        return 0;
    stream.next_in = (Bytef *)src;
    stream.avail_in = (uInt)len;
    stream.next_out = dst;
    stream.avail_out = (uInt)capacity;
    int rc = deflate(&stream, last ? Z_FINISH : Z_SYNC_FLUSH);
    int complete = rc == (last ? Z_STREAM_END : Z_OK) && !stream.avail_in && stream.avail_out;
    uint64_t written = stream.total_out;
    // Non-final blocks deliberately discard their dictionary after flushing.
    deflateEnd(&stream);
    return complete ? written : 0;
}
