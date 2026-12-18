# hgb-core (C++)

C++ port of `rust_core/`: buffered file copy and streaming CRC32 + SHA-256 verification.
Same CLI and JSON protocol as the Rust binary, so `core/rust_bridge.py` can use either.

## Dependencies

- CMake 3.16+, a C++17 compiler
- zlib (CRC32)
- OpenSSL (SHA-256, libcrypto)

## Build

    cmake -S cpp/hgb-core -B cpp/hgb-core/build -DCMAKE_BUILD_TYPE=Release
    cmake --build cpp/hgb-core/build -j

## Test

    PYTHONPATH=. python3 -m pytest tests/test_cpp_core.py

Tests are skipped if the binary is not built. Set `HGB_CPP_CORE` to point at a binary elsewhere.

## Status

Only the native I/O core is ported. The rest of the application is still Python.
