#pragma once

#include "AppConfig.h"

#include <QString>

struct BackupProgress {
    int percent = 0;
    QString stage;
};

using BackupProgressCallback =
    void (*)(void* context, const BackupProgress& progress);

bool runCppBackup(AppConfig& config,
                  void* context,
                  void (*logCallback)(void* context, const QString& text),
                  BackupProgressCallback progressCallback,
                  QString* error);
