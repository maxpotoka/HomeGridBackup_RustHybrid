#include "Backup.h"

#include "Cloud.h"
#include "Gfs.h"
#include "Integrity.h"
#include "Network.h"
#include "ArchiveLedger.h"
#include "Reports.h"

#include <QDateTime>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonDocument>
#include <QJsonObject>
#include <QThread>
#include <QUuid>
#include <filesystem>

namespace {

void report(void* context, void (*logCallback)(void*, const QString&),
            const QString& text) {
    if (logCallback) logCallback(context, text);
}

void progress(void* context, BackupProgressCallback callback,
              int percent, const QString& stage) {
    if (!callback) return;
    BackupProgress p;
    p.percent = percent;
    p.stage = stage;
    callback(context, p);
}

}

bool runCppBackup(AppConfig& config,
                  void* context,
                  void (*logCallback)(void*, const QString&),
                  BackupProgressCallback progressCallback,
                  QString* error) {
    QString server = NetworkClient(&config).normalizeServer(config.server);
    if (server.isEmpty()) {
        *error = "Server address is required";
        return false;
    }

    QDir().mkpath(config.backupDir);
    NetworkClient http(&config);

    HttpResult status = http.request(
        QUrl(server + "/api/auth/status?_t=" +
             QString::number(QDateTime::currentMSecsSinceEpoch())),
        "GET");
    bool authenticated =
        status.ok && status.body.contains("\"authenticated\"") &&
        status.body.contains("true");

    if (!authenticated) {
        if (config.loginPin.isEmpty()) {
            *error = "LOGIN PIN is required";
            return false;
        }
        QJsonObject login;
        login["pin"] = config.loginPin;
        HttpResult auth = http.request(
            QUrl(server + "/api/auth/login"), "POST",
            QJsonDocument(login).toJson(QJsonDocument::Compact));
        if (!auth.ok) {
            *error = "Authorization failed: " + auth.error;
            return false;
        }
        report(context, logCallback, "Authorization successful.");
    } else {
        report(context, logCallback, "Active session confirmed.");
    }

    progress(context, progressCallback, 5, "Preparing server archive");
    QJsonObject payload;
    payload["format"] = "zip";
    HttpResult prepare = http.request(
        QUrl(server + "/api/migration/export/prepare?format=zip"),
        "POST",
        QJsonDocument(payload).toJson(QJsonDocument::Compact),
        true, 20000);
    if (!prepare.ok) {
        *error = "Archive preparation failed: " + prepare.error;
        return false;
    }

    QJsonObject prepared =
        QJsonDocument::fromJson(prepare.body).object();
    QString jobId = prepared.value("job_id").toString();
    if (jobId.isEmpty()) {
        *error = "Server did not return job_id";
        return false;
    }

    QJsonObject buildStatus;
    for (int attempt = 0; attempt < 300; ++attempt) {
        HttpResult build = http.request(
            QUrl(server +
                  "/api/migration/export/status?job_id=" + jobId),
            "GET", {}, true, 45000);
        if (!build.ok) {
            QThread::msleep(1500);
            continue;
        }
        buildStatus = QJsonDocument::fromJson(build.body).object();
        int pct = buildStatus.value("progress").toInt(0);
        progress(context, progressCallback,
                 5 + pct * 55 / 100,
                 "Server archive build");
        if (buildStatus.value("ok").toBool(false) &&
            (buildStatus.value("ready").toBool(false) ||
             buildStatus.value("phase").toString() == "ready"))
            break;
        QThread::msleep(1500);
    }
    if (!buildStatus.value("ok").toBool(false)) {
        *error = "Timed out while building the archive";
        return false;
    }

    progress(context, progressCallback, 65, "Downloading archive");
    QString stamp =
        QDateTime::currentDateTime().toString("yyyyMMdd_HHmmss");
    QString part =
        QDir(config.backupDir).filePath("hgb_" + stamp + ".zip.part");
    QString finalPath =
        QDir(config.backupDir).filePath("hgb_" + stamp + ".zip");

    QString downloadUrl = buildStatus.value("download_url").toString();
    QUrl url;
    if (!downloadUrl.isEmpty()) {
        url = downloadUrl.startsWith("http")
            ? QUrl(downloadUrl)
            : QUrl(server + downloadUrl);
    } else {
        QString token = buildStatus.value("download_token").toString();
        if (token.isEmpty()) token = config.clientToken;
        url = QUrl(server +
                   "/api/migration/export?_t=" +
                   QString::number(QDateTime::currentMSecsSinceEpoch()) +
                   "&job_id=" + jobId +
                   "&_download_token=" + token);
    }

    bool downloaded = http.download(
        url, part,
        [context, progressCallback](int pct, quint64, quint64) {
            progress(context, progressCallback,
                     65 + pct * 25 / 100,
                     "Downloading archive");
        });
    if (!downloaded) {
        *error = "Archive download failed";
        return false;
    }

    if (!QFile::rename(part, finalPath)) {
        *error = "Cannot finalize downloaded archive";
        return false;
    }
    progress(context, progressCallback, 92, "Verifying archive");
    IntegrityResult integrity;
    verifyIntegrity(finalPath, integrity);
    if (!integrity.ok) {
        *error = integrity.error;
        return false;
    }
    QFile sha(finalPath + ".sha256");
    if (sha.open(QIODevice::WriteOnly | QIODevice::Truncate))
        sha.write(integrity.sha256.toUtf8() + "\n");

    if (config.mirrorEnabled && !config.mirrorDir.isEmpty()) {
        QDir().mkpath(config.mirrorDir);
        QString name = QFileInfo(finalPath).fileName();
        QFile::copy(finalPath, QDir(config.mirrorDir).filePath(name));
        QFile::copy(finalPath + ".sha256",
                    QDir(config.mirrorDir).filePath(name + ".sha256"));
    }
    if (config.networkEnabled && !config.networkDir.isEmpty()) {
        QDir().mkpath(config.networkDir);
        QString name = QFileInfo(finalPath).fileName();
        QFile::copy(finalPath, QDir(config.networkDir).filePath(name));
        QFile::copy(finalPath + ".sha256",
                    QDir(config.networkDir).filePath(name + ".sha256"));
    }
    if (config.cloudEnabled) {
        CloudSyncResult cloud = syncCloud(config, finalPath);
        if (!cloud.ok) report(context, logCallback,
                              "Cloud sync warning: " + cloud.error);
    }

    applyGfsRetention(config);
    QJsonObject operation;
    operation["ts"] =
        QDateTime::currentDateTime().toString("yyyy-MM-dd HH:mm:ss");
    operation["status"] = "ok";
    operation["archive"] = finalPath;
    operation["size_mb"] =
        QFileInfo(finalPath).size() / 1048576.0;
    config.operationHistory.prepend(operation);
    while (config.operationHistory.size() > 25)
        config.operationHistory.removeLast();
    saveAppConfig(config);
    appendArchiveLedger(config, "archive_created", operation);
    writeOperationReports(
        config, QUuid::createUuid().toString(QUuid::WithoutBraces),
        operation);
    progress(context, progressCallback, 100, "Backup completed");
    report(context, logCallback, "Backup completed: " + finalPath);
    return true;
}
