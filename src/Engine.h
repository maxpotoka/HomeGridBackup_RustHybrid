#pragma once

#include "AppConfig.h"

#include <QJsonObject>
#include <QMutex>
#include <QString>
#include <QStringList>
#include <atomic>

struct EngineState {
    AppConfig config;
    QString stage = "Ready";
    int progress = 0;
    bool running = false;
    QStringList logs;
    QString lastError;
};

class BackupEngine {
public:
    EngineState state;

    void setProgress(int percent, const QString& stage);
    void log(const QString& text);
    void setRunning(bool running);
    void load();
    void save() const;
    QJsonObject snapshot() const;

private:
    mutable QMutex mutex_;
};
