# HomeGrid Backup C++ Edition

Нативная реализация точек входа и базового бэкапа на C++17.

Модули C++: конфигурация, сеть/API, CRC32/SHA-256, GFS-ротация,
планировщик Windows/macOS/Linux, rclone-синхронизация, тре
и нативные файловые диалоги.

Полный desktop-набор включает настройки, журнал операций, статистику,
анализ GFS/SHA-256, отчёт, LAN-сканирование и защиту от повторного запуска.
Android-сборка имеет отдельный Qt-профиль и манифест в `src/android`.

## Сборка

```bash
sudo apt-get install qtbase5-dev libssl-dev zlib1g-dev
cmake -S . -B build
cmake --build build -j2
```

## Запуск

```bash
./build/homegrid-backup-cpp --gui
./build/homegrid-backup-cpp --cli --server http://192.168.1.10:18899 --pin PIN
./build/homegrid-backup-cpp --verify /path/to/archive.zip
./build/homegrid-backup-cpp --copy source.zip copy.zip
```
