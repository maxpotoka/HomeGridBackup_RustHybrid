#include "ArchiveLedger.h"

#include <QDateTime>
#include <QDir>
#include <QFile>
#include <QJsonDocument>

bool appendArchiveLedger(
    const AppConfig& config,
    const QString& event,
    const QJsonObject& fields) {
    QString dir =
        config.logsDir.isEmpty()
            ? QDir::home().filePath(".local/state/HomeGridBackup/logs")
            : config.logsDir;
    QDir().mkpath(dir);
    QFile file(dir + "/archive_ledger.jsonl");
    if (!file.open(QIODevice::WriteOnly | QIODevice::Append))
        return false;

    QJsonObject record = fields;
    record["event"] = event;
    record["ts"] =
        QDateTime::currentDateTime().toString(
            Qt::ISODateWithMs);
    file.write(
        QJsonDocument(record).toJson(
            QJsonDocument::Compact) + "\n");
    return true;
}
