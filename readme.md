# HomeGrid Backup C++ Edition

Нативная C++17/Qt5-версия приложения.

Сборка:

```bash
cmake -S . -B build
cmake --build build -j2
ctest --test-dir build --output-on-failure
```

Запуск:

```bash
./build/homegrid-backup-cpp --gui
./build/homegrid-backup-cpp --cli --server http://192.168.1.10:18899 --pin PIN
./build/homegrid-backup-cpp --verify /path/to/archive.zip
./build/homegrid-backup-cpp --copy source.zip copy.zip
```

**HomeGrid Backup** — нативный кроссплатформенный клиент для автоматического и ручного резервного копирования данных с сервера **HomeGrid Monitor** без использования браузера.

Поддерживает работу с графическим интерфейсом, в фоновом режиме с иконкой в системном трее и через консоль по расписанию на **Windows (7 / 10 / 11)**, **Linux (Ubuntu, Debian, MX Linux, antiX — 64-bit и 32-bit i386)**, **WSL2 / WSLg**, **macOS** и **Android**.

---

## Основные возможности

* **Автопоиск в локальной сети (LAN):** автоматическое сканирование активных подсетей с сохранением истории подключений.
* **Безопасность и изоляция секретов:** токены и PIN-коды (`LOGIN PIN`, `EDITOR PIN`) хранятся в системном хранилище (`keyring` / `libsecret` / Windows Credential Manager) или в защищённом файле `~/.backup_hgm/.env` (`chmod 0600`), а не в открытом `config.json`. Перед отправкой PIN выполняется двухэтапная проверка подлинности сервера.
* **Контроль целостности (CRC32 + SHA-256):** каждый скачанный ZIP-архив проверяется побайтно с буфером 1 МБ, рядом сохраняется контрольный файл `.sha256`. Встроенный инструмент анализа позволяет проверить все существующие архивы на диске.
* **Зеркалирование (Mirror):** автоматическое дублирование свежего архива и `.sha256` во вторую папку (например, на сетевой диск или внешний накопитель).
* **Кольцевая ротация копий:** хранение последних *N* архивов (по умолчанию 5) с возможностью защитить важные копии тегом `KEEP` и безопасным удалением устаревших файлов в Корзину.
* **Планировщик задач:** встроенная настройка ежедневного автозапуска через `schtasks` (Windows / WSL), `crontab` + `~/.config/autostart` (Linux) или `LaunchAgent` (macOS).
* **Адаптивный интерфейс и LITE-режим:** поддержка тёмной и светлой тем, автоматическое масштабирование под DPI экрана, а также ультралёгкий текстовый режим `LITE` для старых и маломощных ПК.

---

## Установка и запуск

