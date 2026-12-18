#include "hgb_files.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <ctime>
#include <regex>

namespace hgb {
namespace {

const std::regex kStampRe("(\\d{4})(\\d{2})(\\d{2})_(\\d{2})(\\d{2})(\\d{2})");

std::string lower(std::string s) {
    std::transform(s.begin(), s.end(), s.begin(),
                   [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return s;
}

bool is_leap(int y) { return (y % 4 == 0 && y % 100 != 0) || y % 400 == 0; }

bool valid_datetime(int y, int mo, int d, int hh, int mm, int ss) {
    if (y < 1 || mo < 1 || mo > 12 || d < 1 || hh < 0 || hh > 23 || mm < 0 || mm > 59 ||
        ss < 0 || ss > 59)
        return false;
    static const int kDays[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    int max_day = kDays[mo - 1] + ((mo == 2 && is_leap(y)) ? 1 : 0);
    return d <= max_day;
}

bool contains(const std::string& haystack, const std::string& needle) {
    return haystack.find(needle) != std::string::npos;
}

}  // namespace

std::string parse_backup_dt(const std::string& filename, std::int64_t mtime_ns, bool& from_name) {
    std::smatch m;
    if (std::regex_search(filename, m, kStampRe)) {
        const int y = std::stoi(m[1].str()), mo = std::stoi(m[2].str()), d = std::stoi(m[3].str());
        const int hh = std::stoi(m[4].str()), mm = std::stoi(m[5].str()), ss = std::stoi(m[6].str());
        // Same validity rules as Python's datetime(): invalid stamps fall back to mtime.
        if (valid_datetime(y, mo, d, hh, mm, ss)) {
            from_name = true;
            char buf[64];
            std::snprintf(buf, sizeof(buf), "%04d-%02d-%02d %02d:%02d:%02d", y, mo, d, hh, mm, ss);
            return buf;
        }
    }
    from_name = false;
    std::time_t secs = static_cast<std::time_t>(mtime_ns / 1000000000LL);
    std::tm tm_local{};
#if defined(_WIN32)
    localtime_s(&tm_local, &secs);
#else
    localtime_r(&secs, &tm_local);
#endif
    char buf[64];
    std::strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S", &tm_local);
    return buf;
}

std::string format_backup_dt(int year, int month, int day, int hour, int minute, int second) {
    char buf[32];
    std::snprintf(buf, sizeof(buf), "%04d%02d%02d_%02d%02d%02d", year, month, day, hour, minute,
                  second);
    return buf;
}

std::string format_duration(double sec, const std::string& lang) {
    const double raw = std::max(0.0, sec);
    // Python round() is round-half-to-even; nearbyint matches that default mode.
    const long long s = raw < 1.0 ? 1 : static_cast<long long>(std::nearbyint(raw));
    const bool uk = lang == "uk";
    if (s < 60) {
        return std::to_string(s) + (uk ? " с" : " s");
    }
    const long long mins = s / 60;
    const long long rem = s % 60;
    if (uk) {
        return std::to_string(mins) + " хв " + std::to_string(rem) + " с (" + std::to_string(s) +
               " с)";
    }
    return std::to_string(mins) + "m " + std::to_string(rem) + "s (" + std::to_string(s) + "s)";
}

std::string pretty_phase(const std::string& phase) {
    const std::string p = lower(phase);
    const std::string kProcessing = "Обробка на сервері";
    if (contains(p, "db") || contains(p, "connect")) return "Підключення до бази даних";
    if (contains(p, "history") || contains(p, "device")) return "Копіювання історії розумних пристроїв";
    if (p == "copying") return "Копіювання бази та файлів";
    if (p == "checking") return "Перевірка файлів";
    if (p == "packing") return "Стиснення архіву TAR.ZST";
    if (p == "preparing") return "Підготовка на сервері";
    if (p == "processing") return kProcessing;
    if (p == "ready") return "Архів готовий";
    return kProcessing;
}

}  // namespace hgb
