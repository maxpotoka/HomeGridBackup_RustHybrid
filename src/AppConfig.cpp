#include "AppConfig.h"

#include <QDateTime>
#include <QtGlobal>
#include <QProcessEnvironment>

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
    c.logsDir = o.value("logs_dir").toString();
    c.language = o.value("lang").toString("en");
    c.theme = o.value("theme").toString("dark");
    c.archiveFormat = o.value("archive_format").toString("auto");
    c.localEnabled = o.value("local_enabled").toBool(true);
    c.trayEnabled = o.value("tray_enabled").toBool(true);
    c.minimizeToTray = o.value("minimize_to_tray").toBool(true);
    c.keepLast = o.value("keep_last_count").toInt(5);
    c.dailyDays = o.value("daily_days").toInt(7);
    c.todayMax = o.value("today_max").toInt(2);
    c.weeklyCount = o.value("weekly_count").toInt(4);
    c.monthlyCount = o.value("monthly_count").toInt(12);
    c.yearlyCount = o.value("yearly_count").toInt(3);
    c.schedMissed = o.value("sched_missed").toBool(true);
    c.schedWake = o.value("sched_wake").toBool(false);
    c.minArchiveMb = o.value("stats_min_archive_mb").toDouble(0.0);
    c.minRatio = o.value("stats_min_ratio").toDouble(0.0);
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
    o["logs_dir"] = c.logsDir;
    o["lang"] = c.language;
    o["theme"] = c.theme;
    o["archive_format"] = c.archiveFormat;
    o["local_enabled"] = c.localEnabled;
    o["tray_enabled"] = c.trayEnabled;
    o["minimize_to_tray"] = c.minimizeToTray;
    o["keep_last_count"] = c.keepLast;
    o["sched_time"] = c.scheduleTime;
    o["daily_days"] = c.dailyDays;
    o["today_max"] = c.todayMax;
    o["weekly_count"] = c.weeklyCount;
    o["monthly_count"] = c.monthlyCount;
    o["yearly_count"] = c.yearlyCount;
    o["sched_missed"] = c.schedMissed;
    o["sched_wake"] = c.schedWake;
    o["stats_min_archive_mb"] = c.minArchiveMb;
    o["stats_min_ratio"] = c.minRatio;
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

QString effectiveLogsDir(const AppConfig& config) {
    if (!config.logsDir.trimmed().isEmpty()) return config.logsDir.trimmed();
#if defined(Q_OS_WIN)
    QString base = qEnvironmentVariable("LOCALAPPDATA");
    if (base.isEmpty()) base = QDir::home().filePath("AppData/Local");
    return QDir(base).filePath("HomeGridBackup/logs");
#elif defined(Q_OS_MAC)
    return QDir::home().filePath("Library/Logs/HomeGridBackup");
#else
    QString base = qEnvironmentVariable("XDG_STATE_HOME");
    if (base.isEmpty()) base = QDir::home().filePath(".local/state");
    return QDir(base).filePath("HomeGridBackup/logs");
#endif
}

QString backupLogPath(const AppConfig& config) {
    return QDir(effectiveLogsDir(config)).filePath("backup.log");
}

void appendFileLog(const AppConfig& config, const QString& text) {
    const QString dir = effectiveLogsDir(config);
    QDir().mkpath(dir);
    QFile file(QDir(dir).filePath("backup.log"));
    if (!file.open(QIODevice::Append | QIODevice::Text)) return;
    const QString line = "[" +
        QDateTime::currentDateTime().toString("yyyy-MM-dd HH:mm:ss") + "] " +
        text + "\n";
    file.write(line.toUtf8());
}
