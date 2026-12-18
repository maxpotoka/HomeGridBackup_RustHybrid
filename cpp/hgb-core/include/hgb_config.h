// Application state (C++ port of core/config.py load_state, config.json part).
// Secrets (.env), server pins and the log subsystem are not ported yet.
#pragma once

#include <optional>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

namespace hgb {

// Build the effective state from the parsed config.json (if any), mirroring
// core/config.py load_state(): defaults first, then validated overrides.
// `home` is the user's home directory, `device_id` the default device id.
nlohmann::json load_state(const std::optional<nlohmann::json>& file, const std::string& home,
                          const std::string& device_id, const std::vector<std::string>& args);

}  // namespace hgb
