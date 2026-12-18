// Scheduler text builders (C++ port of the pure parts of core/scheduler.py).
// Running schtasks / launchctl / crontab is NOT done here; these only build the text.
#pragma once

#include <optional>
#include <string>
#include <utility>

namespace hgb {

inline const char* kSchedTag = "# HomeGridBackup";

// Python: (time_str.split(':') + ['03','00'])[:2] then int(); returns nullopt on bad input.
std::optional<std::pair<int, int>> parse_hhmm(const std::string& time_str);

// Linux crontab line; env part mirrors DISPLAY / DBUS_SESSION_BUS_ADDRESS handling.
std::string cron_line(int hh, int mm, const std::string& cmd, const std::string& display,
                      const std::string& dbus_addr);

// XDG autostart .desktop body.
std::string desktop_entry(const std::string& cmd);

// macOS LaunchAgent plist (uses the same, slightly broken, DOCTYPE string as Python).
std::string launchagent_plist(const std::string& prog_args_xml, int hh, int mm);

// Windows Task Scheduler XML (UTF-8 text; Python writes it as UTF-16).
std::string task_xml(const std::string& start_dt, bool start_missed, bool wake, int prio,
                     const std::string& exe_path, const std::string& mode_flag,
                     const std::string& work_dir);

std::string xml_escape(const std::string& s);  // & < > only, like xml.sax.saxutils.escape

}  // namespace hgb
