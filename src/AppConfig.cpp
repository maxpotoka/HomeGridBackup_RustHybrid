#include "AppConfig.h"

#include <QDir>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>

static QString secureDir() {
    return QDir::home().filePath(".backup_hgm");
}

AppConfig loadAppConfig() {
    AppConfig c;
    c.backupDir = QDir::home().filePath("BackupHGM");
    c.clientToken = "pK5hquN9wdrSgIr55FR0WyL16qnpC_cEf1Y6jUjyd14";

    QFile file(secureDir() + "/config.json");
    if (!file.open(QIODevice::ReadOnly)) return c;
    QJsonObject o = QJsonDocument::fromJson(file.readAll()).object();
    c.server = o.value("server").toString();
    c.loginPin = o.value("login_pin").toString();
    c.editorPin = o.value("editor_pin").toString();
    c.sessionToken = o.value("session_token").toString();
    c.clientToken = o.value("client_token").toString(c.clientToken);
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
    return c;
}

bool saveAppConfig(const AppConfig& c) {
    QDir().mkpath(secureDir());
    QJsonObject o;
    o["server"] = c.server;
    o["login_pin"] = c.loginPin;
    o["editor_pin"] = c.editorPin;
    o["session_token"] = c.sessionToken;
    o["client_token"] = c.clientToken;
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

    QFile file(secureDir() + "/config.json");
    if (!file.open(QIODevice::WriteOnly | QIODevice::Truncate)) return false;
    file.write(QJsonDocument(o).toJson(QJsonDocument::Indented));
    return true;
}
