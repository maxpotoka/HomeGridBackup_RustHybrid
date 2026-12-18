#include "Integrity.h"

#include <QCryptographicHash>
#include <QFile>
#include <cstdio>
#include <zlib.h>

IntegrityResult verifyIntegrity(const QString& path) {
    std::fprintf(stderr, "integrity: begin\n");
    IntegrityResult r;
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly)) {
        r.error = "Cannot open " + path;
        return r;
    }
    std::fprintf(stderr, "integrity: file opened\n");

    QCryptographicHash sha(QCryptographicHash::Sha256);
    std::fprintf(stderr, "integrity: hash created\n");
    uLong crc = crc32(0L, Z_NULL, 0);
    std::fprintf(stderr, "integrity: crc initialized\n");
    char buffer[1024 * 1024];
    quint64 total = 0;

    while (true) {
        qint64 n = file.read(buffer, sizeof(buffer));
        if (n <= 0) break;
        std::fprintf(stderr, "integrity: file read\n");
        sha.addData(buffer, static_cast<int>(n));
        std::fprintf(stderr, "integrity: hash updated\n");
        crc = crc32(crc, reinterpret_cast<const Bytef*>(buffer),
                    static_cast<uInt>(n));
        std::fprintf(stderr, "integrity: crc updated\n");
        total += static_cast<quint64>(n);
    }

    std::fprintf(stderr, "integrity: calculating result\n");
    const QByteArray digest = sha.result();
    std::fprintf(stderr, "integrity: hash finalized\n");
    r.ok = true;
    r.bytes = total;
    r.crc32 = QString("%1")
                  .arg(static_cast<uint>(crc), 8, 16, QLatin1Char('0'))
                  .toLower();
    r.sha256 = digest.toHex();
    std::fprintf(stderr, "integrity: result built\n");
    return r;
}

bool copyBuffered(const QString& source, const QString& destination,
                  quint64 bufferBytes) {
    QFile input(source);
    QFile output(destination);
    if (!input.open(QIODevice::ReadOnly)) return false;
    if (!output.open(QIODevice::WriteOnly | QIODevice::Truncate)) return false;

    QByteArray buffer(static_cast<int>(bufferBytes), '\0');
    while (true) {
        qint64 n = input.read(buffer.data(), buffer.size());
        if (n <= 0) break;
        if (output.write(buffer.constData(), n) != n) return false;
    }
    return output.flush();
}
