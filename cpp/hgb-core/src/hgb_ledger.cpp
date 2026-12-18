#include "hgb_ledger.h"

#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

#include <cerrno>
#include <cctype>
#include <cmath>
#include <fcntl.h>
#include <ctime>
#include <stdexcept>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <regex>
#include <system_error>

namespace hgb {
namespace fs = std::filesystem;
namespace {

const std::regex kNameStamp(R"((\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2}))");

bool is_archive(const std::string& path) {
    std::string low;
    for (char c : path) low.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
    auto ends = [&](const char* suf) {
        const std::string s(suf);
        return low.size() >= s.size() && low.compare(low.size() - s.size(), s.size(), s) == 0;
    };
    return ends(".zip") || ends(".tar.zst");
}

// Round like Python round(x, n) for the small values used here.
double round_to(double v, int n) {
    const double f = std::pow(10.0, n);
    return std::nearbyint(v * f) / f;
}

}  // namespace

std::string local_iso(std::time_t t, int millis) {
    std::tm lt{};
    localtime_r(&t, &lt);
    char base[32];
    std::strftime(base, sizeof base, "%Y-%m-%dT%H:%M:%S", &lt);
    char off[16];
    std::strftime(off, sizeof off, "%z", &lt);  // +0200
    std::string offs = off;
    offs = offs.substr(0, 3) + ":" + offs.substr(3, 2);
    std::string out = base;
    if (millis >= 0) {
        char ms[8];
        std::snprintf(ms, sizeof ms, ".%03d", millis);
        out += ms;
    }
    return out + offs;
}

nlohmann::json archive_meta(const std::string& filepath) {
    const std::string abs_path = fs::absolute(filepath).lexically_normal().string();
    struct stat st{};
    if (::stat(abs_path.c_str(), &st) != 0) throw std::runtime_error("stat failed: " + abs_path);
    const std::string name = fs::path(abs_path).filename().string();
    const long long size_bytes = static_cast<long long>(st.st_size);

    // created_at: filename stamp (local time) if valid, else mtime. Python: parse_backup_dt.
    std::time_t created = static_cast<std::time_t>(st.st_mtime);
    std::smatch m;
    // Python: source is "filename" whenever the pattern matches, even if the date is invalid.
    const bool stamp_matched = std::regex_search(name, m, kNameStamp);
    std::string source = stamp_matched ? "filename" : "mtime";
    if (stamp_matched) {
        std::tm tm{};
        tm.tm_year = std::stoi(m[1]) - 1900;
        tm.tm_mon = std::stoi(m[2]) - 1;
        tm.tm_mday = std::stoi(m[3]);
        tm.tm_hour = std::stoi(m[4]);
        tm.tm_min = std::stoi(m[5]);
        tm.tm_sec = std::stoi(m[6]);
        tm.tm_isdst = -1;
        const std::tm check = tm;
        const std::time_t t = std::mktime(&tm);
        // Reject impossible dates such as 20250229 (Python datetime() raises and falls back).
        if (t != static_cast<std::time_t>(-1) && tm.tm_mday == check.tm_mday && tm.tm_mon == check.tm_mon &&
            tm.tm_year == check.tm_year && tm.tm_hour == check.tm_hour && tm.tm_min == check.tm_min &&
            tm.tm_sec == check.tm_sec) {
            created = t;
        }
    }

    nlohmann::json j;
    j["name"] = name;
    j["path"] = abs_path;
    j["size_bytes"] = size_bytes;
    j["size_mb"] = round_to(static_cast<double>(size_bytes) / 1048576.0, 4);
    j["created_at"] = local_iso(created);
    j["created_at_source"] = source;
    j["mtime"] = local_iso(static_cast<std::time_t>(st.st_mtime));
#if defined(__linux__)
    j["st_ctime"] = local_iso(static_cast<std::time_t>(st.st_ctime));
#endif
    return j;
}

bool append_ledger_event(const std::string& logs_dir, const std::string& event, const nlohmann::json& fields) {
    std::error_code ec;
    fs::create_directories(logs_dir, ec);
    struct timespec ts{};
    clock_gettime(CLOCK_REALTIME, &ts);
    nlohmann::json rec;
    rec["ts"] = local_iso(ts.tv_sec, static_cast<int>(ts.tv_nsec / 1000000));
    rec["event"] = event;
    rec["pid"] = static_cast<long>(::getpid());
    if (fields.is_object())
        for (auto it = fields.begin(); it != fields.end(); ++it) rec[it.key()] = it.value();
    const std::string line = rec.dump(-1, ' ', false) + "\n";
    const std::string path = (fs::path(logs_dir) / "archive_ledger.jsonl").string();
    const int fd = ::open(path.c_str(), O_WRONLY | O_APPEND | O_CREAT, 0666);
    if (fd < 0) return false;
    const bool ok = ::write(fd, line.data(), line.size()) == static_cast<ssize_t>(line.size());
    ::fsync(fd);
    ::close(fd);
    return ok;
}

bool remove_archive(const std::string& filepath, const std::string& delete_mode, const std::string& reason,
                    const std::string& logs_dir) {
    const std::string abs_path = fs::absolute(filepath).lexically_normal().string();
    std::error_code ec;
    if (!fs::exists(abs_path, ec)) return true;

    nlohmann::json meta;
    const bool archive = is_archive(abs_path);
    if (archive) {
        try {
            meta = archive_meta(abs_path);
        } catch (...) {
            meta = {{"name", fs::path(abs_path).filename().string()}, {"path", abs_path},
                    {"size_bytes", nullptr}, {"size_mb", nullptr}, {"created_at", ""},
                    {"created_at_source", "unknown"}};
        }
    }

    bool ok = false;
    if (delete_mode == "direct" || delete_mode == "permanent") {
        ok = fs::remove(abs_path, ec) && !ec;
    } else {
        const fs::path trash = fs::path(abs_path).parent_path() / ".trash_hgm";
        fs::create_directories(trash, ec);
        fs::rename(abs_path, trash / fs::path(abs_path).filename(), ec);
        ok = !ec;
    }

    if (archive) {
        nlohmann::json f = meta;
        f["removed_at"] = local_iso(std::time(nullptr));
        f["reason"] = reason.empty() ? "unspecified" : reason;
        f["delete_mode"] = delete_mode;
        f["result"] = ok ? "ok" : "failed";
        append_ledger_event(logs_dir, ok ? "archive_removed" : "archive_remove_failed", f);
    }
    return ok;
}

}  // namespace hgb
