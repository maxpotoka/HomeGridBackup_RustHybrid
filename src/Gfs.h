#pragma once

#include "AppConfig.h"

#include <QString>

struct GfsPlan {
    int protectedCount = 0;
    int removedCount = 0;
};

GfsPlan applyGfsRetention(const AppConfig& config);
