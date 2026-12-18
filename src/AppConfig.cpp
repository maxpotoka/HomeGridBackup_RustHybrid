#include "AppConfig.h"

#include <QDir>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QFileInfo>
#include <QStandardPaths>

static QString secureDir() {
    return QDir::home().filePath(".backup_hgm");
}

AppConfig loadAppConfig() {
    AppConfig c;
    c.backupDir = QDir::home().filePath("BackupHGM");
    c.clientToken = "pK5hquN9wdrSgIr55FR0WyL16qnpC_cEf1Y6jUjyd14";

    QFile env(secureDir() + "/.env");
    if (env.open(QIODevice::ReadOnly)) {
        while (!env.atEnd()) {
            QByteArray line = env.readLine().trimmed();
            int pos = line.indexOf('=');
            if (pos < 1) continue;
            QByteArray key = line.left(pos).trimmed().toLower();
            QByteArray value = line.mid(pos + 1).trimmed();
            if (key == "login_pin") c.loginPin = QString::fromUtf8(value);
            if (key == "editor_pin") c.editorPin = QString::fromUtf8(value);
            if (key == "session_token") c.sessionToken = QString::fromUtf8(value);
            if (key == "client_token") c.clientToken = QString::fromUtf8(value);
        }
    }

    QFile file(secureDir() + "/config.json");
    if (!file.open(QIODevice::ReadOnly)) return c;
    QJsonObject o = QJsonDocument::fromJson(file.readAll()).object();
    c.server = o.value("server").toString();
    c.backupDir = o.value("backup_dir").toString(c.backupDir);
    c.mirrorDir = o.value("mirror_dir").toString();
    c.networkDir = o.value("net_dir").toString();
    c.logsDir = o.value("logs_dir").toString();
    c.language = o.value("lang").toString("en");
    c.theme = o.value("theme").toString("dark");
    c.cloudRemote = o.value("cloud_remote").toString("pcloud");
    c.cloudPath = o.value("cloud_path").toString("HomeGridBackup");
    c.archiveFormat = o.value("archive_format").toString("auto");
    c.localEnabled = o.value("local_enabled").toBool(true);
    c.mirrorEnabled = o.value("mirror_enabled").toBool(false);
    c.networkEnabled = o.value("net_enabled").toBool(false);
    c.cloudEnabled = o.value("cloud_enabled").toBool(false);
    c.trayEnabled = o.value("tray_enabled").toBool(true);
    c.minimizeToTray = o.value("minimize_to_tray").toBool(true);
    c.keepLast = o.value("keep_last_count").toInt(5);
    c.scheduleTime = o.value("sched_time").toString("03:00");
    c.deleteMode = o.value("delete_mode").toString("trash");
    c.downloadLimit = o.value("download_limit").toString("unlimited");
    c.uiScale = o.value("ui_scale").toString("auto");
    c.copyBufferKb = o.value("copy_buf_kb").toInt(1024);
    c.dlChunkMb = o.value("dl_chunk_mb").toInt(0);
    c.operationHistory = o.value("op_history").toArray();
    return c;
}

bool saveAppConfig(const AppConfig& c) {
    QDir().mkpath(secureDir());
    QJsonObject o;
    o["server"] = c.server;
    o["backup_dir"] = c.backupDir;
    o["mirror_dir"] = c.mirrorDir;
    o["net_dir"] = c.networkDir;
    o["logs_dir"] = c.logsDir;
    o["lang"] = c.language;
    o["theme"] = c.theme;
    o["cloud_remote"] = c.cloudRemote;
    o["cloud_path"] = c.cloudPath;
    o["archive_format"] = c.archiveFormat;
    o["local_enabled"] = c.localEnabled;
    o["mirror_enabled"] = c.mirrorEnabled;
    o["net_enabled"] = c.networkEnabled;
    o["cloud_enabled"] = c.cloudEnabled;
    o["tray_enabled"] = c.trayEnabled;
    o["minimize_to_tray"] = c.minimizeToTray;
    o["keep_last_count"] = c.keepLast;
    o["sched_time"] = c.scheduleTime;
    o["delete_mode"] = c.deleteMode;
    o["download_limit"] = c.downloadLimit;
    o["ui_scale"] = c.uiScale;
    o["copy_buf_kb"] = c.copyBufferKb;
    o["dl_chunk_mb"] = c.dlChunkMb;
    o["op_history"] = c.operationHistory;

    QFile file(secureDir() + "/config.json");
    if (!file.open(QIODevice::WriteOnly | QIODevice::Truncate)) return false;
    file.write(QJsonDocument(o).toJson(QJsonDocument::Indented));

    QFile env(secureDir() + "/.env");
    if (env.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        env.write("# HomeGrid Backup\n");
        env.write("LOGIN_PIN=" + c.loginPin.toUtf8() + "\n");
        env.write("EDITOR_PIN=" + c.editorPin.toUtf8() + "\n");
        env.write("SESSION_TOKEN=" + c.sessionToken.toUtf8() + "\n");
        env.write("CLIENT_TOKEN=" + c.clientToken.toUtf8() + "\n");
    }
#ifndef Q_OS_WIN
    QFile::setPermissions(env.fileName(),
                          QFileDevice::ReadOwner |
                          QFileDevice::WriteOwner);
#endif
    return true;
}
