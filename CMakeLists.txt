cmake_minimum_required(VERSION 3.16)
project(HomeGridBackupCpp VERSION 5.0.1 LANGUAGES CXX)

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
    src/AppConfig.cpp
    src/Integrity.cpp
    src/Network.cpp
    src/Gfs.cpp
    src/Scheduler.cpp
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
    src/NetUtil.cpp
)

target_include_directories(homegrid-backup-cpp PRIVATE src)
target_link_libraries(homegrid-backup-cpp
    PRIVATE Qt5::Core Qt5::Gui Qt5::Widgets Qt5::Network
            OpenSSL::Crypto ZLIB::ZLIB
)

enable_testing()
add_executable(homegrid-backup-cpp-tests
    tests/cpp/test_modules.cpp
    src/AppConfig.cpp
    src/Integrity.cpp
    src/Gfs.cpp
    src/Recycle.cpp
)
target_include_directories(homegrid-backup-cpp-tests PRIVATE src)
target_link_libraries(homegrid-backup-cpp-tests
    PRIVATE Qt5::Core Qt5::Gui
            OpenSSL::Crypto ZLIB::ZLIB
)
add_test(NAME homegrid_backup_cpp_modules
         COMMAND homegrid-backup-cpp-tests)

add_executable(homegrid-backup-cpp-golden
    tests/cpp/test_golden.cpp
    src/NetUtil.cpp
)
target_include_directories(homegrid-backup-cpp-golden PRIVATE src)
add_executable(homegrid-backup-cpp-gfs
    tests/cpp/test_gfs.cpp
    src/AppConfig.cpp
    src/Gfs.cpp
    src/Recycle.cpp
)
target_include_directories(homegrid-backup-cpp-gfs PRIVATE src)
target_link_libraries(homegrid-backup-cpp-gfs PRIVATE Qt5::Core)
set_target_properties(homegrid-backup-cpp-gfs PROPERTIES CXX_STANDARD 17)
add_test(NAME homegrid_backup_cpp_gfs
         COMMAND homegrid-backup-cpp-gfs)

add_test(NAME homegrid_backup_cpp_golden
         COMMAND homegrid-backup-cpp-golden)
