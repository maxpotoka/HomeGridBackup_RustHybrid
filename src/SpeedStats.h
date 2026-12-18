#pragma once

#include "AppConfig.h"

#include <QJsonArray>
#include <QString>

struct SpeedStats {
    bool submitted = false;
    bool cacheUsed = false;
    int samples = 0;
    QJsonArray rows;
    QString error;
};

SpeedStats submitAndFetchGlobalStats(
    AppConfig& config,
    const QString& scope = "ALL");
