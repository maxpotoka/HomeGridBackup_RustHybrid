#include "Network.h"

#include <QEventLoop>
#include <QFile>
#include <QNetworkCookie>
#include <QNetworkCookieJar>
#include <QNetworkReply>
#include <QNetworkRequest>
#include <QTimer>

NetworkClient::NetworkClient(AppConfig* config)
    : config_(config) {
    manager_.setCookieJar(new QNetworkCookieJar(&manager_));
}

QString NetworkClient::normalizeServer(QString server) const {
    server = server.trimmed();
    if (server.isEmpty()) return {};
    if (!server.contains("://")) server.prepend("http://");
    if (server.endsWith('/')) server.chop(1);
    return server;
}

HttpResult NetworkClient::request(const QUrl& url,
                                  const QByteArray& method,
                                  const QByteArray& body, bool json,
                                  int timeoutMs) {
    QNetworkRequest req(url);
    req.setHeader(QNetworkRequest::UserAgentHeader,
                  "HomeGridBackupCpp/5.0");
    req.setRawHeader("Accept", "application/json, text/html, */*");
    if (json)
        req.setHeader(QNetworkRequest::ContentTypeHeader,
                      "application/json");
    if (!config_->clientToken.isEmpty())
        req.setRawHeader("X-Client-Token",
                         config_->clientToken.toUtf8());
    if (!config_->sessionToken.isEmpty())
        req.setRawHeader("Cookie",
                         "homegrid_dash_session=" +
                         config_->sessionToken.toUtf8());

    QNetworkReply* reply = method == "POST"
        ? manager_.post(req, body)
        : manager_.get(req);
    QEventLoop loop;
    QTimer timer;
    timer.setSingleShot(true);
    QObject::connect(&timer, &QTimer::timeout, &loop, &QEventLoop::quit);
    QObject::connect(reply, &QNetworkReply::finished,
                     &loop, &QEventLoop::quit);
    timer.start(timeoutMs);
    loop.exec();
    if (timer.isActive()) timer.stop();
    else {
        reply->abort();
        reply->deleteLater();
        return {false, 0, {}, "Network timeout"};
    }

    HttpResult r;
    r.status =
        reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
    r.body = reply->readAll();
    r.ok = reply->error() == QNetworkReply::NoError &&
           r.status >= 200 && r.status < 400;
    r.error = reply->errorString();

    QList<QNetworkCookie> cookies =
        QNetworkCookie::parseCookies(reply->rawHeader("Set-Cookie"));
    for (const QNetworkCookie& cookie : cookies) {
        if (cookie.name() == "homegrid_dash_session")
            config_->sessionToken = QString::fromUtf8(cookie.value());
    }
    reply->deleteLater();
    return r;
}

bool NetworkClient::download(
    const QUrl& url, const QString& destination,
    std::function<void(int, quint64, quint64)> progress,
    int timeoutMs) {
    QNetworkRequest req(url);
    req.setHeader(QNetworkRequest::UserAgentHeader,
                  "HomeGridBackupCpp/5.0");
    if (!config_->sessionToken.isEmpty())
        req.setRawHeader("Cookie",
                         "homegrid_dash_session=" +
                         config_->sessionToken.toUtf8());

    QNetworkReply* reply = manager_.get(req);
    QFile file(destination);
    if (!file.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        reply->abort();
        reply->deleteLater();
        return false;
    }
    QObject::connect(reply, &QNetworkReply::downloadProgress,
                     [&progress](qint64 received, qint64 total) {
        int pct = total > 0
            ? static_cast<int>(received * 100 / total)
            : 0;
        progress(pct, static_cast<quint64>(received),
                 static_cast<quint64>(total));
    });
    QObject::connect(reply, &QNetworkReply::readyRead,
                     [&file, reply]() {
        file.write(reply->readAll());
    });

    QEventLoop loop;
    QTimer timer;
    timer.setSingleShot(true);
    QObject::connect(&timer, &QTimer::timeout, &loop, &QEventLoop::quit);
    QObject::connect(reply, &QNetworkReply::finished,
                     &loop, &QEventLoop::quit);
    timer.start(timeoutMs);
    loop.exec();
    if (timer.isActive()) timer.stop();
    else reply->abort();

    file.write(reply->readAll());
    file.close();
    bool ok = reply->error() == QNetworkReply::NoError &&
              reply->attribute(QNetworkRequest::HttpStatusCodeAttribute)
                  .toInt() >= 200 &&
              reply->attribute(QNetworkRequest::HttpStatusCodeAttribute)
                  .toInt() < 400;
    reply->deleteLater();
    return ok;
}
