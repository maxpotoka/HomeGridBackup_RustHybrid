// Path and copy helpers (C++ port of core/backup.py _copy_buf_bytes,
// _is_slow_or_cloud_path and _move_to_dest). Windows drive-type probing is not ported:
// is_slow_or_cloud_path() covers the name-based rules on every platform.
#pragma once

#include <cstddef>
#include <string>

namespace hgb {

// Clamp to [32 KiB, 64 MiB]; default 4 MiB for slow paths, 1 MiB otherwise.
std::size_t copy_buf_bytes(int copy_buf_kb, bool slow);

// Network / cloud / removable-looking paths (name-based rules of the Python code).
bool is_slow_or_cloud_path(const std::string& path);

// Rename when possible; otherwise copy to <dst>.part, check size, rename, remove source.
// Up to 3 attempts with the same back-off as Python. Returns false on failure.
bool move_to_dest(const std::string& src, const std::string& dst, std::size_t buf_size);

}  // namespace hgb
