#include "hgb_backup_local.h"

#include <nlohmann/json.hpp>

#include <algorithm>
#include <cctype>
#include <chrono>
#include <cstdint>
#include <iterator>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <system_error>

#include <openssl/evp.h>
#include <signal.h>
#include <sys/stat.h>
#include <unistd.h>

namespace hgb {
namespace {

constexpr std::uint64_t kMiB = 1024ull * 1024ull;
constexpr std::uint64_t kMinFreeBytes = 64ull * 1024ull * 1024ull;  // 64 MiB, as in Python
constexpr double kLockMaxAgeSec = 14400.0;                           // 4 h, as in Python

bool is_archive_name(const std::string& name) {
    std::string low;
    for (char c : name) low.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
    auto ends = [&](const char* suf) {
        const std::string s(suf);
        return low.size() >= s.size() && low.compare(low.size() - s.size(), s.size(), s) == 0;
    };
    return ends(".zip") || ends(".tar.zst");
}

std::string upper(std::string s) {
    for (auto& c : s) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
    return s;
}

std::string md5_hex12(const std::string& s) {
    unsigned char md[EVP_MAX_MD_SIZE];
    unsigned int len = 0;
    EVP_MD_CTX* ctx = EVP_MD_CTX_new();
    EVP_DigestInit_ex(ctx, EVP_md5(), nullptr);
    EVP_DigestUpdate(ctx, s.data(), s.size());
    EVP_DigestFinal_ex(ctx, md, &len);
    EVP_MD_CTX_free(ctx);
    char hex[3];
    std::string out;
    for (unsigned int i = 0; i < len && out.size() < 12; ++i) {
        std::snprintf(hex, sizeof hex, "%02x", md[i]);
        out += hex;
    }
    return out.substr(0, 12);
}

double now_epoch() {
    using namespace std::chrono;
    return duration<double>(system_clock::now().time_since_epoch()).count();
}

// Python: json.loads(...) -> {'pid': int, 'ts': float}; returns (pid, ts) or nullopt.
bool read_lock(const std::string& path, long& pid, double& ts) {
    std::ifstream in(path, std::ios::binary);
    if (!in) return false;
    std::string body((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    auto j = nlohmann::json::parse(body.empty() ? "{}" : body, nullptr, false);
    if (j.is_discarded() || !j.is_object()) return false;
    pid = j.contains("pid") && j["pid"].is_number() ? j["pid"].get<long>() : 0;
    ts = j.contains("ts") && j["ts"].is_number() ? j["ts"].get<double>() : 0.0;
    return true;
}

bool write_lock(const std::string& path) {
    std::ofstream out(path, std::ios::binary | std::ios::trunc);
    if (!out) return false;
    out << nlohmann::json({{"pid", static_cast<long>(::getpid())}, {"ts", now_epoch()}}).dump();
    return static_cast<bool>(out);
}

}  // namespace

std::vector<std::string> archive_format_order(const std::string& pref_in, const std::string& cached) {
    std::string pref = pref_in;
    std::transform(pref.begin(), pref.end(), pref.begin(), [](unsigned char c) { return std::tolower(c); });
    std::string first;
    if (cached == "zip" || cached == "tar.zst") first = cached;
    else first = (pref == "zip") ? "zip" : "tar.zst";
    std::vector<std::string> order{first};
    if (pref == "auto")
        for (const char* f : {"tar.zst", "zip"})
            if (std::string(f) != first) order.push_back(f);
    return order;
}

bool archive_size_ok(const std::string& new_name, std::uint64_t size_bytes, double abs_mb,
                     double min_ratio, const std::vector<DirEntry>& dir_entries) {
    if (min_ratio <= 0 && abs_mb <= 0) return true;
    std::vector<std::pair<double, std::uint64_t>> items;
    for (const auto& e : dir_entries) {
        std::string low;
        for (char c : e.name) low.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
        if (low.size() >= 5 && low.compare(low.size() - 5, 5, ".part") == 0) continue;
        if (!is_archive_name(e.name)) continue;
        if (e.name == new_name) continue;
        items.emplace_back(e.mtime, e.size);
    }
    std::sort(items.begin(), items.end());
    std::vector<std::uint64_t> sizes;
    for (std::size_t i = items.size() >= 3 ? items.size() - 3 : 0; i < items.size(); ++i) sizes.push_back(items[i].second);
    if (sizes.size() < 3) return true;
    std::vector<std::uint64_t> sorted = sizes;
    std::sort(sorted.begin(), sorted.end());
    const double median = static_cast<double>(sorted[sorted.size() / 2]);
    const double thr = std::max(abs_mb * static_cast<double>(kMiB), median > 0 ? median * min_ratio : 0.0);
    if (thr > 0 && static_cast<double>(size_bytes) < thr) return false;
    return true;
}

std::vector<std::string> rotation_plan(const std::vector<DirEntry>& entries, const std::string& keep_path,
                                       const RotationLimits& lim) {
    if (!(lim.max_count || lim.max_bytes || lim.fit_free_space)) return {};
    std::uint64_t cnt = 0, tot = 0;
    std::vector<const DirEntry*> cands;
    for (const auto& e : entries) {
        if (e.name.empty() || e.name[0] == '.' || !is_archive_name(e.name) || !e.is_file) continue;
        ++cnt;
        tot += e.size;
        if (e.path != keep_path && upper(e.name).find("_KEEP_") == std::string::npos) cands.push_back(&e);
    }
    // Python sorts tuples (mtime_ns, path, size).
    std::sort(cands.begin(), cands.end(), [](const DirEntry* a, const DirEntry* b) {
        if (a->mtime_ns != b->mtime_ns) return a->mtime_ns < b->mtime_ns;
        if (a->path != b->path) return a->path < b->path;
        return a->size < b->size;
    });
    std::vector<std::string> out;
    std::uint64_t free = lim.free_bytes;
    for (const DirEntry* c : cands) {
        const bool over = (lim.max_count && cnt > lim.max_count) || (lim.max_bytes && tot > lim.max_bytes) ||
                          (lim.fit_free_space && free < kMinFreeBytes);
        if (!over) break;
        out.push_back(c->path);
        --cnt;
        tot -= c->size;
        free += c->size;
    }
    return out;
}

bool pid_alive(long pid) {
    if (pid <= 0) return false;
    return ::kill(static_cast<pid_t>(pid), 0) == 0;
}

std::string acquire_dest_lock(const std::string& dest_dir, int& busy_pid, const std::string& tmp_dir) {
    namespace fs = std::filesystem;
    busy_pid = 0;
    std::error_code ec;
    fs::create_directories(dest_dir, ec);
    const std::string key = fs::absolute(dest_dir).lexically_normal().string();
    const std::string tmp = tmp_dir.empty() ? fs::temp_directory_path(ec).string() : tmp_dir;
    const std::string candidates[2] = {
        (fs::path(dest_dir) / ".hgb.lock").string(),
        (fs::path(tmp) / ("hgb_" + md5_hex12(key) + ".lock")).string(),
    };
    for (const std::string& lp : candidates) {
        if (fs::exists(lp, ec)) {
            long opid = 0;
            double ots = 0.0;
            if (read_lock(lp, opid, ots) && opid && opid != static_cast<long>(::getpid()) && pid_alive(opid) &&
                (now_epoch() - ots) < kLockMaxAgeSec) {
                busy_pid = static_cast<int>(opid);
                return "";
            }
            ::chmod(lp.c_str(), 0666);
            fs::remove(lp, ec);
        }
        if (write_lock(lp)) return lp;
    }
    return "";
}

void release_dest_lock(const std::string& lock_path) {
    std::error_code ec;
    if (!lock_path.empty() && std::filesystem::exists(lock_path, ec)) std::filesystem::remove(lock_path, ec);
}

}  // namespace hgb
