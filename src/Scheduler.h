#pragma once

#include "AppConfig.h"

#include <QString>

bool installScheduledBackup(const AppConfig& config,
                            const QString& timeHHMM,
                            QString* error);
bool removeScheduledBackup(QString* error);
