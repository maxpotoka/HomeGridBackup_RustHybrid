#pragma once

#include "AppConfig.h"

#include <QString>

struct CloudSyncResult {
    bool ok = false;
    QString error;
};

CloudSyncResult syncCloud(const AppConfig& config,
                          const QString& archivePath);
