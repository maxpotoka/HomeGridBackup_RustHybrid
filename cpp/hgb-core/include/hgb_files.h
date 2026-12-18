// File helpers (C++ port of the pure parts of core/files.py).
#pragma once

#include <cstdint>
#include <string>

namespace hgb {

// Parse the YYYYMMDD_HHMMSS timestamp from an archive name; fall back to the
// file's modification time (local time) like core/files.py parse_backup_dt.
// Returns the timestamp as "YYYY-MM-DD HH:MM:SS" and sets from_name.
std::string parse_backup_dt(const std::string& filename, std::int64_t mtime_ns, bool& from_name);

// Archive name stamp for a given local timestamp: YYYYMMDD_HHMMSS.
std::string format_backup_dt(int year, int month, int day, int hour, int minute, int second);

// Human-readable duration, same wording as core/files.py format_duration.
std::string format_duration(double sec, const std::string& lang);

// Localised phase label, same mapping as core/files.py pretty_phase.
std::string pretty_phase(const std::string& phase);

}  // namespace hgb
