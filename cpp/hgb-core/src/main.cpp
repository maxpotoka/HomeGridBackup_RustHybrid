// hgb-core CLI (C++ port). Same protocol as the Rust binary:
// every invocation prints exactly one JSON line to stdout.
// Success -> exit 0, {"ok":true,...}. Failure -> exit 1, {"ok":false,"cmd":...,"error":...}.
//
//   hgb-core copy   --src PATH --dst PATH [--buf-size BYTES]
//   hgb-core verify --path PATH [--buf-size BYTES]
//   hgb-core gfs-plan --dir DIR [--keep-last N] [--min-mb X] [--min-ratio X]
//   hgb-core --version | --help

#include "hgb_core.h"
#include "hgb_files.h"
#include "hgb_config.h"
#include "hgb_secrets.h"
#include "hgb_gfs.h"
#include "hgb_i18n.h"
#include "hgb_log.h"
#include "hgb_sched.h"
#include "hgb_netutil.h"
#include "hgb_backup_local.h"
#include "hgb_ledger.h"
#include "hgb_pathutil.h"

#include <cstdio>
#include <cstdint>
#include <fstream>
#include <iterator>
#include <optional>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>

namespace {

void print_usage() {
    std::puts("hgb-core - native I/O core for HomeGrid Backup");
    std::puts("usage:");
    std::puts("  hgb-core copy   --src PATH --dst PATH [--buf-size BYTES]");
    std::puts("  hgb-core verify --path PATH [--buf-size BYTES]");
    std::puts("  hgb-core gfs-plan --dir DIR [--keep-last N] [--min-mb X] [--min-ratio X]");
    std::puts("  hgb-core files-parse --name NAME --mtime-ns NS");
    std::puts("  hgb-core format-duration --sec SEC [--lang uk|en]");
    std::puts("  hgb-core pretty-phase --phase PHASE");
    std::puts("  hgb-core i18n-tr --lang uk|en --text TEXT");
    std::puts("  hgb-core config-load --path FILE --home DIR --device-id HEX32");
    std::puts("  hgb-core env-read --path FILE");
    std::puts("  hgb-core env-write --path FILE --state JSON");
    std::puts("  hgb-core server-auth --op save|apply|remove --url URL --state JSON");
    std::puts("  hgb-core norm-srv-key --url URL");
    std::puts("  hgb-core --version | --help");
}

std::string json_escape(const std::string& s) {
    std::string out;
    for (char c : s) {
        switch (c) {
            case '"': out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n"; break;
            case '\r': out += "\\r"; break;
            case '\t': out += "\\t"; break;
            default:
                if (static_cast<unsigned char>(c) < 0x20) {
                    char buf[8];
                    std::snprintf(buf, sizeof(buf), "\\u%04x", static_cast<unsigned>(c));
                    out += buf;
                } else {
                    out.push_back(c);
                }
        }
    }
    return out;
}

[[noreturn]] void fail(const std::string& cmd, const std::string& msg) {
    std::printf("{\"ok\":false,\"cmd\":\"%s\",\"error\":\"%s\"}\n",
                json_escape(cmd).c_str(), json_escape(msg).c_str());
    std::exit(1);
}

std::map<std::string, std::string> parse_opts(int argc, char** argv, int start) {
    std::map<std::string, std::string> opts;
    for (int i = start; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg.rfind("--", 0) != 0) fail("parse", "unexpected argument: " + arg);
        auto eq = arg.find('=');
        if (eq != std::string::npos) {
            opts[arg.substr(0, eq)] = arg.substr(eq + 1);
        } else {
            // A flag with no value (next token is another option or missing) is stored as "".
            if (i + 1 >= argc || std::string(argv[i + 1]).rfind("--", 0) == 0) {
                opts[arg] = "";
            } else {
                opts[arg] = argv[++i];
            }
        }
    }
    return opts;
}

