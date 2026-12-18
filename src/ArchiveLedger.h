#pragma once

#include "AppConfig.h"

#include <QJsonObject>
#include <QString>

bool appendArchiveLedger(
    const AppConfig& config,
    const QString& event,
    const QJsonObject& fields);
