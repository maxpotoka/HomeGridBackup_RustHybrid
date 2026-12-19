#include "NetUtil.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <cstdlib>
#include <optional>
#include <vector>

namespace hgb {
namespace {

std::string lower(std::string s) {
    for (auto& c : s) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    return s;
}

std::string strip(const std::string& s) {
    std::size_t b = 0, e = s.size();
    while (b < e && std::isspace(static_cast<unsigned char>(s[b]))) ++b;
    while (e > b && std::isspace(static_cast<unsigned char>(s[e - 1]))) --e;
    return s.substr(b, e - b);
}

std::string rstrip_chars(std::string s, const std::string& chars) {
    while (!s.empty() && chars.find(s.back()) != std::string::npos) s.pop_back();
    return s;
}

// Minimal urlsplit: netloc exists only after "//" (as in Python). port_err mirrors
// Python's ValueError from .port (non-digit or out of range); port is the valid value.
struct Parts {
    std::string scheme;
    std::string netloc;
    std::string hostname;
    std::optional<long> port;
    bool port_err = false;
};

Parts split_url(const std::string& url) {
    Parts p;
    std::string rest = url;
    const auto colon = rest.find(':');
    if (colon != std::string::npos && colon > 0 && std::isalpha(static_cast<unsigned char>(rest[0]))) {
        bool ok = true;
        for (std::size_t i = 0; i < colon; ++i) {
            const unsigned char c = static_cast<unsigned char>(rest[i]);
            if (!(std::isalnum(c) || c == '+' || c == '-' || c == '.')) ok = false;
        }
        if (ok) {
            p.scheme = lower(rest.substr(0, colon));
            rest = rest.substr(colon + 1);
        }
    }
    if (rest.rfind("//", 0) != 0) return p;  // no netloc -> empty hostname
    rest = rest.substr(2);
    const auto end = rest.find_first_of("/?#");
    p.netloc = end == std::string::npos ? rest : rest.substr(0, end);
    std::string host = p.netloc;
    const auto at = host.rfind('@');
    if (at != std::string::npos) host = host.substr(at + 1);
    std::string port;
    bool has_port = false;
    if (!host.empty() && host[0] == '[') {
        const auto close = host.find(']');
        if (close == std::string::npos) {
            host = host.substr(1);
        } else {
            const std::string after = host.substr(close + 1);
            host = host.substr(1, close - 1);
            if (!after.empty() && after[0] == ':') {
                port = after.substr(1);
                has_port = true;
            }
        }
    } else {
        const auto pc = host.rfind(':');
        if (pc != std::string::npos) {
            port = host.substr(pc + 1);
            host = host.substr(0, pc);
            has_port = true;
        }
    }
    if (has_port && !port.empty()) {
        const bool digits = std::all_of(port.begin(), port.end(), [](char c) { return std::isdigit(static_cast<unsigned char>(c)); });
        const long v = digits ? std::strtol(port.c_str(), nullptr, 10) : -1;
        if (digits && v <= 65535) p.port = v;
        else p.port_err = true;
    }
    p.hostname = lower(host);
    return p;
}

bool is_ipv4_dotted(const std::string& s) {
    // Python regex ^\d{1,3}(\.\d{1,3}){3}$
    int groups = 0;
    std::size_t i = 0;
    while (true) {
        std::size_t start = i;
        while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i]))) ++i;
        const std::size_t n = i - start;
        if (n < 1 || n > 3) return false;
        ++groups;
        if (i == s.size()) break;
        if (s[i] != '.') return false;
        ++i;
    }
    return groups == 4;
}

std::optional<std::uint32_t> parse_ipv4(const std::string& s) {
    if (!is_ipv4_dotted(s)) return std::nullopt;
    std::uint32_t v = 0;
    std::size_t i = 0;
    for (int g = 0; g < 4; ++g) {
        int n = 0, val = 0;
        while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i]))) {
            val = val * 10 + (s[i] - '0');
            ++i;
            ++n;
        }
        if (val > 255) return std::nullopt;
        v = (v << 8) | static_cast<std::uint32_t>(val);
        if (g < 3) ++i;  // skip '.'
    }
    return v;
}

