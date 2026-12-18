// Native I/O core for HomeGrid Backup (C++ port of rust_core).
// Buffered file copy and streaming CRC32 + SHA-256 verification.
#pragma once

#include <cstddef>
#include <cstdint>
#include <string>

namespace hgb {

constexpr std::size_t kDefaultBufSize = 4u * 1024u * 1024u;
constexpr std::size_t kMinBufSize = 32u * 1024u;
constexpr std::size_t kMaxBufSize = 16u * 1024u * 1024u;

// Clamp a requested buffer size; 0 means the default.
std::size_t normalize_buf_size(std::uint64_t requested);

struct CopyReport {
    std::uint64_t bytes = 0;
    double elapsed_sec = 0.0;
    std::size_t buf_size = 0;
};

struct VerifyReport {
    std::string path;
    std::uint64_t bytes = 0;
    std::string crc32_hex;
    std::string sha256_hex;
    double elapsed_sec = 0.0;
    std::size_t buf_size = 0;
};

// Copy src to dst (dst is created or truncated). Returns false and sets err on failure.
bool copy_file(const std::string& src, const std::string& dst, std::size_t buf_size,
               CopyReport& out, std::string& err);

// Compute CRC32 and SHA-256 of a file in one streaming pass.
bool verify_file(const std::string& path, std::size_t buf_size,
                 VerifyReport& out, std::string& err);

}  // namespace hgb
