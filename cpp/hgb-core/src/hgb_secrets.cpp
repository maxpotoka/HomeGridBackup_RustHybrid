#include "hgb_secrets.h"

#include <cstdio>
#include <fstream>
#include <sstream>
#include <system_error>
#include <filesystem>

namespace hgb {

using json = nlohmann::json;

const char* const kSecretKeys[5] = {"client_token", "session_token", "login_pin", "editor_pin",
                                    "server_pins_json"};

namespace {

bool is_secret_key(const std::string& k) {
    for (const char* s : kSecretKeys)
        if (k == s) return true;
    return false;
}

std::string strip_ws(const std::string& s) {
    std::size_t b = 0, e = s.size();
    while (b < e && std::isspace(static_cast<unsigned char>(s[b]))) ++b;
    while (e > b && std::isspace(static_cast<unsigned char>(s[e - 1]))) --e;
    return s.substr(b, e - b);
}

// Python s.strip(chars) for a set of single-byte characters.
std::string strip_chars(const std::string& s, const std::string& chars) {
    std::size_t b = 0, e = s.size();
    while (b < e && chars.find(s[b]) != std::string::npos) ++b;
    while (e > b && chars.find(s[e - 1]) != std::string::npos) --e;
    return s.substr(b, e - b);
}

std::string rstrip_char(std::string s, char c) {
    while (!s.empty() && s.back() == c) s.pop_back();
    return s;
}

// Python str(value or '').strip() for the value kinds stored in state.
std::string text_of(const json& state, const char* key) {
    if (!state.contains(key)) return "";
    const json& v = state[key];
    if (v.is_null()) return "";
    if (v.is_string()) return strip_ws(v.get<std::string>());
    if (v.is_boolean()) return strip_ws(v.get<bool>() ? "True" : "False");
    return strip_ws(v.dump());
}

std::string lower(std::string s) {
    for (auto& c : s) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    return s;
}

}  // namespace

std::map<std::string, std::string> read_env_secrets(const std::string& path) {
    std::map<std::string, std::string> out;
    std::ifstream in(path);
    if (!in) return out;
    std::string line;
    while (std::getline(in, line)) {
        line = strip_ws(line);
        if (line.empty() || line[0] == '#' || line.find('=') == std::string::npos) continue;
        const auto eq = line.find('=');
        const std::string key = lower(strip_ws(line.substr(0, eq)));
        if (is_secret_key(key)) {
            out[key] = strip_chars(strip_chars(strip_ws(line.substr(eq + 1)), "\""), "'");
        }
    }
    return out;
}

bool write_env_secrets(const json& state, const std::string& path, std::string& err) {
    namespace fs = std::filesystem;
    std::string body = "# HomeGrid Backup\n";
    for (const char* key : kSecretKeys) {
        std::string upper = key;
        for (auto& c : upper) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
        std::string value;
        if (state.contains(key) && state[key].is_string()) value = state[key].get<std::string>();
        body += upper + "=" + value + "\n";
    }
    const std::string tmp = path + ".tmp";
    {
        std::ofstream out(tmp, std::ios::binary | std::ios::trunc);
        if (!out) {
            err = "open " + tmp;
            return false;
        }
        out << body;
        if (!out) {
            err = "write " + tmp;
            return false;
        }
    }
    std::error_code ec;
    fs::rename(tmp, path, ec);
    if (ec) {
        fs::remove(tmp, ec);
        err = "rename " + tmp;
        return false;
    }
    return true;
}

std::string norm_srv_key(const std::string& url) {
    return rstrip_char(rstrip_char(strip_ws(url), '!'), '/');
}

json get_server_pins_map(const json& state) {
    if (!state.contains("server_pins_json") || !state["server_pins_json"].is_string()) return json::object();
    const std::string raw = state["server_pins_json"].get<std::string>();
    if (raw.empty()) return json::object();
    json d = json::parse(raw, nullptr, false);
    if (d.is_discarded() || !d.is_object()) return json::object();
    return d;
}

void save_server_auth(json& state, const std::string& url) {
    const std::string k = norm_srv_key(url);
    if (k.empty()) return;
    json m = get_server_pins_map(state);
    const std::string lp = text_of(state, "login_pin");
    const std::string ep = text_of(state, "editor_pin");
    const std::string st = text_of(state, "session_token");
    if (!lp.empty() || !ep.empty() || !st.empty()) {
        m[k] = json{{"lp", lp}, {"ep", ep}, {"st", st}};
    } else if (m.contains(k)) {
        m.erase(k);
    }
    state["server_pins_json"] = m.empty() ? std::string() : m.dump();
    state["dirty"] = true;
}

void apply_server_auth(json& state, const std::string& url) {
    const std::string k = norm_srv_key(url);
    const json m = get_server_pins_map(state);
    const bool found = !k.empty() && m.contains(k) && m[k].is_object();
    auto field = [&](const char* name) -> std::string {
        if (!found || !m[k].contains(name) || m[k][name].is_null()) return "";
        const json& v = m[k][name];
        if (v.is_string()) return v.get<std::string>();
        return v.dump();
    };
    state["login_pin"] = field("lp");
    state["editor_pin"] = field("ep");
    state["session_token"] = field("st");
}

void remove_server_auth(json& state, const std::string& url) {
    const std::string k = norm_srv_key(url);
    json m = get_server_pins_map(state);
    if (m.contains(k)) {
        m.erase(k);
        state["server_pins_json"] = m.empty() ? std::string() : m.dump();
        state["dirty"] = true;
    }
}

}  // namespace hgb
