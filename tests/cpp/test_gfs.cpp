#include "AppConfig.h"
#include "Gfs.h"

#include <QCoreApplication>
#include <QDir>
#include <QFile>
#include <QTemporaryDir>

#include <chrono>
#include <filesystem>

namespace fs = std::filesystem;

static void makeArchive(const QString& dir, const QString& name, int hoursAgo) {
    const QString path = QDir(dir).filePath(name);
    QFile f(path);
    if (f.open(QIODevice::WriteOnly)) f.write("archive-data");
    f.close();
    QFile sha(path + ".sha256");
    if (sha.open(QIODevice::WriteOnly)) sha.write("deadbeef  " + name.toUtf8() + "\n");
    sha.close();
    fs::last_write_time(path.toStdString(),
        fs::file_time_type::clock::now() - std::chrono::hours(hoursAgo));
}

int main(int argc, char* argv[]) {
    QCoreApplication app(argc, argv);
    QTemporaryDir tmp;
    if (!tmp.isValid()) return 1;
    const QString dir = tmp.path();

    // Newest first: 0h, 1h, 2h, 3h, 4h, and an old KEEP-tagged archive.
    makeArchive(dir, "hgb_20260101_000000.zip", 0);
    makeArchive(dir, "hgb_20260102_000000.zip", 1);
    makeArchive(dir, "hgb_20260103_000000.zip", 2);
    makeArchive(dir, "hgb_20260104_000000.zip", 3);
    makeArchive(dir, "hgb_20260105_000000.zip", 4);
    makeArchive(dir, "hgb_KEEP_20250101_000000.zip", 100);

    AppConfig cfg;
    cfg.backupDir = dir;
    cfg.keepLast = 3;
    cfg.deleteMode = "direct";
    cfg.noClean = false;

    GfsPlan plan = applyGfsRetention(cfg);

    // Expect: 3 newest kept (0h,1h,2h), KEEP protected, 3 oldest removed.
    if (plan.removedCount != 2) return 2;
    if (plan.protectedCount != 1) return 3;
    if (!QFile::exists(QDir(dir).filePath("hgb_20260101_000000.zip"))) return 4;
    if (!QFile::exists(QDir(dir).filePath("hgb_20260102_000000.zip"))) return 5;
    if (!QFile::exists(QDir(dir).filePath("hgb_20260103_000000.zip"))) return 6;
    if (QFile::exists(QDir(dir).filePath("hgb_20260104_000000.zip"))) return 7;
    if (QFile::exists(QDir(dir).filePath("hgb_20260105_000000.zip.sha256"))) return 8;
    if (!QFile::exists(QDir(dir).filePath("hgb_KEEP_20250101_000000.zip"))) return 9;

    // noClean must not touch anything.
    cfg.noClean = true;
    GfsPlan none = applyGfsRetention(cfg);
    if (none.removedCount != 0) return 10;
    return 0;
}
