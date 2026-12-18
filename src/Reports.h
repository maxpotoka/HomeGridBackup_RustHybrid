#pragma once

#include "AppConfig.h"

#include <QString>

struct ReportResult {
    bool ok = false;
    QString jsonlPath;
    QString textPath;
    QString csvPath;
    QString error;
};

ReportResult writeOperationReports(
    const AppConfig& config,
    const QString& operationId,
    const QJsonObject& operation);

bool syncNetworkReports(const AppConfig& config);
