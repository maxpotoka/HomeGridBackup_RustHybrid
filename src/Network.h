#pragma once

#include "AppConfig.h"

#include <QByteArray>
#include <QNetworkAccessManager>
#include <QString>
#include <QUrl>

struct HttpResult {
    bool ok = false;
    int status = 0;
    QByteArray body;
    QString error;
};

class NetworkClient {
public:
    explicit NetworkClient(AppConfig* config);
    HttpResult request(const QUrl& url, const QByteArray& method,
                       const QByteArray& body = {}, bool json = true,
                       int timeoutMs = 30000);
    bool download(const QUrl& url, const QString& destination,
                  std::function<void(int, quint64, quint64)> progress,
                  int timeoutMs = 3600000);
    QString normalizeServer(QString server) const;

private:
    AppConfig* config_;
    QNetworkAccessManager manager_;
};
