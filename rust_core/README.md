# hgb-core — нативное Rust-ядро HomeGrid Backup (гибрид Rust + Python)

`hgb-core` — небольшой самодостаточный бинарник без внешних зависимостей времени выполнения,
который берёт на себя тяжёлый дисковый ввод-вывод:

- `copy` — буферизованное копирование файла с большим буфером (по умолчанию 4 МБ, 32 КБ…16 МБ);
- `verify` — потоковое вычисление CRC32 и SHA-256 за один проход.

Python-интерфейс (`core/rust_bridge.py`) вызывает бинарник через `subprocess`, а при его
отсутствии или любой ошибке **прозрачно откатывается на чистый Python**. Поэтому сборки без
Rust (Windows 7 x86, Android, запуск из исходников без собранного ядра) продолжают работать
как раньше.

## Протокол CLI

Каждый вызов печатает ровно одну JSON-строку в `stdout`:

```json
{"ok":true,"cmd":"copy","bytes":123456,"elapsed_sec":0.012,"buf_size":1048576}
```

```json
{"ok":true,"cmd":"verify","path":"archive.zip","bytes":123456,"crc32":"deadbeef","sha256":"...","elapsed_sec":0.05,"buf_size":4194304}
```

Ошибка: код возврата `1` и `{"ok":false,"cmd":"...","error":"..."}`.

Команды:

```
hgb-core --version
hgb-core copy   --src PATH --dst PATH [--buf-size BYTES]
hgb-core verify --path PATH [--buf-size BYTES]
```

## Переменные окружения Python-моста

| Переменная | Назначение |
|---|---|
| `HGB_RUST_CORE` | явный путь к бинарнику `hgb-core` |
| `HGB_DISABLE_RUST_CORE=1` | принудительно использовать Python-реализацию |
| `HGB_RUST_CORE_TIMEOUT` | таймаут одного вызова в секундах (по умолчанию 600) |

Поиск бинарника: `HGB_RUST_CORE`, затем `bin/` рядом с `core/`, корень проекта, папка
исполняемого файла и `bin/` рядом с ней, `sys._MEIPASS` (если есть), а также
`rust_core/target/{release,debug}/` для локальной разработки.

## Сборка и тесты

```bash
cargo test --release --manifest-path rust_core/Cargo.toml
cargo build --release --manifest-path rust_core/Cargo.toml
```

На Windows без Visual Studio Build Tools можно собрать GNU-тулчейном:

```powershell
rustup toolchain install stable-x86_64-pc-windows-gnu --profile minimal
cargo +stable-x86_64-pc-windows-gnu build --release --manifest-path rust_core\Cargo.toml
```

Готовый бинарник появится в `rust_core/target/release/` (`hgb-core` или `hgb-core.exe`).

## Где используется

- `core/backup.py` → `_copy_file_buffered` вызывает `core.rust_bridge.rust_copy_file`
  перед Python-циклом чтения/записи (используется при переносе архива в папку назначения,
  зеркальной копии и копировании в сетевую папку). `shutil.copystat` по-прежнему применяется
  на стороне Python.

## CI / GitHub Actions

- `.github/workflows/build_windows10.yml`, `build_ubuntu.yml`, `build_macos.yml` собирают
  `hgb-core` и кладут его в `bin/` итоговой сборки/установщика.
- `.github/workflows/build_rust_core.yml` собирает и тестирует ядро под Windows x64,
  Linux x86_64 и macOS x86_64 и выкладывает артефакты.
- `build_windows7.yml` и `build_android.yml` пока остаются на чистом Python-фолбэке:
  стабильный Rust не поддерживает Windows 7, а для Android нужна отдельная NDK-кросс-сборка.
