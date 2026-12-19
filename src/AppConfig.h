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
    QString logsDir;
    QString language = "en";
    QString theme = "dark";
    QString archiveFormat = "auto";
    QString scheduleTime = "03:00";
    QString deleteMode = "trash";
    QString downloadLimit = "unlimited";
    QString uiScale = "auto";
    int copyBufferKb = 1024;
    int dlChunkMb = 0;
    QJsonArray operationHistory;
    bool localEnabled = true;
    bool trayEnabled = true;
    bool minimizeToTray = true;
    bool noClean = false;
    int keepLast = 5;
    int dailyDays = 7;
    int todayMax = 2;
    int weeklyCount = 4;
    int monthlyCount = 12;
    int yearlyCount = 3;
    bool schedMissed = true;
    bool schedWake = false;
    double minArchiveMb = 0.0;
    double minRatio = 0.0;
};

AppConfig loadAppConfig();
bool saveAppConfig(const AppConfig& config);
