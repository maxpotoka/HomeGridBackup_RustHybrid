cmake_minimum_required(VERSION 3.16)
project(HomeGridBackupCpp VERSION 5.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(Qt5 REQUIRED COMPONENTS Core Gui Widgets Network)
find_package(OpenSSL REQUIRED)
find_package(ZLIB REQUIRED)

set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
set(CMAKE_AUTOUIC ON)

add_executable(homegrid-backup-cpp
    src/main.cpp
)

target_include_directories(homegrid-backup-cpp PRIVATE src)
target_link_libraries(homegrid-backup-cpp
    PRIVATE Qt5::Core Qt5::Gui Qt5::Widgets Qt5::Network
            OpenSSL::Crypto ZLIB::ZLIB
)
