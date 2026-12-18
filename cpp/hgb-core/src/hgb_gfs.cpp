#include "hgb_gfs.h"

#include <algorithm>
#include <cctype>
#include <chrono>
#include <ctime>
#include <filesystem>
#include <regex>
#include <system_error>
#include <unordered_map>

namespace hgb {
namespace {

const std::regex kKeepRe("(^|_)KEEP(_|\\.)");
const std::regex kDateRe("(\\d{4})(\\d{2})(\\d{2})_(\\d{2})(\\d{2})(\\d{2})");

bool ends_with(const std::string& s, const std::string& suffix) {
    return s.size() >= suffix.size() &&
           s.compare(s.size() - suffix.size(), suffix.size(), suffix) == 0;
}

std::string lower(std::string s) {
    std::transform(s.begin(), s.end(), s.begin(),
                   [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return s;
}

// Same as core/files.py parse_backup_dt: filename timestamp first, mtime fallback (local time).
std::string dt_key_for(const std::string& name, std::int64_t mtime_ns) {
    std::smatch m;
    if (std::regex_search(name, m, kDateRe)) {
        return m[1].str() + m[2].str() + m[3].str() + m[4].str() + m[5].str() + m[6].str();
    }
    std::time_t secs = static_cast<std::time_t>(mtime_ns / 1000000000LL);
    std::tm tm_local{};
#if defined(_WIN32)
    localtime_s(&tm_local, &secs);
#else
    localtime_r(&secs, &tm_local);
#endif
    char buf[32];
    std::strftime(buf, sizeof(buf), "%Y%m%d%H%M%S", &tm_local);
    return buf;
}

}  // namespace

GfsPlan plan_gfs(const std::vector<GfsFile>& input, int keep_last, double min_mb, double min_ratio) {
    const int keep_count = std::max(1, keep_last);

    // Python sorts the scan result by name before building entries; keep that order.
    std::vector<GfsFile> files = input;
    std::stable_sort(files.begin(), files.end(),
                     [](const GfsFile& a, const GfsFile& b) { return a.name < b.name; });

    std::vector<GfsEntry> all;
    all.reserve(files.size());
    for (const auto& f : files) {
        GfsEntry e;
        e.name = f.name;
        e.size = f.size;
        e.dt_key = dt_key_for(f.name, f.mtime_ns);
        all.push_back(std::move(e));
    }
    // Newest first; stable so equal timestamps keep name order (matches Python reverse=True).
    std::stable_sort(all.begin(), all.end(),
                     [](const GfsEntry& a, const GfsEntry& b) { return a.dt_key > b.dt_key; });

    std::unordered_map<std::string, std::string> tags;
    for (const auto& e : all) {
        if (std::regex_search(e.name, kKeepRe)) tags[e.name] = "KEEP";
    }

    // Median of the first three non-empty archives, used for the size threshold.
    std::vector<std::uint64_t> last3;
    for (const auto& e : all) {
        if (e.size > 0) {
            last3.push_back(e.size);
            if (last3.size() == 3) break;
        }
    }
    double med_mb = 0.0;
    if (last3.size() >= 3) {
        std::sort(last3.begin(), last3.end());
        med_mb = static_cast<double>(last3[last3.size() / 2]) / 1048576.0;
    }
    const double thr_b = std::max(min_mb, med_mb * min_ratio) * 1048576.0;

    if (!all.empty() && tags.find(all[0].name) == tags.end()) tags[all[0].name] = "LATEST";

    const bool latest_counts =
        !all.empty() && tags.count(all[0].name) && tags[all[0].name] == "LATEST" &&
        (thr_b <= 0 || static_cast<double>(all[0].size) >= thr_b);
    const int keep_slots = std::max(0, keep_count - (latest_counts ? 1 : 0));

    int ring_used = 0;
    for (const auto& e : all) {
        if (ring_used >= keep_slots) break;
        if (tags.count(e.name)) continue;
        if (thr_b <= 0 || static_cast<double>(e.size) >= thr_b) {
            tags[e.name] = "RING";
            ++ring_used;
        }
    }

    GfsPlan plan;
    plan.entries = all;
    for (auto& e : plan.entries) {
        auto it = tags.find(e.name);
        e.tag = (it != tags.end()) ? it->second : "DELETE";
    }
    return plan;
}

bool scan_gfs_dir(const std::string& dir, std::vector<GfsFile>& out, std::string& err) {
    namespace fs = std::filesystem;
    std::error_code ec;
    fs::directory_iterator it(dir, ec);
    if (ec) {
        err = "scan " + dir + ": " + ec.message();
        return false;
    }
    for (const auto& entry : it) {
        const std::string name = entry.path().filename().string();
        if (name.empty() || name[0] == '.') continue;
        const std::string low = lower(name);
        if (!(ends_with(low, ".zip") || ends_with(low, ".tar.zst"))) continue;
        if (!(name.rfind("hgb_", 0) == 0 || name.find("KEEP") != std::string::npos)) continue;
        std::error_code fec;
        if (!entry.is_regular_file(fec) || fec) continue;
        GfsFile f;
        f.name = name;
        f.size = static_cast<std::uint64_t>(entry.file_size(fec));
        if (fec) continue;
        auto ftime = entry.last_write_time(fec);
        if (fec) continue;
        // Convert filesystem clock to nanoseconds since the Unix epoch.
        auto since = ftime.time_since_epoch();
        f.mtime_ns = static_cast<std::int64_t>(
            std::chrono::duration_cast<std::chrono::nanoseconds>(since).count());
        out.push_back(f);
    }
    return true;
}

}  // namespace hgb
