#include "Gfs.h"
#include "Recycle.h"

#include <QDir>
#include <QFileInfo>
#include <QList>
#include <QRegularExpression>
#include <QSet>
#include <algorithm>

GfsPlan applyGfsRetention(const AppConfig& config) {
    GfsPlan plan;
    if (config.noClean) return plan;

    QDir dir(config.backupDir);
    const QStringList names = dir.entryList(
        QStringList() << "hgb_*.zip" << "hgb_*.tar.zst" << "*KEEP*.zip" << "*KEEP*.tar.zst",
        QDir::Files, QDir::Time);

    const QRegularExpression keepRe("(^|_)KEEP(_|\\.)");
    QList<QFileInfo> all;  // newest first
    QSet<QString> seen;
    for (const QString& name : names) {
        if (seen.contains(name)) continue;
        seen.insert(name);
        all.append(QFileInfo(dir.filePath(name)));
    }

    // Size threshold: max(absolute MB, median of last 3 sizes * ratio).
    const double absBytes = config.minArchiveMb * 1048576.0;
    double threshold = absBytes;
    if (all.size() >= 3) {
        QList<qint64> last3;
        for (int i = 0; i < 3; ++i) last3 << all[i].size();
        std::sort(last3.begin(), last3.end());
        threshold = std::max(absBytes, double(last3[1]) * config.minRatio);
    }
    auto passesThreshold = [&](const QFileInfo& fi) {
        return threshold <= 0 || double(fi.size()) >= threshold;
    };

    QSet<QString> kept;
    for (const QFileInfo& fi : all) {
        if (keepRe.match(fi.fileName()).hasMatch()) {
            kept.insert(fi.absoluteFilePath());
            ++plan.protectedCount;
        }
    }
    int keepSlots = config.keepLast;
    if (!all.isEmpty() && !kept.contains(all[0].absoluteFilePath())) {
        kept.insert(all[0].absoluteFilePath());  // LATEST
        if (passesThreshold(all[0])) --keepSlots;
    }
    keepSlots = std::max(0, keepSlots);
    for (const QFileInfo& fi : all) {
        if (keepSlots <= 0) break;
        if (kept.contains(fi.absoluteFilePath())) continue;
        if (!passesThreshold(fi)) continue;
        kept.insert(fi.absoluteFilePath());
        --keepSlots;
    }
    plan.keptCount = kept.size();

    for (const QFileInfo& fi : all) {
        if (kept.contains(fi.absoluteFilePath())) continue;
        const qint64 size = fi.size();
        QString error;
        if (removeToRecycleOrPermanent(fi.absoluteFilePath(), config.deleteMode, &error)) {
            QFile::remove(fi.absoluteFilePath() + ".sha256");
            ++plan.removedCount;
            plan.removedBytes += size;
        }
    }
    return plan;
}