bool in_net(std::uint32_t ip, std::uint32_t net, int prefix) {
    const std::uint32_t mask = prefix == 0 ? 0 : (0xFFFFFFFFu << (32 - prefix));
    return (ip & mask) == (net & mask);
}

// Python ipaddress IPv4 is_private / is_loopback / is_link_local / is_reserved / is_multicast.
bool ipv4_not_public(std::uint32_t ip) {
    static const struct { std::uint32_t net; int prefix; } kNets[] = {
        {0x00000000u, 8},   // 0.0.0.0/8
        {0x0A000000u, 8},   // 10/8
        {0x7F000000u, 8},   // 127/8 loopback
        {0xA9FE0000u, 16},  // 169.254/16 link-local
        {0xAC100000u, 12},  // 172.16/12
        {0xC0000000u, 24},  // 192.0.0.0/24 (Python exempts .9 and .10; not reachable for real hosts here)
        {0xC0000200u, 24},  // 192.0.2/24
        {0xC0A80000u, 16},  // 192.168/16
        {0xC6120000u, 15},  // 198.18/15
        {0xC6336400u, 24},  // 198.51.100/24
        {0xCB007100u, 24},  // 203.0.113/24
        {0xE0000000u, 4},   // 224/4 multicast
        {0xF0000000u, 4},   // 240/4 reserved
        {0xFFFFFFFFu, 32},  // broadcast
    };
    for (const auto& n : kNets)
        if (in_net(ip, n.net, n.prefix)) return true;
    return false;
}

}  // namespace

std::string origin_key(const std::string& url) {
    const std::string u = strip(url);
    Parts p = split_url(u);
    std::string sc = p.scheme.empty() ? "http" : p.scheme;
    if (p.hostname.empty() || p.port_err) return "default";
    long pt = p.port ? *p.port : (sc == "https" ? 443 : 80);
    return sc + "://" + p.hostname + ":" + std::to_string(pt);
}

std::string fmt_link_speed(double mbps) {
    if (!(mbps > 0)) return "";
    if (mbps >= 1000 && std::fmod(std::trunc(mbps), 1000.0) == 0) {
        return std::to_string(static_cast<long long>(mbps) / 1000) + " Gbps";
    }
    // Python round() is half-to-even.
    return std::to_string(static_cast<long long>(std::nearbyint(mbps))) + " Mbps";
}

std::string classify_adapter(const std::string& name, const std::string& desc) {
    const std::string s = lower(name + " " + desc);
    const std::string n = lower(name);
    auto has = [&](std::initializer_list<const char*> keys) {
        for (const char* k : keys)
            if (s.find(k) != std::string::npos) return true;
        return false;
    };
    auto starts = [&](std::initializer_list<const char*> pre) {
        for (const char* p : pre)
            if (n.rfind(p, 0) == 0) return true;
        return false;
    };
    if (has({"wireguard", "openvpn", "zerotier", "tailscale", "wintun", "tap-", "tun", "vpn", "ppp", "cisco", "fortinet", "nordlynx"}) ||
        starts({"tun", "tap", "wg", "ppp"}))
        return "VPN";
    if (has({"wi-fi", "wifi", "wlan", "wireless", "802.11", "centrino", "ath", "iwlwifi", "rtw", "brcm"}) ||
        starts({"wl", "wlan", "wifi"}))
        return "Wi-Fi";
    if (has({"vethernet", "hyper-v", "wsl", "docker", "vmware", "virtualbox", "vbox", "loopback", "bridge"}) ||
        starts({"veth", "docker", "br-", "virbr", "lo"}))
        return "Virtual";
    if (has({"ethernet", "gigabit", "realtek", "intel(r) i2", "pcie gbe", "lan", "usb gbe"}) ||
        starts({"en", "eth", "em", "p2p"}))
        return "Ethernet";
    return "LAN";
}

