#pragma once

#include "AppConfig.h"

#include <QString>

struct GfsPlan {
    int protectedCount = 0;
    int removedCount = 0;
    int keptCount = 0;
    qint64 removedBytes = 0;
};

// Retention plan matching core/gfs.py: KEEP-tagged archives are protected,
// the newest archive is LATEST, the rest of keepLast slots are RING, and
// archives below the size threshold are deleted.
GfsPlan applyGfsRetention(const AppConfig& config);
