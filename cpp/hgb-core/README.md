# hgb-core (C++)

C++ port of `rust_core/`: buffered file copy and streaming CRC32 + SHA-256 verification.
Same CLI and JSON protocol as the Rust binary, so `core/rust_bridge.py` can use either.

## Dependencies

- CMake 3.16+, a C++17 compiler
- zlib (CRC32)
- OpenSSL (SHA-256, libcrypto)
- nlohmann/json 3.11.3 (fetched by CMake at configure time; needs network on first configure)

## Build

    cmake -S cpp/hgb-core -B cpp/hgb-core/build -DCMAKE_BUILD_TYPE=Release
    cmake --build cpp/hgb-core/build -j

## Test

    PYTHONPATH=. python3 -m pytest tests/test_cpp_core.py

Tests are skipped if the binary is not built. Set `HGB_CPP_CORE` to point at a binary elsewhere.

## Status

Ported so far: copy/verify, GFS rotation planner, file helpers, i18n tables and tr(), and the config.json part of load_state. Also ported: .env secrets and server pins/auth helpers. Still to port: log subsystem, scheduler, network, cloud, backup engine, console and GUI. The rest of the application is still Python.

## Scope decisions

- File-cloud features (pCloud sync, cloud archive copies, cloud journal) are removed from the port and will not be ported.
- The shared speed-statistics database (`global_speed_optin`, `d1_use_cache`) is kept.
