// Local-disk parts of the backup engine (C++ port of core/backup.py helpers that
// do not talk to the network): archive format order, archive size sanity check,
// destination rotation plan, and the destination lock file.
#pragma once

#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace hgb {

// Format order used by _archive_fmt + _prepare_export. pref: "zip" | "tar.zst" | "auto".
std::vector<std::string> archive_format_order(const std::string& pref, const std::string& cached);

struct DirEntry {
    std::string name;
    std::string path;
    std::uint64_t size = 0;
    std::int64_t mtime_ns = 0;
    double mtime = 0.0;  // seconds, for the size check
    bool is_file = true;
};

// True when the new archive is NOT suspiciously small (rotation may run).
// Mirrors _check_archive_size (returns False to skip rotation).
bool archive_size_ok(const std::string& new_name, std::uint64_t size_bytes, double abs_mb,
                     double min_ratio, const std::vector<DirEntry>& dir_entries);

struct RotationLimits {
    std::uint64_t max_count = 0;  // 0 = off
    std::uint64_t max_bytes = 0;  // 0 = off
    bool fit_free_space = true;
    std::uint64_t free_bytes = 0;  // free space on the destination right now
};

// Which archives to delete, oldest first (mirrors _rotate_dest_dir). Freed space is
// assumed to be returned by each deletion. Sibling .sha256 files are not listed.
std::vector<std::string> rotation_plan(const std::vector<DirEntry>& entries,
                                       const std::string& keep_path, const RotationLimits& lim);

// Destination lock file. Returns the lock path on success, "" when no writable place
// exists, or sets busy_pid when another live backup holds the folder.
std::string acquire_dest_lock(const std::string& dest_dir, int& busy_pid, const std::string& tmp_dir = "");
void release_dest_lock(const std::string& lock_path);
bool pid_alive(long pid);

}  // namespace hgb