std::pair<std::string, bool> normalize_server_url(const std::string& raw) {
    std::string a = strip(raw);
    const bool force_skip = a.find('!') != std::string::npos;
    {
        std::string b;
        for (char c : a)
            if (c != '!') b.push_back(c);
        a = rstrip_chars(strip(b), "/");
    }
    if (a.empty()) return {"", force_skip};
    if (lower(a) == "anyk.homerdiid" || lower(a) == "http://anyk.homerdiid" || lower(a) == "https://anyk.homerdiid")
        a = "anyk";
    const bool has_scheme_sep = a.find("://") != std::string::npos;
    if (!has_scheme_sep && a.find('.') == std::string::npos && a.find(':') == std::string::npos && lower(a) != "localhost")
        return {"https://" + a + ".homegridmonitor.com", force_skip};

    if (!(a.size() >= 7 && lower(a.substr(0, 7)) == "http://") && !(a.size() >= 8 && lower(a.substr(0, 8)) == "https://")) {
        const auto colon = a.find(':');
        const std::string first = colon == std::string::npos ? a : a.substr(0, colon);
        const bool ip = is_ipv4_dotted(first);
        a = (ip || first.find('.') == std::string::npos) ? "http://" + a : "https://" + a;
    }

    Parts d = split_url(a);
    if (d.hostname.empty()) return {"", force_skip};
    std::optional<long> prt = d.port;
    if (d.port_err) {
        const auto pc = d.netloc.rfind(':');
        std::string seg = pc == std::string::npos ? "" : d.netloc.substr(pc + 1);
        std::size_t k = 0;
        while (k < seg.size() && std::isdigit(static_cast<unsigned char>(seg[k]))) ++k;
        if (k > 0) prt = std::strtol(seg.substr(0, k).c_str(), nullptr, 10);
    }
    if (prt && *prt >= 1 && *prt <= 65535)
        return {d.scheme + "://" + d.hostname + ":" + std::to_string(*prt), force_skip};
    if (d.scheme == "https") return {"https://" + d.hostname, force_skip};
    if (is_ipv4_dotted(d.hostname) || d.hostname.find('.') == std::string::npos)
        return {"http://" + d.hostname + ":18899", force_skip};
    return {"http://" + d.hostname, force_skip};
}

bool is_internet_server(const std::string& url) {
    std::string u = rstrip_chars(strip(url), "!");
    u = rstrip_chars(u, "/");
    Parts p = split_url(strip(u));
    const std::string h = p.hostname;
    if (h.empty() || h == "localhost") return false;
    for (const char* suf : {".local", ".lan", ".home", ".internal"}) {
        const std::string sfx(suf);
        if (h.size() >= sfx.size() && h.compare(h.size() - sfx.size(), sfx.size(), sfx) == 0) return false;
    }
    if (auto ip = parse_ipv4(h)) return !ipv4_not_public(*ip);
    return h.find('.') != std::string::npos;
}

}  // namespace hgb

namespace hgb {

std::string with_tunnel_skip(const std::string& url) {
    const std::string param = "serveo-skip-browser-warning=true";
    Parts p = split_url(url);
    const bool tunnel = p.hostname == "serveo.net" ||
                        (p.hostname.size() > 22 &&
                         p.hostname.compare(p.hostname.size() - 22, 22, ".serveousercontent.com") == 0);
    if (!tunnel) return url;
    if (url.find(param) != std::string::npos) return url;
    const std::string sep = url.find('?') == std::string::npos ? "?" : "&";
    // Keep any #fragment at the end.
    const auto hash = url.find('#');
    if (hash == std::string::npos) return url + sep + param;
    return url.substr(0, hash) + sep + param + url.substr(hash);
}

}  // namespace hgb