std::size_t parse_buf_size(const std::map<std::string, std::string>& opts) {
    auto it = opts.find("--buf-size");
    if (it == opts.end()) return 0;
    char* end = nullptr;
    unsigned long long n = std::strtoull(it->second.c_str(), &end, 10);
    if (end == it->second.c_str() || *end != '\0' || n == 0)
        fail("parse", "invalid --buf-size: " + it->second);
    return static_cast<std::size_t>(n);
}

std::string require(const std::map<std::string, std::string>& opts,
                    const std::string& cmd, const std::string& key) {
    auto it = opts.find(key);
    if (it == opts.end()) fail(cmd, "missing " + key);
    return it->second;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc < 2) {
        print_usage();
        return 0;
    }
    const std::string cmd = argv[1];
    if (cmd == "--help" || cmd == "-h" || cmd == "help") {
        print_usage();
        return 0;
    }
    if (cmd == "--version" || cmd == "-V") {
        std::puts("hgb-core 0.1.0");
        return 0;
    }

    auto opts = parse_opts(argc, argv, 2);
    std::string err;

    if (cmd == "copy") {
        const std::string src = require(opts, cmd, "--src");
        const std::string dst = require(opts, cmd, "--dst");
        hgb::CopyReport r;
        if (!hgb::copy_file(src, dst, parse_buf_size(opts), r, err)) fail(cmd, err);
        std::printf("{\"ok\":true,\"cmd\":\"copy\",\"bytes\":%llu,\"elapsed_sec\":%.6f,\"buf_size\":%zu}\n",
                    static_cast<unsigned long long>(r.bytes), r.elapsed_sec, r.buf_size);
        return 0;
    }
    if (cmd == "verify") {
        const std::string path = require(opts, cmd, "--path");
        hgb::VerifyReport r;
        if (!hgb::verify_file(path, parse_buf_size(opts), r, err)) fail(cmd, err);
        std::printf("{\"ok\":true,\"cmd\":\"verify\",\"path\":\"%s\",\"bytes\":%llu,\"crc32\":\"%s\","
                    "\"sha256\":\"%s\",\"elapsed_sec\":%.6f,\"buf_size\":%zu}\n",
                    json_escape(r.path).c_str(), static_cast<unsigned long long>(r.bytes),
                    r.crc32_hex.c_str(), r.sha256_hex.c_str(), r.elapsed_sec, r.buf_size);
        return 0;
    }

    if (cmd == "gfs-plan") {
        const std::string dir = require(opts, cmd, "--dir");
        int keep_last = 5;
        double min_mb = 0.0, min_ratio = 0.0;
        if (opts.count("--keep-last")) keep_last = std::atoi(opts["--keep-last"].c_str());
        if (opts.count("--min-mb")) min_mb = std::atof(opts["--min-mb"].c_str());
        if (opts.count("--min-ratio")) min_ratio = std::atof(opts["--min-ratio"].c_str());
        std::vector<hgb::GfsFile> files;
        if (!hgb::scan_gfs_dir(dir, files, err)) fail(cmd, err);
        hgb::GfsPlan plan = hgb::plan_gfs(files, keep_last, min_mb, min_ratio);
        std::string json = "{\"ok\":true,\"cmd\":\"gfs-plan\",\"entries\":[";
        bool first = true;
        for (const auto& e : plan.entries) {
            if (!first) json += ",";
            first = false;
            json += "{\"name\":\"" + json_escape(e.name) + "\",\"size\":" +
                    std::to_string(e.size) + ",\"tag\":\"" + e.tag + "\"}";
        }
        json += "]}";
        std::puts(json.c_str());
        return 0;
    }

    if (cmd == "files-parse") {
        const std::string name = require(opts, cmd, "--name");
        const std::int64_t mtime_ns = std::strtoll(require(opts, cmd, "--mtime-ns").c_str(), nullptr, 10);
        bool from_name = false;
        const std::string dt = hgb::parse_backup_dt(name, mtime_ns, from_name);
        std::printf("{\"ok\":true,\"cmd\":\"files-parse\",\"dt\":\"%s\",\"from_name\":%s}\n",
                    dt.c_str(), from_name ? "true" : "false");
        return 0;
    }
    if (cmd == "format-duration") {
        const double sec = std::atof(require(opts, cmd, "--sec").c_str());
        std::string lang = opts.count("--lang") ? opts["--lang"] : "uk";
        std::printf("{\"ok\":true,\"cmd\":\"format-duration\",\"text\":\"%s\"}\n",
                    json_escape(hgb::format_duration(sec, lang)).c_str());
        return 0;
    }
    if (cmd == "pretty-phase") {
        const std::string phase = require(opts, cmd, "--phase");
        std::printf("{\"ok\":true,\"cmd\":\"pretty-phase\",\"text\":\"%s\"}\n",
                    json_escape(hgb::pretty_phase(phase)).c_str());
        return 0;
    }

    if (cmd == "i18n-tr") {
        const std::string lang = opts.count("--lang") ? opts["--lang"] : "en";
        const std::string text = opts.count("--text") ? opts["--text"] : "";
        std::printf("{\"ok\":true,\"cmd\":\"i18n-tr\",\"text\":\"%s\"}\n",
                    json_escape(hgb::tr(text, lang)).c_str());
        return 0;
    }

    if (cmd == "config-load") {
        const std::string path = opts.count("--path") ? opts["--path"] : "";
        const std::string home = require(opts, cmd, "--home");
        const std::string device_id = require(opts, cmd, "--device-id");
        std::optional<nlohmann::json> file;
        if (!path.empty()) {
            std::ifstream in(path);
            if (in) {
                nlohmann::json j = nlohmann::json::parse(in, nullptr, false);
                if (!j.is_discarded()) file = j;
            }
        }
        // Mode flags (e.g. --lite) are passed through as-is; other options are consumed above.
        std::vector<std::string> extra;
        for (int i = 2; i < argc; ++i) {
            std::string a = argv[i];
            if (a == "--lite" || a == "/lite") extra.push_back(a);
        }
        nlohmann::json state = hgb::load_state(file, home, device_id, extra);
        std::printf("{\"ok\":true,\"cmd\":\"config-load\",\"state\":%s}\n", state.dump().c_str());
        return 0;
    }

    if (cmd == "env-read") {
        const std::string path = require(opts, cmd, "--path");
        nlohmann::json out = nlohmann::json::object();
        for (const auto& kv : hgb::read_env_secrets(path)) out[kv.first] = kv.second;
        std::printf("{\"ok\":true,\"cmd\":\"env-read\",\"secrets\":%s}\n", out.dump().c_str());
        return 0;
    }
    if (cmd == "env-write") {
        const std::string path = require(opts, cmd, "--path");
        nlohmann::json state = nlohmann::json::parse(require(opts, cmd, "--state"), nullptr, false);
        if (state.is_discarded()) fail(cmd, "invalid --state JSON");
        if (!hgb::write_env_secrets(state, path, err)) fail(cmd, err);
        std::puts("{\"ok\":true,\"cmd\":\"env-write\"}");
        return 0;
    }
    if (cmd == "server-auth") {
        const std::string op = require(opts, cmd, "--op");
        const std::string url = require(opts, cmd, "--url");
        nlohmann::json state = nlohmann::json::parse(require(opts, cmd, "--state"), nullptr, false);
        if (state.is_discarded()) fail(cmd, "invalid --state JSON");
        if (op == "save") hgb::save_server_auth(state, url);
        else if (op == "apply") hgb::apply_server_auth(state, url);
        else if (op == "remove") hgb::remove_server_auth(state, url);
        else fail(cmd, "unknown --op: " + op);
        std::printf("{\"ok\":true,\"cmd\":\"server-auth\",\"state\":%s}\n", state.dump().c_str());
        return 0;
    }
    if (cmd == "norm-srv-key") {
        const std::string url = require(opts, cmd, "--url");
        std::printf("{\"ok\":true,\"cmd\":\"norm-srv-key\",\"key\":\"%s\"}\n",
                    json_escape(hgb::norm_srv_key(url)).c_str());
        return 0;
    }

    if (cmd == "log-clean") {
        const std::string text = require(opts, cmd, "--text");
        std::printf("{\"ok\":true,\"cmd\":\"log-clean\",\"text\":\"%s\"}\n",
                    json_escape(hgb::clean_log_text(text)).c_str());
        return 0;
    }
    if (cmd == "log-sanitize") {
        // --path reads raw bytes from a file; --require-prefix 0 disables the prefix filter.
        const std::string path = require(opts, cmd, "--path");
        std::ifstream in(path, std::ios::binary);
        if (!in) fail(cmd, "cannot open: " + path);
        std::string raw((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        const bool req = opts.count("--require-prefix") == 0 || opts.at("--require-prefix") != "0";
        std::printf("{\"ok\":true,\"cmd\":\"log-sanitize\",\"text\":\"%s\"}\n",
                    json_escape(hgb::sanitize_log_text(raw, req)).c_str());
        return 0;
    }
    if (cmd == "log-corrupt") {
        const std::string path = require(opts, cmd, "--path");
        std::ifstream in(path, std::ios::binary);
        if (!in) fail(cmd, "cannot open: " + path);
        std::string raw((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        std::printf("{\"ok\":true,\"cmd\":\"log-corrupt\",\"corrupt\":%s}\n",
                    hgb::log_looks_corrupt(raw) ? "true" : "false");
        return 0;
    }
    if (cmd == "log-write") {
        const std::string dir = require(opts, cmd, "--dir");
        const std::string text = require(opts, cmd, "--text");
        const std::string ts = require(opts, cmd, "--ts");
        std::string err;
        if (!hgb::write_file_log(dir, text, ts, err)) fail(cmd, err);
        std::printf("{\"ok\":true,\"cmd\":\"log-write\"}\n");
        return 0;
    }

    if (cmd == "sched-parse") {
        const auto hm = hgb::parse_hhmm(require(opts, cmd, "--time"));
        if (!hm) fail(cmd, "invalid time");
        std::printf("{\"ok\":true,\"cmd\":\"sched-parse\",\"hh\":%d,\"mm\":%d}\n", hm->first, hm->second);
        return 0;
    }
    if (cmd == "sched-build") {
        // Text generators only; the caller runs crontab / launchctl / schtasks.
        const std::string kind = require(opts, cmd, "--kind");
        std::string out;
        if (kind == "cron" || kind == "plist" || kind == "task") {
            if (kind != "task") {
                const auto hm = hgb::parse_hhmm(require(opts, cmd, "--time"));
                if (!hm) fail(cmd, "invalid time");
                if (kind == "cron") {
                    out = hgb::cron_line(hm->first, hm->second, require(opts, cmd, "--cmd"),
                                         opts.count("--display") ? opts["--display"] : ":0",
                                         opts.count("--dbus") ? opts["--dbus"] : "");
                } else {
                    const std::string exe = hgb::xml_escape(require(opts, cmd, "--exe"));
                    const std::string mode = hgb::xml_escape("--" + require(opts, cmd, "--mode"));  // name without dashes
                    std::string args = "    <string>" + exe + "</string>\n";
                    if (opts.count("--main")) args += "    <string>" + hgb::xml_escape(opts["--main"]) + "</string>\n";
                    args += "    <string>" + mode + "</string>";
                    out = hgb::launchagent_plist(args, hm->first, hm->second);
                }
            } else {
                out = hgb::task_xml(require(opts, cmd, "--start-dt"), opts.count("--missed") && opts["--missed"] == "1",
                                    opts.count("--wake") && opts["--wake"] == "1",
                                    opts.count("--prio") ? std::atoi(opts["--prio"].c_str()) : 6,
                                    require(opts, cmd, "--exe"), "--" + require(opts, cmd, "--mode"),
                                    require(opts, cmd, "--workdir"));
            }
        } else if (kind == "desktop") {
            out = hgb::desktop_entry(require(opts, cmd, "--cmd"));
        } else {
            fail(cmd, "unknown --kind: " + kind);
        }
        std::printf("{\"ok\":true,\"cmd\":\"sched-build\",\"text\":\"%s\"}\n", json_escape(out).c_str());
        return 0;
    }

    if (cmd == "net-norm" || cmd == "net-origin" || cmd == "net-internet") {
        const std::string url = require(opts, cmd, "--url");
        if (cmd == "net-norm") {
            const auto res = hgb::normalize_server_url(url);
            std::printf("{\"ok\":true,\"cmd\":\"net-norm\",\"url\":\"%s\",\"skip\":%s}\n",
                        json_escape(res.first).c_str(), res.second ? "true" : "false");
        } else if (cmd == "net-origin") {
            std::printf("{\"ok\":true,\"cmd\":\"net-origin\",\"key\":\"%s\"}\n",
                        json_escape(hgb::origin_key(url)).c_str());
        } else {
            std::printf("{\"ok\":true,\"cmd\":\"net-internet\",\"internet\":%s}\n",
                        hgb::is_internet_server(url) ? "true" : "false");
        }
        return 0;
    }
    if (cmd == "net-speed") {
        const double mbps = std::atof(require(opts, cmd, "--mbps").c_str());
        std::printf("{\"ok\":true,\"cmd\":\"net-speed\",\"text\":\"%s\"}\n",
                    json_escape(hgb::fmt_link_speed(mbps)).c_str());
        return 0;
    }
    if (cmd == "net-adapter") {
        const std::string name = require(opts, cmd, "--name");
        const std::string desc = opts.count("--desc") ? opts["--desc"] : "";
        std::printf("{\"ok\":true,\"cmd\":\"net-adapter\",\"kind\":\"%s\"}\n",
                    json_escape(hgb::classify_adapter(name, desc)).c_str());
        return 0;
    }

    if (cmd == "archive-order") {
        const auto order = hgb::archive_format_order(require(opts, cmd, "--pref"),
                                                     opts.count("--cached") ? opts["--cached"] : "");
        nlohmann::json j = nlohmann::json::array();
        for (const auto& f : order) j.push_back(f);
        std::printf("{\"ok\":true,\"cmd\":\"archive-order\",\"order\":%s}\n", j.dump().c_str());
        return 0;
    }
    if (cmd == "size-ok") {
        std::vector<hgb::DirEntry> entries;
        for (const auto& e : nlohmann::json::parse(require(opts, cmd, "--entries"))) {
            hgb::DirEntry d;
            d.name = e.value("name", "");
            d.size = e.value("size", 0ull);
            d.mtime = e.value("mtime", 0.0);
            entries.push_back(d);
        }
        const bool ok = hgb::archive_size_ok(require(opts, cmd, "--name"),
                                             std::strtoull(require(opts, cmd, "--size").c_str(), nullptr, 10),
                                             std::atof(require(opts, cmd, "--abs-mb").c_str()),
                                             std::atof(require(opts, cmd, "--ratio").c_str()), entries);
        std::printf("{\"ok\":true,\"cmd\":\"size-ok\",\"accept\":%s}\n", ok ? "true" : "false");
        return 0;
    }
    if (cmd == "rotate-plan") {
        std::vector<hgb::DirEntry> entries;
        for (const auto& e : nlohmann::json::parse(require(opts, cmd, "--entries"))) {
            hgb::DirEntry d;
            d.name = e.value("name", "");
            d.path = e.value("path", "");
            d.size = e.value("size", 0ull);
            d.mtime_ns = e.value("mtime_ns", 0ll);
            d.is_file = e.value("is_file", true);
            entries.push_back(d);
        }
        hgb::RotationLimits lim;
        lim.max_count = std::strtoull(opts.count("--max-count") ? opts["--max-count"].c_str() : "0", nullptr, 10);
        lim.max_bytes = static_cast<std::uint64_t>(std::atof(opts.count("--max-gb") ? opts["--max-gb"].c_str() : "0") * 1024.0 * 1024.0 * 1024.0);
        lim.fit_free_space = !opts.count("--fit") || opts["--fit"] != "0";
        lim.free_bytes = std::strtoull(opts.count("--free") ? opts["--free"].c_str() : "0", nullptr, 10);
        const auto del = hgb::rotation_plan(entries, opts.count("--keep") ? opts["--keep"] : "", lim);
        nlohmann::json j = nlohmann::json::array();
        for (const auto& p : del) j.push_back(p);
        std::printf("{\"ok\":true,\"cmd\":\"rotate-plan\",\"delete\":%s}\n", j.dump().c_str());
        return 0;
    }
    if (cmd == "lock-acquire") {
        int busy = 0;
        const std::string lp = hgb::acquire_dest_lock(require(opts, cmd, "--dir"), busy,
                                                      opts.count("--tmp") ? opts["--tmp"] : "");
        if (lp.empty() && busy) {
            std::printf("{\"ok\":false,\"cmd\":\"lock-acquire\",\"busy_pid\":%d}\n", busy);
            return 1;
        }
        if (lp.empty()) fail(cmd, "no writable lock location");
        std::printf("{\"ok\":true,\"cmd\":\"lock-acquire\",\"path\":\"%s\"}\n", json_escape(lp).c_str());
        return 0;
    }
    if (cmd == "lock-release") {
        hgb::release_dest_lock(require(opts, cmd, "--path"));
        std::printf("{\"ok\":true,\"cmd\":\"lock-release\"}\n");
        return 0;
    }

    if (cmd == "ledger-meta") {
        try {
            std::printf("{\"ok\":true,\"cmd\":\"ledger-meta\",\"meta\":%s}\n",
                        hgb::archive_meta(require(opts, cmd, "--path")).dump(-1, ' ', false).c_str());
        } catch (const std::exception& e) {
            fail(cmd, e.what());
        }
        return 0;
    }
    if (cmd == "ledger-append") {
        const nlohmann::json fields = nlohmann::json::parse(require(opts, cmd, "--fields"), nullptr, false);
        if (fields.is_discarded()) fail(cmd, "invalid --fields JSON");
        const bool ok = hgb::append_ledger_event(require(opts, cmd, "--dir"), require(opts, cmd, "--event"), fields);
        if (!ok) fail(cmd, "append failed");
        std::printf("{\"ok\":true,\"cmd\":\"ledger-append\"}\n");
        return 0;
    }
    if (cmd == "archive-remove") {
        const bool ok = hgb::remove_archive(require(opts, cmd, "--path"),
                                            opts.count("--mode") ? opts["--mode"] : "trash",
                                            opts.count("--reason") ? opts["--reason"] : "",
                                            require(opts, cmd, "--logs-dir"));
        std::printf("{\"ok\":%s,\"cmd\":\"archive-remove\"}\n", ok ? "true" : "false");
        return ok ? 0 : 1;
    }

    if (cmd == "path-copy-buf") {
        const int kb = std::atoi(require(opts, cmd, "--kb").c_str());
        const bool slow = require(opts, cmd, "--slow") == "1";
        std::printf("{\"ok\":true,\"cmd\":\"path-copy-buf\",\"bytes\":%zu}\n", hgb::copy_buf_bytes(kb, slow));
        return 0;
    }
    if (cmd == "path-slow") {
        const std::string path = opts.count("--path") ? opts["--path"] : "";
        std::printf("{\"ok\":true,\"cmd\":\"path-slow\",\"slow\":%s}\n", hgb::is_slow_or_cloud_path(path) ? "true" : "false");
        return 0;
    }
    if (cmd == "path-move") {
        const std::size_t buf = static_cast<std::size_t>(std::strtoull(require(opts, cmd, "--buf").c_str(), nullptr, 10));
        const bool ok = hgb::move_to_dest(require(opts, cmd, "--src"), require(opts, cmd, "--dst"), buf);
        std::printf("{\"ok\":%s,\"cmd\":\"path-move\"}\n", ok ? "true" : "false");
        return ok ? 0 : 1;
    }

    fail(cmd, "unknown command: " + cmd);
}
