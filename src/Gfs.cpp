#include "Gfs.h"

#include <QDir>
#include <QFileInfo>
#include <QList>
#include <algorithm>

GfsPlan applyGfsRetention(const AppConfig& config) {
    GfsPlan plan;
    if (config.noClean) return plan;

    QDir dir(config.backupDir);
    QStringList files = dir.entryList(
        QStringList() << "*.zip" << "*.tar.zst",
        QDir::Files, QDir::Time);

    QList<QFileInfo> archives;
    for (const QString& name : files) {
        QFileInfo info(dir.filePath(name));
        if (name.contains("_KEEP")) {
            ++plan.protectedCount;
            continue;
        }
        archives.append(info);
    }
    while (archives.size() > config.keepLast) {
        QFileInfo oldest = archives.takeLast();
        if (QDir().remove(oldest.absoluteFilePath())) {
            QFile::remove(oldest.absoluteFilePath() + ".sha256");
            ++plan.removedCount;
        }
    }
    return plan;
}
