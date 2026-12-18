// GFS-style rotation planner (C++ port of core/gfs.py compute_gfs_plan).
// Decides which archives to keep (KEEP / LATEST / RING) and which to delete.
#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace hgb {

struct GfsFile {
    std::string name;
    std::uint64_t size = 0;
    std::int64_t mtime_ns = 0;
};

struct GfsEntry {
    std::string name;
    std::uint64_t size = 0;
    std::string dt_key;  // YYYYMMDDhhmmss, used for ordering
    std::string tag;     // KEEP | LATEST | RING | DELETE
};

struct GfsPlan {
    std::vector<GfsEntry> entries;  // newest first
};

// Pure planning step: no filesystem access.
GfsPlan plan_gfs(const std::vector<GfsFile>& files, int keep_last, double min_mb, double min_ratio);

// Scan a directory the way core/gfs.py does (hgb_* or *KEEP* archives, regular files only).
bool scan_gfs_dir(const std::string& dir, std::vector<GfsFile>& out, std::string& err);

}  // namespace hgb
