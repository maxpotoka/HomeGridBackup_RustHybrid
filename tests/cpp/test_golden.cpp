// Golden tests: expected values were produced by the Python implementation
// (core/network.py normalize_server_url) and copied here.
#include "NetUtil.h"

#include <cstdio>
#include <string>
#include <utility>
#include <vector>

int main() {
    // {input, expected}
    const std::vector<std::pair<std::string, std::string>> cases = {
        {"192.168.1.5", "http://192.168.1.5:18899"},
        {"http://10.0.0.2:8080/", "http://10.0.0.2:8080"},
        {"https://h.example.com/", "https://h.example.com"},
        {"example.com", "https://example.com"},
        {"myhost", "https://myhost.homegridmonitor.com"},
        {"myhost:1234", "http://myhost:1234"},
        {"localhost:8080", "http://localhost:8080"},
        {"HTTP://MixedCase.Net:81/x", "http://mixedcase.net:81"},
        {"192.168.0.1", "http://192.168.0.1:18899"},
        {"anyk.homerdiid", "https://anyk.homegridmonitor.com"},
        {"https://myhost:443", "https://myhost:443"},
        {"host.lan:70000", "https://host.lan"},
    };

    // Tunnel warning skip: expected values follow the rule in NetUtil.cpp
    // (not a Python golden, the Python client never had this).
    const std::vector<std::pair<std::string, std::string>> tunnel = {
        {"https://daxtromn.serveousercontent.com/",
         "https://daxtromn.serveousercontent.com/?serveo-skip-browser-warning=true"},
        {"https://daxtromn.serveousercontent.com/api/auth/status?_t=1",
         "https://daxtromn.serveousercontent.com/api/auth/status?_t=1&serveo-skip-browser-warning=true"},
        {"https://serveo.net/x", "https://serveo.net/x?serveo-skip-browser-warning=true"},
        {"http://192.168.1.5:18899/", "http://192.168.1.5:18899/"},
        {"https://example.com/", "https://example.com/"},
        {"https://daxtromn.serveousercontent.com/?serveo-skip-browser-warning=true",
         "https://daxtromn.serveousercontent.com/?serveo-skip-browser-warning=true"},
    };

    int failed = 0;
    for (const auto& c : tunnel) {
        const std::string got = hgb::with_tunnel_skip(c.first);
        if (got != c.second) {
            std::fprintf(stderr, "tunnel(%s): got '%s', want '%s'\n",
                         c.first.c_str(), got.c_str(), c.second.c_str());
            ++failed;
        }
    }
    for (const auto& c : cases) {
        const std::string got = hgb::normalize_server_url(c.first).first;
        if (got != c.second) {
            std::fprintf(stderr, "normalize(%s): got '%s', want '%s'\n",
                         c.first.c_str(), got.c_str(), c.second.c_str());
            ++failed;
        }
    }
    if (failed) {
        std::fprintf(stderr, "%d golden case(s) failed\n", failed);
        return 1;
    }
    std::printf("%zu golden + %zu tunnel cases passed\n", cases.size(), tunnel.size());
    return 0;
}
