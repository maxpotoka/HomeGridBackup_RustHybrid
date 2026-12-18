#include "Engine.h"

#include <QDateTime>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QMutexLocker>

void BackupEngine::setProgress(int percent, const QString& stage) {
    QMutexLocker lock(&mutex_);
    state.progress =
        qBound(0, percent, 100);
    state.stage = stage;
}

void BackupEngine::log(const QString& text) {
    QMutexLocker lock(&mutex_);
    QString line =
        "[" + QDateTime::currentDateTime()
                  .toString("HH:mm:ss") + "] " + text;
    state.logs.append(line);
    while (state.logs.size() > 400)
        state.logs.removeFirst();
}

void BackupEngine::setRunning(bool running) {
    QMutexLocker lock(&mutex_);
    state.running = running;
}

void BackupEngine::load() {
    QMutexLocker lock(&mutex_);
    state.config = loadAppConfig();
}

void BackupEngine::save() const {
    QMutexLocker lock(&mutex_);
    saveAppConfig(state.config);
}

QJsonObject BackupEngine::snapshot() const {
    QMutexLocker lock(&mutex_);
    QJsonObject o;
    o["stage"] = state.stage;
    o["progress"] = state.progress;
    o["running"] = state.running;
    o["last_error"] = state.lastError;
    QJsonArray logs;
    for (const QString& line : state.logs)
        logs.append(line);
    o["logs"] = logs;
    return o;
}
