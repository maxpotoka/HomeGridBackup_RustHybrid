#include "Scheduler.h"

#include <QDir>
#include <QFile>
#include <QProcess>
#include <QCoreApplication>

#ifdef Q_OS_WIN
#include <windows.h>
#endif

bool installScheduledBackup(const AppConfig& config,
                            const QString& timeHHMM,
                            QString* error) {
#ifdef Q_OS_MAC
    QString dir = QDir::home().filePath("Library/LaunchAgents");
    QDir().mkpath(dir);
    QString plist = dir + "/com.homegrid.backup.plist";
    int hour = timeHHMM.section(':', 0, 0).toInt();
    int minute = timeHHMM.section(':', 1, 1).toInt();
    QString exe = QDir::toNativeSeparators(QCoreApplication::applicationFilePath());
    QString content =
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
        "<plist version=\"1.0\"><dict>"
        "<key>Label</key><string>com.homegrid.backup</string>"
        "<key>ProgramArguments</key><array><string>" + exe +
        "</string><string>--hidden</string></array>"
        "<key>StartCalendarInterval</key><dict>"
        "<key>Hour</key><integer>" + QString::number(hour) +
        "</integer><key>Minute</key><integer>" + QString::number(minute) +
        "</integer></dict><key>RunAtLoad</key><false/>"
        "</dict></plist>";
    QFile file(plist);
    if (!file.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        *error = "Cannot create LaunchAgent";
        return false;
    }
    file.write(content.toUtf8());
    QProcess::execute("launchctl", {"load", "-w", plist});
    return true;
#elif defined(Q_OS_WIN)
    QString exe = QCoreApplication::applicationFilePath();
    QString args = "/Create /TN HomeGridBackup "
                   "/TR \"" + exe + " --hidden\" "
                   "/SC DAILY /ST " + timeHHMM + " /F";
    if (QProcess::execute("schtasks.exe", args.split(" ")) != 0) {
        *error = "Cannot create Windows scheduled task";
        return false;
    }
    return true;
#else
    QString exe = QDir::toNativeSeparators(
        QCoreApplication::applicationFilePath());
    QString command = "crontab";
    QString crontab =
        QString("%1 %2 %3 * * * %4 --silent\n")
            .arg(timeHHMM.section(':', 1, 1))
            .arg(timeHHMM.section(':', 0, 0))
            .arg("*")
            .arg(exe);
    QProcess proc;
    proc.start(command, {"-"});
    proc.write(crontab.toUtf8());
    proc.closeWriteChannel();
    proc.waitForFinished(10000);
    if (proc.exitCode() != 0) {
        *error = QString::fromUtf8(proc.readAllStandardError());
        return false;
    }
    return true;
#endif
}

bool removeScheduledBackup(QString* error) {
#ifdef Q_OS_MAC
    QString plist =
        QDir::home().filePath("Library/LaunchAgents/com.homegrid.backup.plist");
    QProcess::execute("launchctl", {"unload", "-w", plist});
    return QFile::remove(plist);
#elif defined(Q_OS_WIN)
    int code = QProcess::execute(
        "schtasks.exe",
        {"/Delete", "/TN", "HomeGridBackup", "/F"});
    if (code != 0) {
        *error = "Cannot remove Windows scheduled task";
        return false;
    }
    return true;
#else
    int code = QProcess::execute("crontab", {"-r"});
    if (code != 0) {
        *error = "Cannot remove Linux crontab";
        return false;
    }
    return true;
#endif
}
