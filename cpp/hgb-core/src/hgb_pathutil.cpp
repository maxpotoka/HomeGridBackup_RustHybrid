#include "hgb_pathutil.h"

#include <sys/stat.h>
#include <utime.h>

#include <algorithm>
#include <chrono>
#include <stdexcept>
#include <cctype>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <system_error>
#include <thread>
#include <vector>

namespace hgb {
namespace fs = std::filesystem;
namespace {

std::string lower_slash(const std::string& s) {
    std::string out;
    for (char c : s) {
        if (c == '\\') out.push_back('/');
        else out.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
    }
    return out;
}

// Python os.path.expanduser for "~" and "~/..." (other forms are left as-is).
std::string expand_user(const std::string& p) {
    if (p.empty() || p[0] != '~') return p;
    if (p.size() > 1 && p[1] != '/') return p;
    const char* home = std::getenv("HOME");
    if (!home || !*home) return p;
    return std::string(home) + p.substr(1);
}

bool contains_any(const std::string& hay, const std::vector<std::string>& needles) {
    for (const auto& n : needles)
        if (hay.find(n) != std::string::npos) return true;
    return false;
}

void copy_plain(const std::string& src, const std::string& dst, std::size_t buf) {
    std::ifstream in(src, std::ios::binary);
    if (!in) throw std::runtime_error("open " + src);
    std::ofstream out(dst, std::ios::binary | std::ios::trunc);
    if (!out) throw std::runtime_error("open " + dst);
    std::vector<char> block(buf);
    while (in) {
        in.read(block.data(), static_cast<std::streamsize>(block.size()));
        const std::streamsize n = in.gcount();
        if (n <= 0) break;
        out.write(block.data(), n);
    }
    out.close();
    // Python shutil.copystat: copy mtime (and atime).
    struct stat st{};
    if (::stat(src.c_str(), &st) == 0) {
        struct utimbuf t{st.st_atime, st.st_mtime};
        ::utime(dst.c_str(), &t);
    }
}

}  // namespace

std::size_t copy_buf_bytes(int copy_buf_kb, bool slow) {
    long long kb = copy_buf_kb;
    if (kb <= 0) kb = slow ? 4096 : 1024;
    const long long clamped = std::max<long long>(32768, std::min<long long>(65536, kb) * 1024);
    return static_cast<std::size_t>(clamped);
}

bool is_slow_or_cloud_path(const std::string& path_in) {
    if (path_in.empty()) return false;
    const std::string expanded = expand_user(path_in);
    // posixpath.normpath keeps exactly two leading slashes ("//x") but collapses three.
    const bool double_lead = expanded.size() >= 2 && expanded[0] == '/' && expanded[1] == '/' &&
                             !(expanded.size() >= 3 && expanded[2] == '/');
    const std::string norm = fs::path(expanded).lexically_normal().string();
    const std::string lo = lower_slash(norm);
    if (double_lead || norm.rfind(std::string(2, '\\'), 0) == 0 || lo.rfind("//", 0) == 0) return true;
    static const std::vector<std::string> kMarkers = {
        "/library/cloudstorage/", "/library/mobile documents/", "googledrive", "google-drive", "/run/user/",
        "google drive", "onedrive", "dropbox", "icloud", "pcloud", "nextcloud", "owncloud", "yandexdisk",
        "/gvfs/", "/volumes/", "/mnt/", "/media/"};
    return contains_any(lo, kMarkers);
}

bool move_to_dest(const std::string& src, const std::string& dst, std::size_t buf_size) {
    std::error_code ec;
    fs::rename(src, dst, ec);
    if (!ec) return true;
    const std::string tmp = dst + ".part";
    for (int attempt = 0; attempt < 3; ++attempt) {
        try {
            copy_plain(src, tmp, buf_size);
            if (fs::file_size(tmp) != fs::file_size(src)) throw std::runtime_error("copy size mismatch");
            fs::rename(tmp, dst);
            fs::remove(src, ec);
            return true;
        } catch (const std::exception&) {
            fs::remove(tmp, ec);
            if (attempt < 2) std::this_thread::sleep_for(std::chrono::milliseconds(static_cast<int>((1.5 + attempt * 2) * 1000)));
        }
    }
    return false;
}

}  // namespace hgb
