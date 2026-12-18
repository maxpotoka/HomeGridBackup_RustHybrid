#include "hgb_config.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <regex>
#include <stdexcept>
#include <system_error>

namespace hgb {
namespace {

using json = nlohmann::json;

const char* kDefaultLang = "en";

// Python truthiness of a JSON value (None/False/0/""/[]/{} are falsy).
bool truthy(const json* v) {
    if (!v || v->is_null()) return false;
    if (v->is_boolean()) return v->get<bool>();
    if (v->is_number()) return v->get<double>() != 0.0;
    if (v->is_string()) return !v->get_ref<const std::string&>().empty();
    if (v->is_array() || v->is_object()) return !v->empty();
    return false;
}

// Python str(value) for the value kinds that appear in config.json.
std::string py_str(const json& v) {
    if (v.is_string()) return v.get<std::string>();
    if (v.is_boolean()) return v.get<bool>() ? "True" : "False";
    if (v.is_null()) return "None";
    return v.dump();
}

std::string strip(const std::string& s) {
    std::size_t b = 0, e = s.size();
    while (b < e && std::isspace(static_cast<unsigned char>(s[b]))) ++b;
    while (e > b && std::isspace(static_cast<unsigned char>(s[e - 1]))) --e;
    return s.substr(b, e - b);
}

// Python os.path.expanduser for '~' and '~/...'.
std::string expanduser(const std::string& p, const std::string& home) {
    if (p == "~") return home;
    if (p.size() >= 2 && p[0] == '~' && (p[1] == '/' || p[1] == '\\')) return home + p.substr(1);
    return p;
}

// Python int(value) for the cases used here; throws like Python does.
long long py_int(const json& v) {
    // Python: int(value or 0), so None, False, 0 and "" all become 0.
    if (v.is_null()) return 0;
    if (v.is_string() && v.get_ref<const std::string&>().empty()) return 0;
    if (v.is_number_integer()) return v.get<long long>();
    if (v.is_number_float()) return static_cast<long long>(v.get<double>());
    if (v.is_boolean()) return v.get<bool>() ? 1 : 0;
    if (v.is_string()) {
        std::string s = strip(v.get<std::string>());
        std::size_t idx = 0;
        long long r = std::stoll(s, &idx);
        if (idx != s.size()) throw std::invalid_argument("int");
        return r;
    }
    throw std::invalid_argument("int");
}

double py_float(const json& v) {
    if (v.is_number()) return v.get<double>();
    if (v.is_boolean()) return v.get<bool>() ? 1.0 : 0.0;
    throw std::invalid_argument("float");
}

// Python round(x, n).
double round_to(double x, int digits) {
    const double f = std::pow(10.0, digits);
    return std::nearbyint(x * f) / f;
}

bool dir_usable(const std::string& path_in, const std::string& home) {
    const std::string p = expanduser(path_in, home);
    if (p.empty()) return false;
    std::error_code ec;
    std::filesystem::create_directories(p, ec);
    return !ec && std::filesystem::is_directory(p, ec);
}

bool has_arg(const std::vector<std::string>& args, std::initializer_list<const char*> names) {
    for (const auto& a : args) {
        std::string low = a;
        std::transform(low.begin(), low.end(), low.begin(),
                       [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
        for (const char* n : names)
            if (low == n) return true;
    }
    return false;
}

// core/config.py record_server_history: move the server to the front, keep 15 entries.
void record_server_history(json& state, const std::string& srv_url) {
    std::string b = srv_url;
    while (!b.empty() && std::isspace(static_cast<unsigned char>(b.front()))) b.erase(b.begin());
    while (!b.empty() && std::isspace(static_cast<unsigned char>(b.back()))) b.pop_back();
    while (!b.empty() && b.back() == '/') b.pop_back();
    if (b.empty()) return;
    json out = json::array();
    out.push_back(b);
    for (const auto& item : state["server_history"]) {
        if (!item.is_string()) continue;
        std::string t = strip(item.get<std::string>());
        while (!t.empty() && t.back() == '/') t.pop_back();
        if (!t.empty() && t != b && out.size() < 15) out.push_back(item);
    }
    state["server_history"] = out;
}

}  // namespace

json load_state(const std::optional<json>& file, const std::string& home,
                const std::string& device_id, const std::vector<std::string>& args) {
    const std::string default_backup = home + "/BackupHGM";
    const std::vector<std::string> kValidThemes = {"dark", "light"};
    const std::vector<std::string> kValidScales = {"auto", "800x600", "1024x600", "1024x768",
                                                   "1280x720", "1366x768", "1600x900",
                                                   "1920x1080", "2560x1440"};
    const std::vector<std::string> kValidTray = {"auto", "appindicator", "sni-bridge", "gtk",
                                                 "xorg", "none", "pystray"};
    const std::vector<std::string> kSecretKeys = {"client_token", "session_token", "login_pin",
                                                  "editor_pin", "server_pins_json"};

    // Defaults (core/config.py load_state, the initial dict B).
    json B = json::object();
    B["server"] = "";
    B["server_history"] = json::array();
    B["favorite_servers"] = json::array();
    B["server_pins_json"] = "";
    B["op_history"] = json::array();
    B["all_time_cnt"] = 0;
    B["all_time_mb"] = 0.0;
    for (const char* k : {"client_token", "session_token", "login_pin", "editor_pin"}) B[k] = "";
    B["backup_dir"] = default_backup;
    B["logs_dir"] = "";
    B["local_enabled"] = true;
    B["download_buf_kb"] = 0;
    B["mirror_dir"] = "";
    B["mirror_enabled"] = false;
    B["net_dir"] = "";
    B["net_enabled"] = false;
    B["net_max_archives"] = 0;
    B["net_max_size_gb"] = 0.0;
    B["net_fit_free_space"] = true;
    B["journal_sync_target"] = "auto";
    B["cloud_enabled"] = false;
    B["cloud_remote"] = "pcloud";
    B["cloud_save_archives"] = true;
    B["cloud_save_logs"] = true;
    B["cloud_max_archives"] = 0;
    B["cloud_max_size_gb"] = 0.0;
    B["cloud_fit_free_space"] = true;
    B["cloud_path"] = "HomeGridBackup";
    B["device_id"] = device_id;
    B["keep_last_count"] = 5;
    B["daily_days"] = 7;
    B["today_max"] = 2;
    B["weekly_count"] = 4;
    B["monthly_count"] = 12;
    B["yearly_count"] = 3;
    B["delete_mode"] = "trash";
    B["lang"] = kDefaultLang;
    B["theme"] = "dark";
    B["ui_scale"] = "auto";
    B["ui_font"] = 0;
    B["ui_font_family"] = "";
    B["minimize_to_tray"] = true;
    B["confirm_exit_prompt"] = true;
    B["tray_enabled"] = true;
    B["tray_backend"] = "auto";
    B["lite_mode"] = false;
    B["hw_checked"] = false;
    B["hw_auto_notice"] = "";
    B["global_speed_optin"] = false;
    B["d1_use_cache"] = true;
    B["show_bottleneck"] = true;
    B["copy_buf_kb"] = 0;
    B["stats_min_archive_mb"] = 0.0;
    B["stats_min_ratio"] = 0.0;
    B["min_archive_size_ratio"] = 0.0;
    B["dl_chunk_mb"] = 0;
    B["chart_fixed_y"] = false;
    B["progress_style"] = "v8";
    B["archive_format"] = "auto";
    B["srv_fmt"] = json::object();
    B["silent_cleanup"] = false;
    B["silent_sec_digits"] = true;
    B["sched_time"] = "03:00";
    B["sched_mode"] = "--hidden";
    B["sched_wake"] = false;
    B["sched_missed"] = true;
    B["sched_prio"] = 6;
    B["dirty"] = false;

    json A = json::object();
    const bool file_present = file.has_value();
    if (file_present && file->is_object()) A = *file;

    if (file_present) {
        try {
            const json& a = A;
            auto get = [&](const char* k) -> const json* {
                auto it = a.find(k);
                return it == a.end() ? nullptr : &*it;
            };
            if (truthy(get("server"))) B["server"] = strip(py_str(*get("server")));
            if (const json* v = get("op_history"); v && v->is_array()) {
                json h = json::array();
                for (std::size_t i = 0; i < v->size() && i < 25; ++i) h.push_back((*v)[i]);
                B["op_history"] = h;
            }
            if (const json* v = get("all_time_cnt"); v && v->is_number_integer() && v->get<long long>() >= 0)
                B["all_time_cnt"] = v->get<long long>();
            if (const json* v = get("all_time_mb"); v && v->is_number() && v->get<double>() >= 0)
                B["all_time_mb"] = round_to(v->get<double>(), 1);
            if (const json* v = get("server_history"); v && v->is_array()) {
                json h = json::array();
                for (const auto& x : *v) {
                    std::string s = strip(py_str(x));
                    if (!s.empty() && h.size() < 15) h.push_back(s);
                }
                B["server_history"] = h;
            }
            if (const json* v = get("favorite_servers"); v && v->is_array()) {
                json h = json::array();
                for (const auto& x : *v) {
                    std::string s = strip(py_str(x));
                    if (!s.empty() && h.size() < 8) h.push_back(s);
                }
                B["favorite_servers"] = h;
            }
            if (truthy(get("backup_dir"))) B["backup_dir"] = expanduser(strip(py_str(*get("backup_dir"))), home);
            if (truthy(get("logs_dir"))) B["logs_dir"] = expanduser(strip(py_str(*get("logs_dir"))), home);
            if (truthy(get("mirror_dir"))) B["mirror_dir"] = expanduser(strip(py_str(*get("mirror_dir"))), home);
            if (const json* v = get("mirror_enabled"); v && v->is_boolean())
                B["mirror_enabled"] = v->get<bool>() && truthy(&B["mirror_dir"]);
            if (truthy(get("net_dir"))) B["net_dir"] = expanduser(strip(py_str(*get("net_dir"))), home);
            if (const json* v = get("local_enabled"); v && v->is_boolean()) B["local_enabled"] = v->get<bool>();
            // download_buf_kb: int(A.get(k, 0)) with the same fallback as Python.
            long long buffer_kb = 0;
            try {
                buffer_kb = py_int(a.contains("download_buf_kb") ? a["download_buf_kb"] : json(0));
            } catch (...) {
                buffer_kb = 0;
            }
            if (buffer_kb == 0 || buffer_kb == 16 || buffer_kb == 32 || buffer_kb == 64 ||
                buffer_kb == 128 || buffer_kb == 256 || buffer_kb == 512 || buffer_kb == 1024)
                B["download_buf_kb"] = buffer_kb;
            if (const json* v = get("net_enabled"); v && v->is_boolean())
                B["net_enabled"] = v->get<bool>() && truthy(&B["net_dir"]);
            if (a.contains("net_max_archives"))
                B["net_max_archives"] = std::max<long long>(0, py_int(a["net_max_archives"]));
            if (a.contains("net_max_size_gb"))
                B["net_max_size_gb"] = std::max(0.0, py_float(a["net_max_size_gb"]));
            if (const json* v = get("net_fit_free_space"); v && v->is_boolean())
                B["net_fit_free_space"] = v->get<bool>();
            B["journal_sync_target"] = "auto";
            B["cloud_enabled"] = false;
            if (const json* v = get("cloud_remote"); v && v->is_string()) {
                std::string s = strip(v->get<std::string>());
                B["cloud_remote"] = s.empty() ? std::string("pcloud") : s;
            }
            if (const json* v = get("cloud_path"); v && v->is_string()) {
                std::string s = strip(v->get<std::string>());
                B["cloud_path"] = s.empty() ? std::string("HomeGridBackup") : s;
            }
            if (const json* v = get("device_id"); v && v->is_string() &&
                std::regex_match(v->get<std::string>(), std::regex("[0-9a-f]{32}")))
                B["device_id"] = v->get<std::string>();
            else
                B["dirty"] = true;
            if (const json* v = get("lang"); v && v->is_string() && (v->get<std::string>() == "en" || v->get<std::string>() == "uk"))
                B["lang"] = v->get<std::string>();
            if (const json* v = get("theme"); v && v->is_string() &&
                std::find(kValidThemes.begin(), kValidThemes.end(), v->get<std::string>()) != kValidThemes.end())
                B["theme"] = v->get<std::string>();
            if (const json* v = get("ui_scale"); v && v->is_string() &&
                std::find(kValidScales.begin(), kValidScales.end(), v->get<std::string>()) != kValidScales.end())
                B["ui_scale"] = v->get<std::string>();
            if (const json* v = get("ui_font"); v && v->is_number_integer()) {
                long long f = v->get<long long>();
                if (f == 0 || (f >= 8 && f <= 16)) B["ui_font"] = std::min<long long>(16, f);
            }
            if (const json* v = get("ui_font_family"); v && v->is_string())
                B["ui_font_family"] = strip(v->get<std::string>()).substr(0, 64);
            if (const json* v = get("minimize_to_tray"); v && v->is_boolean()) B["minimize_to_tray"] = v->get<bool>();
            if (const json* v = get("confirm_exit_prompt"); v && v->is_boolean()) B["confirm_exit_prompt"] = v->get<bool>();
            if (const json* v = get("progress_style"); v && v->is_string() && v->get<std::string>() == "v8")
                B["progress_style"] = "v8";
            {
                std::string af = truthy(get("archive_format")) ? py_str(*get("archive_format")) : "auto";
                B["archive_format"] = (af == "auto" || af == "zip" || af == "tar.zst") ? af : std::string("auto");
            }
            if (const json* v = get("srv_fmt"); v && v->is_object()) {
                json m = json::object();
                for (auto it = v->begin(); it != v->end(); ++it) {
                    if (it.value().is_string() && (it.value() == "zip" || it.value() == "tar.zst"))
                        m[it.key()] = it.value();
                }
                B["srv_fmt"] = m;
            }
            if (const json* v = get("delete_mode"); v && v->is_string()) {
                std::string d = v->get<std::string>();
                if (d == "trash" || d == "direct" || d == "permanent") B["delete_mode"] = d;
            }
            if (const json* v = get("tray_backend"); v && v->is_string() &&
                std::find(kValidTray.begin(), kValidTray.end(), v->get<std::string>()) != kValidTray.end())
                B["tray_backend"] = v->get<std::string>();
            for (const char* k : {"lite_mode", "hw_checked", "silent_cleanup", "silent_sec_digits",
                                  "sched_missed", "sched_wake", "tray_enabled", "cloud_save_archives",
                                  "cloud_save_logs", "cloud_fit_free_space", "global_speed_optin",
                                  "d1_use_cache", "show_bottleneck", "stats_min_archive_mb",
                                  "stats_min_ratio", "chart_fixed_y"}) {
                if (const json* v = get(k); v && v->is_boolean()) B[k] = v->get<bool>();
            }
            if (truthy(get("sched_time"))) {
                std::string L = strip(py_str(*get("sched_time")));
                auto colon = L.find(':');
                if (colon != std::string::npos) {
                    std::string G = L.substr(0, colon), H = L.substr(colon + 1);
                    auto all_digits = [](const std::string& s) {
                        return !s.empty() && std::all_of(s.begin(), s.end(), [](unsigned char c) { return std::isdigit(c); });
                    };
                    if (all_digits(G) && all_digits(H) && std::stoi(G) <= 23 && std::stoi(H) <= 59) {
                        char buf[8];
                        std::snprintf(buf, sizeof(buf), "%02d:%02d", std::stoi(G), std::stoi(H));
                        B["sched_time"] = std::string(buf);
                    }
                }
            }
            if (const json* v = get("sched_mode"); v && v->is_string() &&
                (v->get<std::string>() == "--hidden" || v->get<std::string>() == "--silent"))
                B["sched_mode"] = v->get<std::string>();
            if (const json* v = get("sched_prio"); v && v->is_number_integer()) {
                long long p = v->get<long long>();
                if (p == 2 || p == 4 || p == 5 || p == 6 || p == 7 || p == 8 || p == 9) B["sched_prio"] = p;
            }
            if (const json* v = get("cloud_max_size_gb"); v && v->is_number() && v->get<double>() >= 0)
                B["cloud_max_size_gb"] = round_to(v->get<double>(), 2);
            if (const json* v = get("stats_min_archive_mb"); v && v->is_number() && v->get<double>() >= 0)
                B["stats_min_archive_mb"] = round_to(v->get<double>(), 1);
            if (const json* v = get("stats_min_ratio"); v && v->is_number() &&
                v->get<double>() >= 0 && v->get<double>() <= 0.99)
                B["stats_min_ratio"] = round_to(v->get<double>(), 2);
            if (const json* v = get("min_archive_size_ratio"); v && v->is_number() &&
                v->get<double>() >= 0 && v->get<double>() <= 0.99)
                B["min_archive_size_ratio"] = round_to(v->get<double>(), 2);
            if (const json* v = get("chart_fixed_y"); v && v->is_boolean()) B["chart_fixed_y"] = v->get<bool>();
            if (a.contains("dl_chunk_mb")) {
                long long c = truthy(&a["dl_chunk_mb"]) ? py_int(a["dl_chunk_mb"]) : 0;
                if (c == 0 || c == 64 || c == 128) B["dl_chunk_mb"] = c;
            }
            if (const json* v = get("copy_buf_kb"); v && v->is_number_integer()) {
                long long c = v->get<long long>();
                if (c == 0 || c == 64 || c == 128 || c == 256 || c == 1024 || c == 4096 || c == 8192)
                    B["copy_buf_kb"] = c;
            }
            for (const char* k : {"keep_last_count", "daily_days", "today_max", "weekly_count",
                                  "monthly_count", "yearly_count", "cloud_max_archives"}) {
                if (const json* v = get(k); v && v->is_number_integer() && v->get<long long>() >= 0)
                    B[k] = v->get<long long>();
            }
            for (const auto& k : kSecretKeys) {
                if (truthy(get(k.c_str()))) {
                    B[k] = strip(py_str(*get(k.c_str())));
                    B["dirty"] = true;
                }
            }
        } catch (const std::exception&) {
            // Python aborts the rest of the override block on the first bad value; so do we.
        }
    }

    if (!dir_usable(B["backup_dir"].get<std::string>(), home)) {
        B["_backup_dir_cfg"] = B["backup_dir"];
        B["backup_dir"] = default_backup;
    }

    if (!B["server"].get<std::string>().empty()) record_server_history(B, B["server"].get<std::string>());

    if (has_arg(args, {"--lite", "/lite"})) B["lite_mode"] = true;

    if (!B["hw_checked"].get<bool>()) {
        B["hw_checked"] = true;
        if (!file_present) B["theme"] = "dark";
        B["dirty"] = true;
    }

    return B;
}

}  // namespace hgb
