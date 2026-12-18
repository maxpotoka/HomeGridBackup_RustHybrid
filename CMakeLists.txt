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

if(ANDROID)
    add_library(homegrid-backup-cpp SHARED
        src/main.cpp
        src/AppConfig.cpp
        src/Integrity.cpp
        src/Network.cpp
        src/Gfs.cpp
        src/Scheduler.cpp
        src/Cloud.cpp
        src/I18n.cpp
        src/Files.cpp
        src/Tray.cpp
        src/Backup.cpp
        src/UiDialogs.cpp
        src/Engine.cpp
        src/Reports.cpp
        src/Recycle.cpp
        src/Benchmark.cpp
        src/ArchiveLedger.cpp
        src/SpeedStats.cpp
    )
    set_target_properties(homegrid-backup-cpp PROPERTIES
        QT_ANDROID_PACKAGE_SOURCE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/src/android"
    )
else()
    add_executable(homegrid-backup-cpp
    src/main.cpp
    src/AppConfig.cpp
    src/Integrity.cpp
    src/Network.cpp
    src/Gfs.cpp
    src/Scheduler.cpp
    src/Cloud.cpp
    src/I18n.cpp
    src/Files.cpp
    src/Tray.cpp
    src/Backup.cpp
    src/UiDialogs.cpp
    src/Engine.cpp
    src/Reports.cpp
    src/Recycle.cpp
    src/Benchmark.cpp
    src/ArchiveLedger.cpp
    src/SpeedStats.cpp
)
endif()

target_include_directories(homegrid-backup-cpp PRIVATE src)
target_link_libraries(homegrid-backup-cpp
    PRIVATE Qt5::Core Qt5::Gui Qt5::Widgets Qt5::Network
            OpenSSL::Crypto ZLIB::ZLIB
)

if(NOT ANDROID)
enable_testing()
add_executable(homegrid-backup-cpp-tests
    tests/cpp/test_modules.cpp
    src/AppConfig.cpp
    src/Integrity.cpp
    src/Gfs.cpp
)
target_include_directories(homegrid-backup-cpp-tests PRIVATE src)
target_link_libraries(homegrid-backup-cpp-tests
    PRIVATE Qt5::Core Qt5::Gui
            OpenSSL::Crypto ZLIB::ZLIB
)
add_test(NAME homegrid_backup_cpp_modules
         COMMAND homegrid-backup-cpp-tests)
endif()
