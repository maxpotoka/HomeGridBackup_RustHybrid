#include "hgb_i18n.h"

#include <algorithm>
#include <cstdint>
#include <unordered_map>
#include <utility>
#include <vector>

#include "i18n_tables.inc"

namespace hgb {
namespace {

using Cps = std::vector<std::uint32_t>;

// Decode UTF-8 into code points. Invalid bytes map to themselves.
Cps decode(const std::string& s) {
    Cps out;
    out.reserve(s.size());
    const std::size_t n = s.size();
    for (std::size_t i = 0; i < n;) {
        const unsigned char c = static_cast<unsigned char>(s[i]);
        std::uint32_t cp = c;
        std::size_t len = 1;
        if (c >= 0xF0 && i + 3 < n) {
            cp = ((c & 0x07u) << 18) | ((s[i + 1] & 0x3Fu) << 12) | ((s[i + 2] & 0x3Fu) << 6) |
                 (s[i + 3] & 0x3Fu);
            len = 4;
        } else if (c >= 0xE0 && i + 2 < n) {
            cp = ((c & 0x0Fu) << 12) | ((s[i + 1] & 0x3Fu) << 6) | (s[i + 2] & 0x3Fu);
            len = 3;
        } else if (c >= 0xC0 && i + 1 < n) {
            cp = ((c & 0x1Fu) << 6) | (s[i + 1] & 0x3Fu);
            len = 2;
        }
        out.push_back(cp);
        i += len;
    }
    return out;
}

std::string encode(const Cps& cps) {
    std::string out;
    out.reserve(cps.size());
    for (std::uint32_t cp : cps) {
        if (cp < 0x80) {
            out.push_back(static_cast<char>(cp));
        } else if (cp < 0x800) {
            out.push_back(static_cast<char>(0xC0 | (cp >> 6)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        } else if (cp < 0x10000) {
            out.push_back(static_cast<char>(0xE0 | (cp >> 12)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        } else {
            out.push_back(static_cast<char>(0xF0 | (cp >> 18)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 12) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        }
    }
    return out;
}

// Python \s for the cases that occur here (ASCII whitespace).
bool is_space(std::uint32_t c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f' || c == '\v';
}

bool is_digit(std::uint32_t c) { return c >= '0' && c <= '9'; }

std::size_t cp_count(const std::string& s) {
    std::size_t n = 0;
    for (unsigned char c : s)
        if ((c & 0xC0) != 0x80) ++n;
    return n;
}

// Like re.sub(r'[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]+\s*', '', txt) on Linux.
Cps strip_emoji(const Cps& in) {
    auto is_emoji = [](std::uint32_t cp) {
        return (cp >= 0x1F300 && cp <= 0x1FAFF) || (cp >= 0x2600 && cp <= 0x27BF) || cp == 0xFE0F;
    };
    Cps out;
    out.reserve(in.size());
    for (std::size_t i = 0; i < in.size();) {
        if (is_emoji(in[i])) {
            std::size_t j = i;
            while (j < in.size() && is_emoji(in[j])) ++j;
            while (j < in.size() && is_space(in[j])) ++j;
            i = j;
            continue;
        }
        out.push_back(in[i++]);
    }
    return out;
}

// Substring replacement engine: keys tried in order (longest first), first match wins,
// value taken from the last pair with that key (Python dict semantics).
struct SubstrEngine {
    std::vector<std::string> keys;
    std::unordered_map<std::string, std::string> values;
};

SubstrEngine build_engine(std::vector<std::pair<std::string, std::string>> pairs) {
    std::stable_sort(pairs.begin(), pairs.end(), [](const auto& x, const auto& y) {
        return cp_count(x.first) > cp_count(y.first);
    });
    SubstrEngine e;
    for (const auto& p : pairs) {
        e.keys.push_back(p.first);
        e.values[p.first] = p.second;
    }
    return e;
}

std::string substitute(const SubstrEngine& e, const std::string& text) {
    std::string out;
    out.reserve(text.size());
    std::size_t i = 0;
    while (i < text.size()) {
        bool matched = false;
        for (const auto& k : e.keys) {
            if (!k.empty() && text.compare(i, k.size(), k) == 0) {
                out += e.values.at(k);
                i += k.size();
                matched = true;
                break;
            }
        }
        if (!matched) out.push_back(text[i++]);
    }
    return out;
}

const SubstrEngine& engine_uk() {
    static const SubstrEngine e = [] {
        std::vector<std::pair<std::string, std::string>> pairs;
        for (const auto& p : kEnSubstr) {
            std::string en = p.b, uk = p.a;
            if (cp_count(en) >= 3) pairs.emplace_back(en, uk);
        }
        return build_engine(std::move(pairs));
    }();
    return e;
}

const SubstrEngine& engine_en() {
    static const SubstrEngine e = [] {
        std::vector<std::pair<std::string, std::string>> pairs;
        for (const auto& p : kEnSubstr) pairs.emplace_back(p.a, p.b);
        return build_engine(std::move(pairs));
    }();
    return e;
}

const std::unordered_map<std::string, std::string>& exact_en() {
    static const auto m = [] {
        std::unordered_map<std::string, std::string> r;
        for (const auto& p : kEnExact) r[p.a] = p.b;
        return r;
    }();
    return m;
}

const std::unordered_map<std::string, std::string>& exact_uk() {
    static const auto m = [] {
        std::unordered_map<std::string, std::string> r;
        for (const auto& p : kUkExact) r[p.a] = p.b;
        return r;
    }();
    return m;
}

// re.sub(r'(\d+)\s*хв\s*([\d.]+)\s*с(?![а-яіїєґA-Za-z])', r'\1m \2s', A)
Cps time_units_regex(const Cps& a) {
    const std::uint32_t kHv1 = 0x0445, kHv2 = 0x0432, kS = 0x0441;
    auto lookahead_forbidden = [](std::uint32_t c) {
        return (c >= 0x0430 && c <= 0x044F) || c == 0x0456 || c == 0x0457 || c == 0x0454 ||
               c == 0x0491 || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
    };
    Cps out;
    const std::size_t n = a.size();
    std::size_t i = 0;
    while (i < n) {
        std::size_t j = i;
        bool ok = false;
        std::size_t end = i;
        if (is_digit(a[i])) {
            while (j < n && is_digit(a[j])) ++j;
            const std::size_t g1_end = j;
            while (j < n && is_space(a[j])) ++j;
            if (j + 1 < n && a[j] == kHv1 && a[j + 1] == kHv2) {
                j += 2;
                while (j < n && is_space(a[j])) ++j;
                const std::size_t g2_start = j;
                std::size_t m = j;
                while (m < n && (is_digit(a[m]) || a[m] == '.')) ++m;
                if (m > j) {
                    std::size_t q = m;
                    while (q < n && is_space(a[q])) ++q;
                    if (q < n && a[q] == kS && !(q + 1 < n && lookahead_forbidden(a[q + 1]))) {
                        ok = true;
                        end = q + 1;
                        // Replacement r'\1m \2s': the two captured groups with literal text.
                        out.insert(out.end(), a.begin() + i, a.begin() + g1_end);
                        out.push_back('m');
                        out.push_back(' ');
                        out.insert(out.end(), a.begin() + g2_start, a.begin() + m);
                        out.push_back('s');
                    }
                }
            }
        }
        if (ok) {
            i = end;
        } else {
            out.push_back(a[i++]);
        }
    }
    return out;
}

// re.sub(r'(?<=\d)\s*с(?=(?:\s|$|\)|\.|,|\|))', ' s', A)
Cps seconds_suffix_regex(const Cps& a) {
    const std::uint32_t kS = 0x0441;
    Cps out;
    const std::size_t n = a.size();
    std::size_t i = 0;
    while (i < n) {
        bool ok = false;
        std::size_t end = i;
        if (i > 0 && is_digit(a[i - 1])) {
            std::size_t q = i;
            while (q < n && is_space(a[q])) ++q;
            if (q < n && a[q] == kS) {
                std::size_t r = q + 1;
                bool look = r == n || is_space(a[r]) || a[r] == ')' || a[r] == '.' ||
                            a[r] == ',' || a[r] == '|' || (r + 1 == n && a[r] == '\n');
                if (look) {
                    ok = true;
                    end = r;
                }
            }
        }
        if (ok) {
            out.push_back(' ');
            out.push_back('s');
            i = end;
        } else {
            out.push_back(a[i++]);
        }
    }
    return out;
}

}  // namespace

std::string tr(const std::string& text, const std::string& lang) {
    if (text.empty()) return text;

    Cps cps = decode(text);
#if defined(__linux__)
    cps = strip_emoji(cps);
#endif
    const std::string a = encode(cps);

    if (lang == "uk") {
        auto it = exact_uk().find(a);
        if (it != exact_uk().end()) return it->second;
        return substitute(engine_uk(), a);
    }

    auto it = exact_en().find(a);
    if (it != exact_en().end()) return it->second;
    std::string s = substitute(engine_en(), a);
    Cps r = time_units_regex(decode(s));
    r = seconds_suffix_regex(r);
    return encode(r);
}

}  // namespace hgb
