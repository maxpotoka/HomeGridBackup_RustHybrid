// Pure network helpers (C++ port of the offline parts of core/network.py).
// Sockets, HTTP, LAN scanning and adapter probing are not ported here.
#pragma once

#include <string>
#include <utility>

namespace hgb {

// "scheme://host:port" origin used as cookie-jar key; "default" when unknown.
std::string origin_key(const std::string& url);

// "1 Gbps" / "2500 Mbps"; empty when speed is unknown (<= 0 or not a number).
std::string fmt_link_speed(double mbps);

// VPN / Wi-Fi / Virtual / Ethernet / LAN classification by adapter name + description.
std::string classify_adapter(const std::string& name, const std::string& desc = "");

// Returns {normalized_url, force_skip}. Mirrors normalize_server_url().
std::pair<std::string, bool> normalize_server_url(const std::string& raw);

// Adds serveo-skip-browser-warning=true to URLs on Serveo tunnel hosts
// (serveo.net, *.serveousercontent.com). Other URLs are returned unchanged.
std::string with_tunnel_skip(const std::string& url);

// True when the host is a public address or a dotted public name.
bool is_internet_server(const std::string& url);

}  // namespace hgb
