cmake_minimum_required(VERSION 3.16)
project(hgb_core VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(ZLIB REQUIRED)
find_package(OpenSSL REQUIRED)

add_library(hgb_core_lib STATIC src/hgb_core.cpp src/hgb_gfs.cpp src/hgb_files.cpp src/hgb_i18n.cpp)
target_include_directories(hgb_core_lib PUBLIC include)
target_link_libraries(hgb_core_lib PUBLIC ZLIB::ZLIB OpenSSL::Crypto)

add_executable(hgb-core src/main.cpp)
target_link_libraries(hgb-core PRIVATE hgb_core_lib)

enable_testing()
add_test(NAME cli_smoke COMMAND hgb-core --version)
