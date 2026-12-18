#include "hgb_core.h"

#include <zlib.h>
#include <openssl/evp.h>

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <fstream>
#include <memory>
#include <vector>

namespace hgb {
namespace {

std::string hex_lower(const unsigned char* data, std::size_t len) {
    static const char kHex[] = "0123456789abcdef";
    std::string out;
    out.reserve(len * 2);
    for (std::size_t i = 0; i < len; ++i) {
        out.push_back(kHex[data[i] >> 4]);
        out.push_back(kHex[data[i] & 0x0f]);
    }
    return out;
}

struct EvpCtxDeleter {
    void operator()(EVP_MD_CTX* ctx) const { EVP_MD_CTX_free(ctx); }
};
using EvpCtx = std::unique_ptr<EVP_MD_CTX, EvpCtxDeleter>;

}  // namespace

std::size_t normalize_buf_size(std::uint64_t requested) {
    if (requested == 0) return kDefaultBufSize;
    const std::uint64_t lo = kMinBufSize, hi = kMaxBufSize;
    return static_cast<std::size_t>(std::min(std::max(requested, lo), hi));
}

bool copy_file(const std::string& src, const std::string& dst, std::size_t buf_size,
               CopyReport& out, std::string& err) {
    buf_size = normalize_buf_size(buf_size);
    const auto started = std::chrono::steady_clock::now();

    std::ifstream in(src, std::ios::binary);
    if (!in) {
        err = "open src " + src;
        return false;
    }
    std::ofstream of(dst, std::ios::binary | std::ios::trunc);
    if (!of) {
        err = "create dst " + dst;
        return false;
    }

    std::vector<char> buf(buf_size);
    std::uint64_t total = 0;
    while (in) {
        in.read(buf.data(), static_cast<std::streamsize>(buf.size()));
        const std::streamsize n = in.gcount();
        if (n > 0) {
            of.write(buf.data(), n);
            if (!of) {
                err = "write dst " + dst;
                return false;
            }
            total += static_cast<std::uint64_t>(n);
        }
    }
    if (in.bad()) {
        err = "read src " + src;
        return false;
    }
    of.flush();
    if (!of) {
        err = "flush dst " + dst;
        return false;
    }

    out.bytes = total;
    out.buf_size = buf_size;
    out.elapsed_sec =
        std::chrono::duration<double>(std::chrono::steady_clock::now() - started).count();
    return true;
}

bool verify_file(const std::string& path, std::size_t buf_size,
                 VerifyReport& out, std::string& err) {
    buf_size = normalize_buf_size(buf_size);
    const auto started = std::chrono::steady_clock::now();

    std::FILE* f = std::fopen(path.c_str(), "rb");
    if (!f) {
        err = "open " + path;
        return false;
    }

    EvpCtx sha(EVP_MD_CTX_new());
    if (!sha || EVP_DigestInit_ex(sha.get(), EVP_sha256(), nullptr) != 1) {
        std::fclose(f);
        err = "sha256 init";
        return false;
    }

    std::vector<unsigned char> buf(buf_size);
    uLong crc = crc32(0L, Z_NULL, 0);
    std::uint64_t total = 0;
    for (;;) {
        const std::size_t n = std::fread(buf.data(), 1, buf.size(), f);
        if (n > 0) {
            crc = crc32(crc, buf.data(), static_cast<uInt>(n));
            EVP_DigestUpdate(sha.get(), buf.data(), n);
            total += n;
        }
        if (n < buf.size()) {
            if (std::ferror(f)) {
                std::fclose(f);
                err = "read " + path;
                return false;
            }
            break;
        }
    }
    std::fclose(f);

    unsigned char digest[EVP_MAX_MD_SIZE];
    unsigned int digest_len = 0;
    if (EVP_DigestFinal_ex(sha.get(), digest, &digest_len) != 1) {
        err = "sha256 final";
        return false;
    }

    unsigned char crc_bytes[4] = {
        static_cast<unsigned char>(crc >> 24), static_cast<unsigned char>(crc >> 16),
        static_cast<unsigned char>(crc >> 8), static_cast<unsigned char>(crc)};

    out.path = path;
    out.bytes = total;
    out.crc32_hex = hex_lower(crc_bytes, 4);
    out.sha256_hex = hex_lower(digest, digest_len);
    out.buf_size = buf_size;
    out.elapsed_sec =
        std::chrono::duration<double>(std::chrono::steady_clock::now() - started).count();
    return true;
}

}  // namespace hgb
