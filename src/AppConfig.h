#pragma once

#include <QString>
#include <QJsonArray>

struct AppConfig {
    QString server;
    QString loginPin;
    QString editorPin;
    QString sessionToken;
    QString clientToken;
    QString backupDir;
    QString mirrorDir;
    QString networkDir;
    QString logsDir;
    QString language = "en";
    QString theme = "dark";
    QString cloudRemote = "pcloud";
    QString cloudPath = "HomeGridBackup";
    QString archiveFormat = "auto";
    QString scheduleTime = "03:00";
    QString deleteMode = "trash";
    QString downloadLimit = "unlimited";
    QString uiScale = "auto";
    int copyBufferKb = 1024;
    int dlChunkMb = 0;
    QJsonArray operationHistory;
    bool localEnabled = true;
    bool mirrorEnabled = false;
    bool networkEnabled = false;
    bool cloudEnabled = false;
    bool trayEnabled = true;
    bool minimizeToTray = true;
    bool noClean = false;
    int keepLast = 5;
};

AppConfig loadAppConfig();
bool saveAppConfig(const AppConfig& config);
