// Archive ledger and archive metadata (C++ port of core/files.py archive helpers).
// Ledger file: <logs_dir>/archive_ledger.jsonl, one JSON object per line.
#pragma once

#include <nlohmann/json.hpp>

#include <cstdint>
#include <ctime>
#include <string>

namespace hgb {

// Local time with UTC offset, like Python datetime.astimezone().isoformat().
// millis < 0 -> seconds precision; otherwise milliseconds.
std::string local_iso(std::time_t t, int millis = -1);

// Metadata dict for an archive file (same keys as core/files.py archive_file_meta).
nlohmann::json archive_meta(const std::string& filepath);

// Append one event; fields override nothing except they are merged after ts/event/pid.
bool append_ledger_event(const std::string& logs_dir, const std::string& event, const nlohmann::json& fields);

// Remove an archive: delete_mode "direct"/"permanent" deletes; anything else moves the
// file into <dir>/.trash_hgm (send2trash is not used). Writes an audit event for archives.
bool remove_archive(const std::string& filepath, const std::string& delete_mode, const std::string& reason,
                    const std::string& logs_dir);

}  // namespace hgb
