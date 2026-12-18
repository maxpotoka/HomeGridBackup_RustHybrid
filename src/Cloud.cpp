#include "Cloud.h"

#include <QProcess>

CloudSyncResult syncCloud(const AppConfig& config,
                          const QString& archivePath) {
    CloudSyncResult r;
    if (!config.cloudEnabled) {
        r.ok = true;
        return r;
    }

    QString remote = config.cloudRemote.trimmed();
    QString path = config.cloudPath.trimmed();
    if (remote.isEmpty() || path.isEmpty()) {
        r.error = "Cloud remote or path is empty";
        return r;
    }

    QString destination = remote + ":" + path;
    if (archivePath.isEmpty()) {
        r.error = "Archive path is empty";
        return r;
    }

    QProcess process;
    process.setProcessChannelMode(QProcess::MergedChannels);
    process.start("rclone",
                  {"copy", "--sparse", "--progress",
                   archivePath, destination});
    if (!process.waitForStarted(5000)) {
        r.error = "rclone is not available";
        return r;
    }
    process.waitForFinished(3600000);
    if (process.exitCode() != 0) {
        r.error = QString::fromUtf8(process.readAllStandardOutput());
        if (r.error.isEmpty())
            r.error = "rclone synchronization failed";
        return r;
    }
    r.ok = true;
    return r;
}
