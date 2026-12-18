#pragma once

#include <QString>

bool removeToRecycleOrPermanent(
    const QString& path,
    const QString& deleteMode,
    QString* error);
