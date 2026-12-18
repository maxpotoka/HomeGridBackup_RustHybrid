#include "Benchmark.h"

#include <QDateTime>
#include <QElapsedTimer>
#include <QFile>
#include <QStandardPaths>
#include <QSysInfo>
#include <QtEndian>

#include <openssl/sha.h>
#include <zlib.h>

QJsonObject runLocalBenchmark(const QString& targetDir) {
    QByteArray block(1024 * 1024, 'A');
    const quint64 total = 32 * static_cast<quint64>(block.size());

    QElapsedTimer timer;
    timer.start();
    uLong crc = crc32(0L, Z_NULL, 0);
    SHA256_CTX sha;
    SHA256_Init(&sha);
    for (int i = 0; i < 32; ++i) {
        crc = crc32(
            crc,
            reinterpret_cast<const Bytef*>(block.constData()),
            static_cast<uInt>(block.size()));
        SHA256_Update(
            &sha,
            block.constData(),
            static_cast<size_t>(block.size()));
    }
    unsigned char digest[SHA256_DIGEST_LENGTH];
    SHA256_Final(digest, &sha);
    double shaSec = timer.nsecsElapsed() / 1000000000.0;

    QString dir =
        targetDir.isEmpty()
            ? QStandardPaths::writableLocation(
                  QStandardPaths::TempLocation)
            : targetDir;
    QString path = dir + "/.hgb_bench.tmp";
    QFile file(path);
    double writeMbs = 0.0;
    timer.restart();
    if (file.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        for (int i = 0; i < 32; ++i)
            file.write(block);
        file.flush();
        file.close();
        writeMbs =
            total / 1048576.0 /
            qMax(timer.nsecsElapsed() / 1000000000.0, 0.001);
    }

    double readMbs = 0.0;
    timer.restart();
    if (file.open(QIODevice::ReadOnly)) {
        while (!file.atEnd())
            file.read(1024 * 1024);
        file.close();
        readMbs =
            total / 1048576.0 /
            qMax(timer.nsecsElapsed() / 1000000000.0, 0.001);
    }
    file.remove();

    QJsonObject result;
    result["cpu_mbs"] =
        total / 1048576.0 /
        qMax(shaSec, 0.001);
    result["sha_mbs"] =
        total / 1048576.0 /
        qMax(shaSec, 0.001);
    result["disk_w_mbs"] = writeMbs;
    result["disk_r_mbs"] = readMbs;
    result["ts"] =
        QDateTime::currentMSecsSinceEpoch() / 1000.0;
    result["os_label"] = QSysInfo::prettyProductName();
    return result;
}
