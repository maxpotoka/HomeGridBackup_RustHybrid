#include "hgb_sched.h"

#include <cctype>
#include <cstdlib>
#include <vector>

namespace hgb {
namespace {

std::vector<std::string> split_colon(const std::string& s) {
    std::vector<std::string> out;
    std::string cur;
    for (char c : s) {
        if (c == ':') {
            out.push_back(cur);
            cur.clear();
        } else {
            cur.push_back(c);
        }
    }
    out.push_back(cur);
    return out;
}

// Python int(): optional sign, digits, surrounding whitespace allowed.
std::optional<int> py_int(const std::string& s) {
    std::size_t b = 0, e = s.size();
    while (b < e && std::isspace(static_cast<unsigned char>(s[b]))) ++b;
    while (e > b && std::isspace(static_cast<unsigned char>(s[e - 1]))) --e;
    if (b == e) return std::nullopt;
    std::size_t i = b;
    if (s[i] == '+' || s[i] == '-') ++i;
    if (i == e) return std::nullopt;
    for (std::size_t k = i; k < e; ++k)
        if (!std::isdigit(static_cast<unsigned char>(s[k]))) return std::nullopt;
    return std::atoi(s.substr(b, e - b).c_str());
}

}  // namespace

std::string xml_escape(const std::string& s) {
    std::string out;
    for (char c : s) {
        if (c == '&') out += "&amp;";
        else if (c == '<') out += "&lt;";
        else if (c == '>') out += "&gt;";
        else out.push_back(c);
    }
    return out;
}

std::optional<std::pair<int, int>> parse_hhmm(const std::string& time_str) {
    // Python: (time_str.split(':') + ['03','00'])[:2]  -- note "12" gives 12:03.
    std::vector<std::string> parts = split_colon(time_str);
    parts.push_back("03");
    parts.push_back("00");
    const auto hh = py_int(parts[0]);
    const auto mm = py_int(parts[1]);
    if (!hh || !mm) return std::nullopt;
    return std::make_pair(*hh, *mm);
}

std::string cron_line(int hh, int mm, const std::string& cmd, const std::string& display,
                      const std::string& dbus_addr) {
    std::string env = "DISPLAY=" + display + " ";
    if (!dbus_addr.empty()) env += "DBUS_SESSION_BUS_ADDRESS=\"" + dbus_addr + "\" ";
    return std::to_string(mm) + " " + std::to_string(hh) + " * * * " + env + cmd +
           " >/dev/null 2>&1 " + kSchedTag;
}

std::string desktop_entry(const std::string& cmd) {
    return "[Desktop Entry]\nType=Application\nName=HomeGrid Backup\nExec=" + cmd +
           "\nHidden=false\nNoDisplay=false\nX-GNOME-Autostart-enabled=true\n";
}

std::string launchagent_plist(const std::string& prog_args_xml, int hh, int mm) {
    return std::string("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
                       "<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://apple.com>\n"
                       "<plist version=\"1.0\">\n<dict>\n  <key>Label</key><string>com.homegrid.backup</string>\n"
                       "  <key>ProgramArguments</key>\n  <array>\n") +
           prog_args_xml + "\n  </array>\n  <key>StartCalendarInterval</key>\n  <dict>\n    <key>Hour</key><integer>" +
           std::to_string(hh) + "</integer>\n    <key>Minute</key><integer>" + std::to_string(mm) +
           "</integer>\n  </dict>\n  <key>RunAtLoad</key><false/>\n</dict>\n</plist>\n";
}

std::string task_xml(const std::string& start_dt, bool start_missed, bool wake, int prio,
                     const std::string& exe_path, const std::string& mode_flag,
                     const std::string& work_dir) {
    const std::string sl = "/";
    const std::string ns = "http:" + sl + sl + "schemas.microsoft.com" + sl + "windows" + sl + "2004" + sl + "02" +
                           sl + "mit" + sl + "task";
    const int p = prio < 2 ? 2 : (prio > 9 ? 9 : prio);
    // Python escapes only & and < for Command / WorkingDirectory.
    auto amp_lt = [](const std::string& s) {
        std::string o;
        for (char c : s) {
            if (c == '&') o += "&amp;";
            else if (c == '<') o += "&lt;";
            else o.push_back(c);
        }
        return o;
    };
    return "<?xml version=\"1.0\" encoding=\"UTF-16\"?>\n<Task version=\"1.2\" xmlns=\"" + ns + "\">\n" +
           "  <RegistrationInfo><Description>HomeGrid Backup Scheduled Task</Description></RegistrationInfo>\n" +
           "  <Triggers><CalendarTrigger><StartBoundary>" + start_dt +
           "</StartBoundary><Enabled>true</Enabled><ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay></CalendarTrigger></Triggers>\n" +
           "  <Principals><Principal id=\"Author\"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>\n" +
           "  <Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries><StopIfGoingOnBatteries>false</StopIfGoingOnBatteries><AllowHardTerminate>true</AllowHardTerminate><StartWhenAvailable>" +
           (start_missed ? "true" : "false") +
           "</StartWhenAvailable><RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable><AllowStartOnDemand>true</AllowStartOnDemand><Enabled>true</Enabled><Hidden>false</Hidden><RunOnlyIfIdle>false</RunOnlyIfIdle><WakeToRun>" +
           (wake ? "true" : "false") + "</WakeToRun><ExecutionTimeLimit>PT2H</ExecutionTimeLimit><Priority>" +
           std::to_string(p) + "</Priority></Settings>\n" +
           "  <Actions Context=\"Author\"><Exec><Command>" + amp_lt(exe_path) + "</Command><Arguments>" + mode_flag +
           "</Arguments><WorkingDirectory>" + amp_lt(work_dir) + "</WorkingDirectory></Exec></Actions>\n</Task>";
}

}  // namespace hgb
