#include "hgb_log.h"

#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <sstream>
#include <system_error>
#include <vector>

namespace hgb {
namespace {

// UTF-8 code points of a string (invalid bytes map to themselves).
std::vector<std::uint32_t> decode(const std::string& s) {
    std::vector<std::uint32_t> out;
    out.reserve(s.size());
    const std::size_t n = s.size();
    for (std::size_t i = 0; i < n;) {
        const unsigned char c = static_cast<unsigned char>(s[i]);
        std::uint32_t cp = c;
        std::size_t len = 1;
        if (c >= 0xF0 && i + 3 < n) {
            cp = ((c & 0x07u) << 18) | ((s[i + 1] & 0x3Fu) << 12) | ((s[i + 2] & 0x3Fu) << 6) | (s[i + 3] & 0x3Fu);
            len = 4;
        } else if (c >= 0xE0 && i + 2 < n) {
            cp = ((c & 0x0Fu) << 12) | ((s[i + 1] & 0x3Fu) << 6) | (s[i + 2] & 0x3Fu);
            len = 3;
        } else if (c >= 0xC0 && i + 1 < n) {
            cp = ((c & 0x1Fu) << 6) | (s[i + 1] & 0x3Fu);
            len = 2;
        }
        out.push_back(cp);
        i += len;
    }
    return out;
}

void append_utf8(std::string& out, std::uint32_t cp) {
    if (cp < 0x80) {
        out.push_back(static_cast<char>(cp));
    } else if (cp < 0x800) {
        out.push_back(static_cast<char>(0xC0 | (cp >> 6)));
        out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
    } else if (cp < 0x10000) {
        out.push_back(static_cast<char>(0xE0 | (cp >> 12)));
        out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
        out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
    } else {
        out.push_back(static_cast<char>(0xF0 | (cp >> 18)));
        out.push_back(static_cast<char>(0x80 | ((cp >> 12) & 0x3F)));
        out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
        out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
    }
}

// Strict UTF-8 validation (Python bytes.decode('utf-8') without errors='ignore').
bool valid_utf8(const std::string& s) {
    const std::size_t n = s.size();
    for (std::size_t i = 0; i < n;) {
        const unsigned char c = static_cast<unsigned char>(s[i]);
        std::size_t len;
        std::uint32_t min;
        if (c < 0x80) { i += 1; continue; }
        if (c >= 0xC2 && c <= 0xDF) { len = 2; min = 0x80; }
        else if (c >= 0xE0 && c <= 0xEF) { len = 3; min = 0x800; }
        else if (c >= 0xF0 && c <= 0xF4) { len = 4; min = 0x10000; }
        else return false;
        if (i + len > n) return false;
        std::uint32_t cp = c & (len == 2 ? 0x1Fu : len == 3 ? 0x0Fu : 0x07u);
        for (std::size_t k = 1; k < len; ++k) {
            const unsigned char cc = static_cast<unsigned char>(s[i + k]);
            if ((cc & 0xC0) != 0x80) return false;
            cp = (cp << 6) | (cc & 0x3Fu);
        }
        if (cp < min || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) return false;
        i += len;
    }
    return true;
}

// Python str.splitlines() separators for the characters that can appear here.
std::vector<std::string> splitlines(const std::string& text) {
    std::vector<std::string> lines;
    std::string cur;
    const auto cps = decode(text);
    auto flush = [&]() { lines.push_back(cur); cur.clear(); };
    for (std::size_t i = 0; i < cps.size(); ++i) {
        const std::uint32_t c = cps[i];
        if (c == '\r') {
            flush();
            if (i + 1 < cps.size() && cps[i + 1] == '\n') ++i;
        } else if (c == '\n' || c == 0x0B || c == 0x0C || c == 0x1C || c == 0x1D || c == 0x1E ||
                   c == 0x85 || c == 0x2028 || c == 0x2029) {
            flush();
        } else {
            append_utf8(cur, c);
        }
    }
    if (!cur.empty()) lines.push_back(cur);
    return lines;
}

// Python: re.match(r'^\[[^\]\r\n]{1,40}\]', line)
bool has_log_prefix(const std::string& line) {
    const auto cps = decode(line);
    if (cps.empty() || cps[0] != '[') return false;
    std::size_t i = 1;
    while (i < cps.size() && cps[i] != ']' && cps[i] != '\r' && cps[i] != '\n') ++i;
    const std::size_t len = i - 1;
    return len >= 1 && len <= 40 && i < cps.size() && cps[i] == ']';
}

}  // namespace

std::string clean_log_text(const std::string& text, std::size_t max_len) {
    std::string kept;
    for (std::uint32_t cp : decode(text)) {
        if (cp == 0) continue;
        if (cp == '\n' || cp == '\t' || (cp >= 32 && cp < 127) || cp >= 160) append_utf8(kept, cp);
    }
    if (max_len == 0) return kept;
    const auto cps = decode(kept);
    if (cps.size() <= max_len) return kept;
    // Python: '\n'.join(line[:max_len] for line in text.split('\n'))
    std::string out;
    std::size_t col = 0;
    for (std::uint32_t cp : cps) {
        if (cp == '\n') {
            out.push_back('\n');
            col = 0;
        } else if (col < max_len) {
            append_utf8(out, cp);
            ++col;
        }
    }
    return out;
}

std::string sanitize_log_text(const std::string& raw, bool require_prefix) {
    // Python decodes with errors='ignore': drop invalid sequences first.
    std::string decoded;
    for (std::size_t i = 0; i < raw.size();) {
        std::size_t best = 0;
        for (std::size_t len = 1; len <= 4 && i + len <= raw.size(); ++len) {
            if (valid_utf8(raw.substr(i, len)) && (static_cast<unsigned char>(raw[i]) < 0x80 || len > 1)) {
                best = len;
                break;
            }
        }
        if (best == 0) {
            ++i;
            continue;
        }
        decoded.append(raw, i, best);
        i += best;
    }

    std::string out;
    bool first = true;
    for (std::string line : splitlines(decoded)) {
        std::string no_nul;
        for (char ch : line)
            if (ch != '\0') no_nul.push_back(ch);
        if (no_nul.empty()) continue;
        if (require_prefix && !has_log_prefix(no_nul)) continue;
        std::string cleaned = clean_log_text(no_nul);
        if (cleaned.empty()) continue;
        if (!first) out.push_back('\n');
        out += cleaned;
        first = false;
    }
    return out;
}

bool read_log_tail(const std::string& path, std::size_t limit, std::string& out, std::string& err) {
    std::ifstream in(path, std::ios::binary);
    if (!in) {
        err = "open " + path;
        return false;
    }
    in.seekg(0, std::ios::end);
    const std::streamoff size = in.tellg();
    const std::streamoff start = std::max<std::streamoff>(0, size - static_cast<std::streamoff>(limit));
    in.seekg(start);
    std::string data((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    if (start > 0) {
        const auto nl = data.find('\n');
        data = nl == std::string::npos ? std::string() : data.substr(nl + 1);
    }
    out = data;
    return true;
}

std::string fit_log_lines(const std::string& text_with_newlines, std::size_t max_bytes) {
    // Python: fit_log_lines(lines) where lines = text.splitlines()
    std::vector<std::string> lines = splitlines(text_with_newlines);
    std::vector<std::string> kept;
    std::size_t used = 0;
    for (auto it = lines.rbegin(); it != lines.rend(); ++it) {
        const std::size_t need = it->size() + 1;
        if (used + need > max_bytes) break;
        kept.push_back(*it);
        used += need;
    }
    std::string out;
    for (auto it = kept.rbegin(); it != kept.rend(); ++it) {
        if (it != kept.rbegin()) out.push_back('\n');
        out += *it;
    }
    if (!kept.empty()) out.push_back('\n');
    return out;
}

bool log_looks_corrupt(const std::string& raw) {
    if (raw.find('\0') != std::string::npos) return true;
    if (!valid_utf8(raw)) return true;
    // Python: decode('utf-8','ignore').lstrip('\ufeff\r\n\t ')
    // Python: lstrip('\ufeff\r\n\t ') - any mix of these, from the start.
    const std::string bom = "\xEF\xBB\xBF";
    std::size_t start = 0;
    for (;;) {
        if (raw.compare(start, 3, bom) == 0) {
            start += 3;
        } else if (start < raw.size() &&
                   (raw[start] == '\r' || raw[start] == '\n' || raw[start] == '\t' || raw[start] == ' ')) {
            ++start;
        } else {
            break;
        }
    }
    if (start >= raw.size()) return false;
    const auto cps = decode(raw.substr(start));
    for (std::size_t i = 0; i < cps.size() && i < 200; ++i) {
        const std::uint32_t c = cps[i];
        if (c < 32 && c != '\r' && c != '\n' && c != '\t') return true;
    }
    return cps[0] != '[';
}

bool trim_log_file(const std::string& path, std::string& err) {
    namespace fs = std::filesystem;
    std::string tail;
    if (!read_log_tail(path, kLogTailRead, tail, err)) return false;
    const std::string body = fit_log_lines(sanitize_log_text(tail), kLogMaxBytes);
    const std::string tmp = path + ".tmp";
    {
        std::ofstream out(tmp, std::ios::binary | std::ios::trunc);
        if (!out) {
            err = "open " + tmp;
            return false;
        }
        out << body;
        if (!out) {
            err = "write " + tmp;
            return false;
        }
    }
    std::error_code ec;
    fs::rename(tmp, path, ec);
    if (ec) {
        fs::remove(tmp, ec);
        err = "rename " + tmp;
        return false;
    }
    return true;
}

bool write_file_log(const std::string& dir, const std::string& text, const std::string& timestamp,
                    std::string& err) {
    namespace fs = std::filesystem;
    std::error_code ec;
    fs::create_directories(dir, ec);
    if (ec) {
        err = "mkdir " + dir;
        return false;
    }
    const std::string path = (fs::path(dir) / "backup.log").string();
    const std::string line = "[" + timestamp + "] " + clean_log_text(text) + "\n";
    {
        std::ofstream out(path, std::ios::binary | std::ios::app);
        if (!out) {
            err = "open " + path;
            return false;
        }
        out << line;
        if (!out) {
            err = "write " + path;
            return false;
        }
    }
    const auto size = fs::file_size(path, ec);
    if (!ec && size > kLogMaxBytes) return trim_log_file(path, err);
    return true;
}

}  // namespace hgb
