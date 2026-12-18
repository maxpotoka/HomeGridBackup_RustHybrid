#pragma once

#include <QString>
#include <cstdint>

struct IntegrityResult {
    bool ok = false;
    quint64 bytes = 0;
    QString crc32;
    QString sha256;
    QString error;
};

void verifyIntegrity(const QString& path, IntegrityResult& result);
bool copyBuffered(const QString& source, const QString& destination,
                  quint64 bufferBytes = 1024 * 1024);
