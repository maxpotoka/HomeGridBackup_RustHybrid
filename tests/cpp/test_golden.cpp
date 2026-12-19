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

    int failed = 0;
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
    std::printf("%zu golden cases passed\n", cases.size());
    return 0;
}
