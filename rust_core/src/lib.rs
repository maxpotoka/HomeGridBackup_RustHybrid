//! Native I/O core for HomeGrid Backup.
//!
//! Provides buffered file copy and streaming CRC32 + SHA-256 verification.
//! The Python side (`core/rust_bridge.py`) calls these through the `hgb-core`
//! CLI binary and transparently falls back to pure Python when the binary is
//! unavailable (e.g. unsupported platform / old Windows).

use crc32fast::Hasher as Crc32;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::fs::File;
use std::io::{Read, Write};
use std::path::Path;
use std::time::Instant;

pub const DEFAULT_BUF_SIZE: usize = 4 * 1024 * 1024;
pub const MIN_BUF_SIZE: usize = 32 * 1024;
pub const MAX_BUF_SIZE: usize = 16 * 1024 * 1024;

/// Clamp a requested buffer size (bytes) into a safe range.
pub fn normalize_buf_size(requested: Option<u64>) -> usize {
    match requested {
        Some(v) if v > 0 => {
            let v = usize::try_from(v).unwrap_or(usize::MAX);
            v.clamp(MIN_BUF_SIZE, MAX_BUF_SIZE)
        }
        _ => DEFAULT_BUF_SIZE,
    }
}

#[derive(Debug, Serialize)]
pub struct CopyReport {
    pub ok: bool,
    pub cmd: &'static str,
    pub bytes: u64,
    pub elapsed_sec: f64,
    pub buf_size: usize,
}

#[derive(Debug, Serialize)]
pub struct VerifyReport {
    pub ok: bool,
    pub cmd: &'static str,
    pub path: String,
    pub bytes: u64,
    pub crc32: String,
    pub sha256: String,
    pub elapsed_sec: f64,
    pub buf_size: usize,
}

fn hex_lower(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        out.push(HEX[(b >> 4) as usize] as char);
        out.push(HEX[(b & 0x0f) as usize] as char);
    }
    out
}

/// Copy `src` to `dst` with a large read/write buffer.
///
/// `dst` is created or truncated. Permissions/timestamps are left to the
/// caller (Python applies `shutil.copystat` afterwards, matching the legacy
/// pure-Python implementation).
pub fn copy_file(src: &Path, dst: &Path, buf_size: usize) -> Result<CopyReport, String> {
    let buf_size = if buf_size == 0 {
        DEFAULT_BUF_SIZE
    } else {
        buf_size.clamp(MIN_BUF_SIZE, MAX_BUF_SIZE)
    };
    let started = Instant::now();
    let mut input = File::open(src).map_err(|e| format!("open src {}: {}", src.display(), e))?;
    let mut output =
        File::create(dst).map_err(|e| format!("create dst {}: {}", dst.display(), e))?;

    let mut buf = vec![0u8; buf_size];
    let mut total: u64 = 0;
    loop {
        let n = input
            .read(&mut buf)
            .map_err(|e| format!("read src {}: {}", src.display(), e))?;
        if n == 0 {
            break;
        }
        output
            .write_all(&buf[..n])
            .map_err(|e| format!("write dst {}: {}", dst.display(), e))?;
        total += n as u64;
    }
    output
        .flush()
        .map_err(|e| format!("flush dst {}: {}", dst.display(), e))?;

    Ok(CopyReport {
        ok: true,
        cmd: "copy",
        bytes: total,
        elapsed_sec: started.elapsed().as_secs_f64(),
        buf_size,
    })
}

/// Stream `path` once and compute CRC32 and SHA-256 simultaneously.
pub fn verify_file(path: &Path, buf_size: usize) -> Result<VerifyReport, String> {
    let buf_size = if buf_size == 0 {
        DEFAULT_BUF_SIZE
    } else {
        buf_size.clamp(MIN_BUF_SIZE, MAX_BUF_SIZE)
    };
    let started = Instant::now();
    let mut input =
        File::open(path).map_err(|e| format!("open {}: {}", path.display(), e))?;
    let mut buf = vec![0u8; buf_size];
    let mut sha = Sha256::new();
    let mut crc = Crc32::new();
    let mut total: u64 = 0;
    loop {
        let n = input
            .read(&mut buf)
            .map_err(|e| format!("read {}: {}", path.display(), e))?;
        if n == 0 {
            break;
        }
        sha.update(&buf[..n]);
        crc.update(&buf[..n]);
        total += n as u64;
    }
    let crc_val = crc.finalize();
    let sha_val = sha.finalize();
    Ok(VerifyReport {
        ok: true,
        cmd: "verify",
        path: path.display().to_string(),
        bytes: total,
        crc32: format!("{:08x}", crc_val),
        sha256: hex_lower(&sha_val),
        elapsed_sec: started.elapsed().as_secs_f64(),
        buf_size,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn temp_path(name: &str) -> std::path::PathBuf {
        let mut p = std::env::temp_dir();
        p.push(format!("hgb_core_test_{}_{}", std::process::id(), name));
        p
    }

    #[test]
    fn normalize_clamps_buffers() {
        assert_eq!(normalize_buf_size(None), DEFAULT_BUF_SIZE);
        assert_eq!(normalize_buf_size(Some(1)), MIN_BUF_SIZE);
        assert_eq!(normalize_buf_size(Some(u64::MAX)), MAX_BUF_SIZE);
        assert_eq!(normalize_buf_size(Some(1024 * 1024)), 1024 * 1024);
    }

    #[test]
    fn copy_and_verify_roundtrip() {
        let src = temp_path("src.bin");
        let dst = temp_path("dst.bin");
        let data: Vec<u8> = (0..200_000u32).map(|i| (i % 251) as u8).collect();
        {
            let mut f = File::create(&src).unwrap();
            f.write_all(&data).unwrap();
        }
        let rep = copy_file(&src, &dst, 32 * 1024).unwrap();
        assert_eq!(rep.bytes, data.len() as u64);
        assert_eq!(std::fs::read(&dst).unwrap(), data);

        let ver = verify_file(&src, 32 * 1024).unwrap();
        assert_eq!(ver.bytes, data.len() as u64);
        assert_eq!(ver.crc32.len(), 8);
        assert_eq!(ver.sha256.len(), 64);
        assert_eq!(ver.sha256, verify_file(&dst, 32 * 1024).unwrap().sha256);

        let _ = std::fs::remove_file(&src);
        let _ = std::fs::remove_file(&dst);
    }

    #[test]
    fn verify_known_vectors() {
        let p = temp_path("abc.txt");
        {
            let mut f = File::create(&p).unwrap();
            f.write_all(b"abc").unwrap();
        }
        let ver = verify_file(&p, 0).unwrap();
        // CRC32("abc") = 0x352441c2, SHA-256("abc") = ba7816bf...
        assert_eq!(ver.crc32, "352441c2");
        assert_eq!(
            ver.sha256,
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
        let _ = std::fs::remove_file(&p);
    }

    #[test]
    fn missing_file_returns_error() {
        let missing = temp_path("definitely_missing_12345.bin");
        let err = copy_file(&missing, &temp_path("out.bin"), 0).unwrap_err();
        assert!(err.contains("open src"), "{}", err);
        let err = verify_file(&missing, 0).unwrap_err();
        assert!(err.contains("open"), "{}", err);
    }
}
