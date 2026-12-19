#include "Network.h"
#include "NetUtil.h"

#include <QEventLoop>
#include <QFile>
#include <QNetworkCookie>
#include <QNetworkCookieJar>
#include <QNetworkReply>
#include <QNetworkRequest>
#include <QTimer>
#include <QTcpSocket>
#include <QElapsedTimer>
#include <QHostAddress>
#include <QNetworkInterface>
#include <QAbstractSocket>

NetworkClient::NetworkClient(AppConfig* config)
    : config_(config) {
    manager_.setCookieJar(new QNetworkCookieJar(&manager_));
}

QString NetworkClient::normalizeServer(QString server) const {
    // Same rules as core/network.py normalize_server_url (port 18899 default,
    // homegridmonitor.com for bare names, lowercase host). The skip flag ("!")
    // is only used by the Python host check, which this build does not run.
    const auto result = hgb::normalize_server_url(server.toStdString());
    return QString::fromStdString(result.first);
}

HttpResult NetworkClient::request(const QUrl& url_in,
                                  const QByteArray& method,
                                  const QByteArray& body, bool json,
                                  int timeoutMs) {
    const QUrl url(QString::fromStdString(hgb::with_tunnel_skip(url_in.toString().toStdString())));
    QNetworkRequest req(url);
    req.setHeader(QNetworkRequest::UserAgentHeader,
                  "HomeGridBackupCpp/5.0.1");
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
    const QUrl& url_in, const QString& destination,
    std::function<void(int, quint64, quint64)> progress,
    int timeoutMs) {
    const QUrl url(QString::fromStdString(hgb::with_tunnel_skip(url_in.toString().toStdString())));
    QNetworkRequest req(url);
    req.setHeader(QNetworkRequest::UserAgentHeader,
                  "HomeGridBackupCpp/5.0.1");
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

int pingTcpPort(const QString& host, int port, int timeoutMs) {
    QTcpSocket socket;
    QElapsedTimer timer;
    timer.start();
    socket.connectToHost(host, static_cast<quint16>(port));
    if (!socket.waitForConnected(timeoutMs)) return -1;
    return static_cast<int>(timer.elapsed());
}

QStringList scanLanServers(int port, int timeoutMs) {
    QStringList found;
    for (const QNetworkInterface& iface :
         QNetworkInterface::allInterfaces()) {
        if (!(iface.flags() & QNetworkInterface::IsUp)) continue;
        if (!(iface.flags() & QNetworkInterface::IsRunning)) continue;
        for (const QNetworkAddressEntry& entry :
             iface.addressEntries()) {
            QHostAddress address = entry.ip();
            if (address.protocol() != QAbstractSocket::IPv4Protocol)
                continue;
            QString base =
                address.toString().section('.', 0, 2) + ".";
            for (int i = 1; i < 255; ++i) {
                QString host = base + QString::number(i);
                if (pingTcpPort(host, port, timeoutMs) >= 0)
                    found.append(host);
            }
        }
    }
    found.removeDuplicates();
    return found;
}
