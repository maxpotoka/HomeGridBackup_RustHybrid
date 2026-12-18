// Secrets and server pins (C++ port of the secrets part of core/config.py).
// Secret keys live in the .env file; per-server PINs and tokens are kept in
// state["server_pins_json"] as a JSON object keyed by normalised server URL.
#pragma once

#include <map>
#include <string>

#include <nlohmann/json.hpp>

namespace hgb {

// Keys that are stored in .env / server_pins_json (core/config.py SECRET_KEYS).
extern const char* const kSecretKeys[5];

// Read the secret keys from a .env file. Missing or unreadable file gives {}.
std::map<std::string, std::string> read_env_secrets(const std::string& path);

// Write the secret keys to a .env file (atomic: temp file then rename).
bool write_env_secrets(const nlohmann::json& state, const std::string& path, std::string& err);

// Normalise a server URL for use as a pin key: strip, then remove trailing '!' and '/'.
std::string norm_srv_key(const std::string& url);

// Parsed server_pins_json as an object (empty object on any problem).
nlohmann::json get_server_pins_map(const nlohmann::json& state);

// Store the current login PIN, editor PIN and session token for a server.
void save_server_auth(nlohmann::json& state, const std::string& url);

// Load the stored PIN and token for a server into the state (empty if none).
void apply_server_auth(nlohmann::json& state, const std::string& url);

// Forget the stored PIN and token for a server.
void remove_server_auth(nlohmann::json& state, const std::string& url);

}  // namespace hgb
