#include "Reports.h"

#include <QDir>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QStandardPaths>

static QString reportsDir(const AppConfig& config) {
    QString documents =
        QStandardPaths::writableLocation(
            QStandardPaths::DocumentsLocation);
    if (documents.isEmpty())
        documents = QDir::homePath();
    return documents + "/HomeGridBackup/reports";
}

ReportResult writeOperationReports(
    const AppConfig& config,
    const QString& operationId,
    const QJsonObject& operation) {
    ReportResult r;
    QString dir = reportsDir(config);
    QDir().mkpath(dir);
    QString jsonl = dir + "/" + operationId + ".jsonl";
    QFile file(jsonl);
    if (!file.open(QIODevice::WriteOnly | QIODevice::Append)) {
        r.error = "Cannot write operation report";
        return r;
    }
    file.write(QJsonDocument(operation).toJson(
                   QJsonDocument::Compact) + "\n");
    file.close();

    QString text = dir + "/HomeGridBackup.log";
    QFile textFile(text);
    if (textFile.open(QIODevice::WriteOnly | QIODevice::Append)) {
        textFile.write(
            operation.value("ts").toString().toUtf8() +
            " | " +
            operation.value("status").toString().toUtf8() +
            " | " +
            operation.value("archive").toString().toUtf8() +
            "\n");
    }

    r.ok = true;
    r.jsonlPath = jsonl;
    r.textPath = text;
    r.csvPath = dir + "/speed_journal.csv";
    QFile csv(r.csvPath);
    if (csv.open(QIODevice::WriteOnly | QIODevice::Append)) {
        if (csv.size() == 0)
            csv.write(
                "timestamp;status;archive;size_mb\n");
        csv.write(
            operation.value("ts").toString().toUtf8() + ";" +
            operation.value("status").toString().toUtf8() + ";" +
            operation.value("archive").toString().toUtf8() + ";" +
            QString::number(
                operation.value("size_mb").toDouble(), 'f', 2).toUtf8() +
            "\n");
    }
    return r;
}

bool syncNetworkReports(const AppConfig& config) {
    if (config.networkDir.isEmpty()) return false;
    QDir source(reportsDir(config));
    QDir target(config.networkDir);
    if (!target.mkpath(".HomeGridBackup-sources")) return false;
    QString dest =
        target.filePath(".HomeGridBackup-sources");
    for (const QFileInfo& info :
         source.entryInfoList(
             QStringList() << "*.jsonl" << "*.csv" << "*.log",
             QDir::Files)) {
        if (!QFile::copy(
                info.absoluteFilePath(),
                dest + "/" + info.fileName()))
            QFile::remove(dest + "/" + info.fileName());
    }
    return true;
}