Постоянные ссылки на актуальные сборки (страница **[Releases](https://github.com/releases)**):

### 1. Windows (7 / 10 / 11, x86 / x64)
1. Скачайте установщик по постоянной ссылке:
   * **Windows 10 / 11 (64-bit):** [`HomeGridBackup_Win10_x64_Setup.exe`](https://github.com/releases/download/win10-x64-latest/HomeGridBackup_Win10_x64_Setup.exe)
   * **Windows 7 / 10 / 11 (32-bit x86):** [`HomeGridBackup_Win7_x86_Setup.exe`](https://github.com/releases/download/win7-x86-latest/HomeGridBackup_Win7_x86_Setup.exe)
2. Запустите установщик и откройте **`HomeGridBackup.exe`**.
3. Для фонового запуска используйте `HomeGridBackup.exe --hidden`, для консольного — `HomeGridBackup.exe --cli`.

### 2. Ubuntu / Debian / Linux (64-bit x86_64)
1. Скачайте **[`homegrid-backup-ubuntu-x86_64.7z`](https://github.com/releases/download/ubuntu-x64-latest/homegrid-backup-ubuntu-x86_64.7z)** и распакуйте:
   ```bash
   7z x homegrid-backup-ubuntu-x86_64.7z
   chmod +x homegrid-backup install_shortcut.sh
   ```
2. Запустите программу:
   ```bash
   ./homegrid-backup
   ```
3. *(Опционально)* Создайте ярлык в меню приложений и на Рабочем столе:
   ```bash
   ./install_shortcut.sh
   ```

### 3. MX Linux / Debian / Старые ПК (32-bit i386 / i686)
Специальная сборка на базе `glibc 2.27` с поддержкой процессоров `i686` без AVX, совместимая с **MX Linux 32-bit**, **antiX**, **Debian 10+**, **Ubuntu 18.04+**, **Puppy Linux**:
1. Скачайте **[`homegrid-backup-linux-i386-legacy.7z`](https://github.com/releases/download/linux-32bit-latest/homegrid-backup-linux-i386-legacy.7z)** и распакуйте:
   ```bash
   7z x homegrid-backup-linux-i386-legacy.7z
   chmod +x install.sh
   ./install.sh
   ```

### 4. macOS (Intel x86_64)
1. Скачайте образ **[`HomeGridBackup_macOS_Intel.dmg`](https://github.com/releases/download/macos-intel-latest/HomeGridBackup_macOS_Intel.dmg)** (или архив **[`HomeGridBackup_macOS_Intel.7z`](https://github.com/releases/download/macos-intel-latest/HomeGridBackup_macOS_Intel.7z)**).
2. Откройте образ и запустите `Install HomeGridBackup.command`.

### 5. Запуск из исходного кода (Python 3.8+)
```bash
git clone https://github.com.git
cd HomeGridBackup
python3 main.py --gui
```
*(При первом запуске из исходников недостающие библиотеки `pillow`, `pystray`, `keyring`, `send2trash` устанавливаются автоматически).*

---

## Параметры командной строки (CLI)

| Флаг | Описание |
| :--- | :--- |
| `--gui` | Запуск графического интерфейса (режим по умолчанию при наличии дисплея). |
| `--cli` | Консольный режим: выполнение резервного копирования с выводом прогресса и логов в терминал. |
| `--silent` | Тихий консольный режим без интерактивных запросов с автозакрытием окна через 8 секунд после завершения. |
| `--hidden` | Полностью фоновый режим без окна (с иконкой в системном трее, если поддерживается средой). |
| `--no-clean` | Выполнить резервное копирование без автоматического удаления устаревших архивов. |
| `--lite` | Запуск графического интерфейса в облегчённом текстовом режиме (`LITE`). |

---

## Расположение файлов конфигурации и логов

Все рабочие файлы пользователя хранятся изолированно от папки с программой:
* `~/.backup_hgm/config.json` — основные настройки, история адресов серверов и журнал последних 25 операций.
* `~/.backup_hgm/.env` — резервное зашифрованное/изолированное хранилище токенов и PIN-кодов (`chmod 0600`), если системный `keyring` недоступен.
* `~/BackupHGM/` (по умолчанию) — каталог сохранения `.zip`-архивов, файлов `.sha256` и системного лога `backup.log`.

---

## Документация для разработчиков

* Подробная схема модулей, межпоточного взаимодействия и сборочных workflow: **[homegrid_backup_architecture.md](homegrid_backup_architecture.md)**.

---

## Гібридне Rust-ядро (опційно)

Тяжкі дискові операції (буферизоване копіювання архівів, потокова перевірка CRC32 + SHA-256) виконує нативний бінарник `hgb-core` із папки `rust_core/` через `core/rust_bridge.py`. Якщо бінарник відсутній або сталася помилка, програма автоматично повертається до чистої Python-реалізації — сумісність з Windows 7 x86 та Android зберігається.

- Збірка локально: `cargo build --release --manifest-path rust_core/Cargo.toml`
- Вимкнути Rust-ядро: змінна середовища `HGB_DISABLE_RUST_CORE=1`
- Явний шлях до бінарника: `HGB_RUST_CORE=/path/to/hgb-core`
- Деталі та протокол CLI: `rust_core/README.md`
- Складається автоматично в workflow Windows 10/11, Ubuntu та macOS; окремий workflow `build_rust_core.yml` збирає ядро для Windows x64, Linux x86_64, macOS x86_64.
