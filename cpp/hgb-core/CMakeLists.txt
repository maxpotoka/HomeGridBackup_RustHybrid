cmake_minimum_required(VERSION 3.16)
project(hgb_core VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(ZLIB REQUIRED)
find_package(OpenSSL REQUIRED)

include(FetchContent)
FetchContent_Declare(nlohmann_json
    URL https://github.com/nlohmann/json/releases/download/v3.11.3/json.tar.xz)
set(JSON_BuildTests OFF CACHE INTERNAL "")
FetchContent_MakeAvailable(nlohmann_json)

add_library(hgb_core_lib STATIC src/hgb_core.cpp src/hgb_gfs.cpp src/hgb_files.cpp src/hgb_i18n.cpp src/hgb_config.cpp src/hgb_secrets.cpp src/hgb_log.cpp src/hgb_sched.cpp src/hgb_netutil.cpp src/hgb_backup_local.cpp src/hgb_ledger.cpp src/hgb_pathutil.cpp)
target_include_directories(hgb_core_lib PUBLIC include)
target_link_libraries(hgb_core_lib PUBLIC ZLIB::ZLIB OpenSSL::Crypto nlohmann_json::nlohmann_json)

add_executable(hgb-core src/main.cpp)
target_link_libraries(hgb-core PRIVATE hgb_core_lib)

enable_testing()
add_test(NAME cli_smoke COMMAND hgb-core --version)
