//! `hgb-core` CLI entry point.
//!
//! Protocol: every invocation prints exactly one JSON line to stdout.
//! Success -> exit code 0, `{"ok":true,...}`.
//! Failure -> exit code 1, `{"ok":false,"cmd":"...","error":"..."}`.
//!
//! Commands:
//!   hgb-core copy   --src PATH --dst PATH [--buf-size BYTES]
//!   hgb-core verify --path PATH [--buf-size BYTES]
//!   hgb-core --version | --help

use hgb_core::{copy_file, normalize_buf_size, verify_file};
use std::env;
use std::ffi::OsString;
use std::path::PathBuf;
use std::process::ExitCode;

fn print_usage() {
    println!("hgb-core - native I/O core for HomeGrid Backup");
    println!("usage:");
    println!("  hgb-core copy   --src PATH --dst PATH [--buf-size BYTES]");
    println!("  hgb-core verify --path PATH [--buf-size BYTES]");
    println!("  hgb-core --version | --help");
}

fn opt_path(opts: &[(String, OsString)], name: &str) -> Option<PathBuf> {
    opts.iter()
        .find(|(k, _)| k == name)
        .map(|(_, v)| PathBuf::from(v))
}

fn parse_buf_size(opts: &[(String, OsString)]) -> Option<u64> {
    opts.iter().find(|(k, _)| k == "--buf-size").map(|(_, v)| {
        let raw = v.to_string_lossy();
        match raw.trim().parse::<u64>() {
            Ok(n) if n > 0 => n,
            _ => fail("parse", &format!("invalid --buf-size: {}", raw)),
        }
    })
}

fn fail(cmd: &str, msg: &str) -> ! {
    let payload = serde_json::json!({"ok": false, "cmd": cmd, "error": msg});
    println!("{}", payload);
    std::process::exit(1);
}

fn emit<T: serde::Serialize>(value: &T) {
    match serde_json::to_string(value) {
        Ok(line) => println!("{}", line),
        Err(e) => fail("serialize", &format!("json error: {}", e)),
    }
}

fn main() -> ExitCode {
    let mut it = env::args_os().skip(1);
    let first = match it.next() {
        Some(v) => v,
        None => {
            print_usage();
            return ExitCode::SUCCESS;
        }
    };
    let cmd = first.to_string_lossy().to_string();
    if cmd == "--help" || cmd == "-h" || cmd == "help" {
        print_usage();
        return ExitCode::SUCCESS;
    }
    if cmd == "--version" || cmd == "-V" {
        println!("hgb-core {}", env!("CARGO_PKG_VERSION"));
        return ExitCode::SUCCESS;
    }

    let mut opts: Vec<(String, OsString)> = Vec::new();
    while let Some(arg) = it.next() {
        let text = arg.to_string_lossy().to_string();
        if let Some(rest) = text.strip_prefix("--") {
            if let Some((key, val)) = rest.split_once('=') {
                opts.push((format!("--{}", key), OsString::from(val)));
            } else {
                let val = match it.next() {
                    Some(v) => v,
                    None => fail(&cmd, &format!("missing value for --{}", rest)),
                };
                opts.push((format!("--{}", rest), val));
            }
        } else {
            fail(&cmd, &format!("unexpected argument: {}", text));
        }
    }

    match cmd.as_str() {
        "copy" => {
            let buf = normalize_buf_size(parse_buf_size(&opts));
            let src = opt_path(&opts, "--src")
                .unwrap_or_else(|| fail(&cmd, "missing --src"));
            let dst = opt_path(&opts, "--dst")
                .unwrap_or_else(|| fail(&cmd, "missing --dst"));
            match copy_file(&src, &dst, buf) {
                Ok(rep) => {
                    emit(&rep);
                    ExitCode::SUCCESS
                }
                Err(e) => fail(&cmd, &e),
            }
        }
        "verify" => {
            let buf = normalize_buf_size(parse_buf_size(&opts));
            let path = opt_path(&opts, "--path")
                .unwrap_or_else(|| fail(&cmd, "missing --path"));
            match verify_file(&path, buf) {
                Ok(rep) => {
                    emit(&rep);
                    ExitCode::SUCCESS
                }
                Err(e) => fail(&cmd, &e),
            }
        }
        other => fail(other, "unknown command (use --help)"),
    }
}
