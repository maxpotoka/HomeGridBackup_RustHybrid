# Changelog

- `cpp-5.0.1`: Window title and `--version` show the C++ build (`5.0.1-cpp`). Mirror copy and rclone/pcloud file-cloud sync removed; shared speed statistics kept. Server address rules ported from the Python client (default port 18899 for IP addresses, `homegridmonitor.com` for bare names). Requests to Serveo tunnel hosts add `serveo-skip-browser-warning=true`. Golden tests added (`tests/cpp/test_golden.cpp`).
- `cpp-native-core-5.0.0`: Added an initial C++17 Qt implementation with GUI/CLI entry points, compatible `config.json` storage, Qt Network API integration, buffered copy, CRC32/SHA-256 verification and CMake build.
- `cpp-native-modules-5.0.1`: Split C++ implementation into configuration, network, integrity, GFS, scheduler, cloud, tray, files and i18n modules; CLI and GUI now use the native C++ backup orchestrator.
- `cpp-full-desktop-android-5.0.2`: Added Qt settings/statistics/operations/analyzer/report dialogs, LAN scanning, single-instance protection, secret isolation in `.env`, operation history, Android manifest and C++ Android build workflow.
- `cpp-complete-legacy-removal-5.0.3`: Removed Python/Nuitka, Tkinter, Rust, legacy workflows and Python test modules; application, desktop UI, scheduler, network, reports, benchmark, recycle, cloud and Android entry are now C++/Qt with CMake builds.
- `cpp-desktop-only-5.0.4`: Removed Android build profile and manifest; C++ CI targets Ubuntu and Windows desktop only.

- `rust-hybrid-core-4.41.75`: Added optional native Rust I/O core (`rust_core/`, binary `hgb-core`) with buffered file copy and streaming CRC32 + SHA-256 verification, exposed to Python via `core/rust_bridge.py`. `_copy_file_buffered` in `core/backup.py` uses the native copy with transparent fallback to pure Python on any failure. Windows 10/11, Ubuntu and macOS workflows now build and bundle `hgb-core` (`build_rust_core.yml` adds standalone Rust CI artifacts); Windows 7 x86 and Android keep the Python fallback. Tests: `tests/test_rust_bridge.py`.

- `stage-elapsed-error-log-4.41.74`: Backup/verify/connect errors and warnings now include elapsed time since the current stage start (and total operation time), and warning/error lines are flushed immediately on Android TV. Stage seconds are written once at the end of the operation as a `[STAGE-END]` line; no periodic heartbeat writes, so log I/O does not slow down backup downloads (`core/engine.py`, `core/backup.py`, `core/network.py`, `mobile/android_app.py`, `tests/test_stage_elapsed_log.py`).

- `report-mockup-polish-4.41.65`: Backup Report dialog aligned to the mockup: hero title and meta lines slightly larger, footer actions restyled (Open Folder outline, Copy Report ghost, Done green) and auto-fit height kept (`gui/dialogs.py`).

- `dashboard-log-collapse-4.41.66`: Added collapse/expand toggle for the Backup log panel in the live dashboard (`gui/window.py`).

- `dashboard-log-toggle-click-4.41.67`: Fixed Backup log collapse/expand toggle; it now hides/shows the log area and changes panel layout (`gui/window.py`).

- `report-collapsible-compact-4.41.64`: Backup Report dialog is now compact: stages list and new "Technical details" block are collapsible (`gui/dialogs.py`).

- `dl-gauge-fast-response-4.41.57`: Reduced EMA inertia (0.65/0.35) and sampling interval (0.5s) for live `Copy/DL` speed gauge (`core/backup.py`).

