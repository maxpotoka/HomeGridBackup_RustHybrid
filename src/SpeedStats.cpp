#include "SpeedStats.h"

#include <QDir>
#include <QEventLoop>
#include <QJsonDocument>
#include <QJsonObject>
#include <QNetworkAccessManager>
#include <QNetworkReply>
#include <QNetworkRequest>
#include <QStandardPaths>

static const QString D1_BASE =
    "https://homegrid-speed.anyk0995.workers.dev";

SpeedStats submitAndFetchGlobalStats(
    AppConfig& config,
    const QString& scope) {
    SpeedStats r;
    QString secure =
        QDir::home().filePath(".backup_hgm");
    QDir().mkpath(secure);
    QString cache = secure + "/d1_speed_cache.json";

    QNetworkAccessManager manager;
    QNetworkRequest request(
        QUrl(D1_BASE +
             "/stats?scope=" +
             (scope == "LAN" || scope == "Internet"
                  ? scope
                  : "ALL")));
    request.setHeader(QNetworkRequest::UserAgentHeader,
                      "HomeGridBackupCpp/5.0");
    request.setRawHeader("Accept", "application/json");
    QNetworkReply* reply = manager.get(request);
    QEventLoop loop;
    QObject::connect(
        reply, &QNetworkReply::finished, &loop, &QEventLoop::quit);
    loop.exec();

    QByteArray body = reply->readAll();
    if (reply->error() == QNetworkReply::NoError) {
        QJsonObject o =
            QJsonDocument::fromJson(body).object();
        QJsonArray rows =
            o.value("samples").toArray();
        if (rows.isEmpty())
            rows = o.value("summary").toArray();
        if (rows.isEmpty())
            rows = o.value("rows").toArray();
        r.rows = rows;
        r.samples = rows.size();
        QFile cacheFile(cache);
        if (cacheFile.open(QIODevice::WriteOnly |
                           QIODevice::Truncate))
            cacheFile.write(
                QJsonDocument(o).toJson(
                    QJsonDocument::Indented));
        reply->deleteLater();
        return r;
    }

    r.error = reply->errorString();
    reply->deleteLater();
    QFile cacheFile(cache);
    if (cacheFile.open(QIODevice::ReadOnly)) {
        QJsonObject o =
            QJsonDocument::fromJson(
                cacheFile.readAll()).object();
        r.rows = o.value("samples").toArray();
        if (r.rows.isEmpty())
            r.rows = o.value("summary").toArray();
        if (r.rows.isEmpty())
            r.rows = o.value("rows").toArray();
        r.cacheUsed = true;
        r.samples = r.rows.size();
    }
    return r;
}
