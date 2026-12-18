#include "Recycle.h"

#include <QDir>
#include <QFile>
#include <QFileInfo>

bool removeToRecycleOrPermanent(
    const QString& path,
    const QString& deleteMode,
    QString* error) {
    if (!QFileInfo::exists(path)) return true;
    if (deleteMode == "direct" ||
        deleteMode == "permanent") {
        if (QFile::remove(path)) return true;
        if (error) *error = "Cannot remove " + path;
        return false;
    }

    QString parent = QFileInfo(path).absolutePath();
    QString trash = parent + "/.trash_hgm";
    QDir().mkpath(trash);
    QString destination =
        trash + "/" + QFileInfo(path).fileName();
    if (QFile::rename(path, destination)) return true;
    if (error) *error =
        "Cannot move " + path + " to recycle folder";
    return false;
}