## - 2026-12-08
- `report-center-source-server-4.41.63`: Centered the Source server line in the Backup Report header card (`gui/dialogs.py`).
- `realistic-wifi-ethernet-caps-4.41.61`: Calibrated real-world TCP/HTTP throughput limits and nominal thresholds for Wi-Fi 4/5/6 (35?50% of PHY with 1 Gbps router port cap) and Ethernet (93% of link rate) in Backup Report (`gui/dialogs.py`).
- `report-efficiency-caption-polish-4.41.60`: Replaced nested parentheses with clean comma-separated labels in the Network Efficiency caption of Backup Report (`gui/dialogs.py`).
- `sparkline-dynamic-y-zoom-4.41.59`: Added dynamic Y-axis lower-bound zoom to the main Storage & Analytics sparkline chart so small archive size changes are clearly visible unless fixed Y-scale is enabled (`gui/window.py`).
- `report-compression-and-tcp-limit-4.41.58`: Added archive compression ratio & savings display and clarified TCP/HTTP throughput limit vs Wi-Fi PHY link rate in Backup Report (`gui/dialogs.py`).
- `network-efficiency-card-fix-4.41.57`: Fixed NameError (`_base_nt`), dark-theme contrast, report title encoding, and `--lite` text fallback for the Network Efficiency block in Backup Report (`gui/dialogs.py`).
- `report-dialog-scroll-fit-4.41.56`: Enabled scrollable body and expanded default height for Backup Report so the Network Efficiency card and footer buttons fit cleanly (`gui/dialogs.py`).
- `packing-stage-pct-and-est-speed-4.41.55`: Split server progress across `copying` (0-25%), `history` (25-40%), and `packing` (40-96%) so Overall advances smoothly, and added estimated packing speed/percentage when server streams `zstd` without byte counters (`core/backup.py`).
- `server-lan-transport-speed-warn-4.41.55`: Parsed `lan_transport` / `lan_interface` from `/api/status`, displayed server network link in connection badge and Backup Report, and added smart nominal speed warnings in Backup Report and Work Speed (`core/network.py`, `core/backup.py`, `gui/window.py`, `gui/dialogs.py`, `gui/stats_view.py`).
- `smooth-packing-zstd-gauge-4.41.55`: Smoothed `live_pack_pct` during single-pass `packing` without byte progress, displayed `zstd...` on Packing gauge when `0.0 MB/s`, and placed Single chunk first in settings (`core/backup.py`, `gui/window.py`, `gui/dialogs.py`).
- `dl-single-chunk-default-4.41.55`: Changed default archive download mode (`dl_chunk_mb`) from 128 MB chunks to single chunk (`0`) in `core/config.py`, `core/backup.py`, and `gui/dialogs.py`.
- `monotonic-pack-progress-4.41.55`: Prevented `live_pack_pct` (and Overall gauge) from rolling backward when transitioning from smart devices history to `packing` (`core/backup.py`).
- `lockfile-perm-fallback-4.41.55`: Added stale lockfile chmod/removal and tempdir fallback in `_acquire_dest_lock` when root drive (`P:\`) denies `.hgb.lock` write (`core/backup.py`).
- `overall-progress-smart-history-4.41.55`: Updated `live_pack_pct` during smart devices history phase so the Overall gauge advances smoothly even without byte size in `core/backup.py`.
- `packing-speed-delta-fallback-4.41.55`: Added multi-key byte extraction, progress-based byte estimation, and smoothed delta speed calculation for server packing phase in `core/backup.py`.
- `en-i18n-chunk-bat-fix-4.41.55`: Localized chunk part/attempt labels in `core/backup.py` and added EN dictionary rules for `? ??? ?` and chunk labels in `core/i18n.py`.
- `smart-history-phase-ui-4.41.55`: Handled smart devices history phase without byte size (`indeterminate` progress, preserved `live_pack_mbs`, item counter display) in `core/backup.py` and `core/i18n.py`, added emulator test `tests/test_smart_history_phase.py`.
- `safe-error-logging-4.41.55`: Logged disk space check, archive size verification (fail-safe skip GFS rotation on error), and state commit errors in `core/backup.py` and `core/engine.py`.
