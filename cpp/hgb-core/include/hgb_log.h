// Log file helpers (C++ port of the synchronous log part of core/config.py).
// The background mirror thread is not ported (file-cloud mirrors are removed).
#pragma once

#include <cstddef>
#include <cstdint>
#include <string>

namespace hgb {

constexpr std::size_t kLogMaxBytes = 100 * 1024;
constexpr std::size_t kLogLineMax = 4000;
constexpr std::size_t kLogTailRead = kLogMaxBytes * 3;

// Keep printable text (and \n, \t), drop NUL and control chars, cap each line.
std::string clean_log_text(const std::string& text, std::size_t max_len = kLogLineMax);

// Keep only lines that start with "[...]" prefixes; returns lines joined by '\n'.
std::string sanitize_log_text(const std::string& raw, bool require_prefix = true);

// Return the last `limit` bytes of a file, starting after the first newline if cut.
bool read_log_tail(const std::string& path, std::size_t limit, std::string& out, std::string& err);

// Keep the newest lines that fit into max_bytes (each line counts with its '\n').
std::string fit_log_lines(const std::string& text_with_newlines, std::size_t max_bytes = kLogMaxBytes);

// True when the raw log bytes look damaged (NUL, invalid UTF-8, or not starting with '[').
bool log_looks_corrupt(const std::string& raw);

// Rewrite a log file in place, keeping its newest sanitised lines within the size limit.
bool trim_log_file(const std::string& path, std::string& err);

// Append one timestamped line to <dir>/backup.log, trimming the file if it grew too big.
bool write_file_log(const std::string& dir, const std::string& text, const std::string& timestamp,
                    std::string& err);

}  // namespace hgb
