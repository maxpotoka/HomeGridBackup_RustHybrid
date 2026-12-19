#include <QApplication>
#include <QCoreApplication>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonDocument>
#include <QJsonObject>
#include <QMessageBox>
#include <QNetworkAccessManager>
#include <QNetworkCookie>
#include <QNetworkCookieJar>
#include <QNetworkReply>
#include <QNetworkRequest>
#include <QLabel>
#include <QLineEdit>
#include <QPushButton>
#include <QProgressBar>
#include <QTextEdit>
#include <QVBoxLayout>
#include <QMainWindow>
#include <QDateTime>
#include <QUrl>
#include <QEventLoop>
#include <QTimer>
#include <QThread>
#include <QWidget>
#include <QMenuBar>
#include <QPainter>
#include <QToolButton>
#include <QPlainTextEdit>
#include <QMenu>
#include <QFrame>
#include <QGridLayout>
#include <QFileDialog>
#include <QClipboard>
#include <QSettings>
#include <QStorageInfo>
#include <QPalette>
#include <QAction>

#include <openssl/sha.h>
#include <zlib.h>

#include <atomic>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <mutex>
#include <thread>
#include <utility>
#include <functional>
#include "AppConfig.h"
#include "Backup.h"
#include "Integrity.h"
#include "I18n.h"
#include "Files.h"
#include "Tray.h"
#include "UiDialogs.h"
#include "Network.h"
#include <QSharedMemory>

namespace fs = std::filesystem;

static const char* APP_VERSION = "5.0.1-cpp";
static const char* DEFAULT_CLIENT_TOKEN =
    "pK5hquN9wdrSgIr55FR0WyL16qnpC_cEf1Y6jUjyd14";

struct Config {
    QString server;
    QString loginPin;
    QString editorPin;
    QString sessionToken;
    QString clientToken = DEFAULT_CLIENT_TOKEN;
    QString backupDir;
    bool localEnabled = true;
    bool noClean = false;
    int keepLast = 5;
    QString language = "en";

    QString secureDir() const {
        return QDir::home().filePath(".backup_hgm");
    }
    QString configPath() const {
        return secureDir() + "/config.json";
    }
};

static fs::path expandPath(const QString& value) {
    QString v = value.trimmed();
    if (v.startsWith("~/")) v = QDir::home().filePath(v.mid(2));
    return fs::path(v.toStdString());
}

static Config loadConfig() {
    Config c;
    c.backupDir = QDir::home().filePath("BackupHGM");

    const QString dir = c.secureDir();
    QDir().mkpath(dir);
    QFile file(c.configPath());
    if (!file.open(QIODevice::ReadOnly)) return c;

    const QJsonObject o =
        QJsonDocument::fromJson(file.readAll()).object();
    c.server = o.value("server").toString();
    c.loginPin = o.value("login_pin").toString();
    c.editorPin = o.value("editor_pin").toString();
    c.sessionToken = o.value("session_token").toString();
    c.clientToken = o.value("client_token").toString(DEFAULT_CLIENT_TOKEN);
    c.backupDir = o.value("backup_dir").toString(c.backupDir);
    c.localEnabled = o.value("local_enabled").toBool(true);
    c.keepLast = o.value("keep_last_count").toInt(5);
    c.language = o.value("lang").toString("en");
    return c;
}

static void saveConfig(const Config& c) {
    QDir().mkpath(c.secureDir());
    QJsonObject o;
    o["server"] = c.server;
    o["login_pin"] = c.loginPin;
    o["editor_pin"] = c.editorPin;
    o["session_token"] = c.sessionToken;
    o["client_token"] = c.clientToken;
    o["backup_dir"] = c.backupDir;
    o["local_enabled"] = c.localEnabled;
    o["keep_last_count"] = c.keepLast;
    o["lang"] = c.language;

    QFile file(c.configPath());
    if (file.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        file.write(QJsonDocument(o).toJson(QJsonDocument::Indented));
    }
}

struct VerifyResult {
    bool ok = false;
    quint64 bytes = 0;
    QString crc32;
    QString sha256;
    QString error;
};

static VerifyResult verifyFile(const QString& path) {
    VerifyResult r;
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly)) {
        r.error = "Cannot open " + path;
        return r;
    }

    SHA256_CTX sha;
    SHA256_Init(&sha);
    uLong crc = crc32(0L, Z_NULL, 0);
    quint64 total = 0;
    QByteArray buffer(1024 * 1024, '\0');

    while (true) {
        qint64 n = file.read(buffer.data(), buffer.size());
        if (n <= 0) break;
        SHA256_Update(&sha, buffer.constData(), static_cast<size_t>(n));
        crc = crc32(crc, reinterpret_cast<const Bytef*>(buffer.constData()),
                    static_cast<uInt>(n));
        total += static_cast<quint64>(n);
    }

    unsigned char digest[SHA256_DIGEST_LENGTH];
    SHA256_Final(digest, &sha);
    r.bytes = total;
    r.crc32 = QString("%1").arg(static_cast<uint>(crc), 8, 16, QLatin1Char('0')).toLower();
    r.sha256 = QByteArray(reinterpret_cast<char*>(digest), SHA256_DIGEST_LENGTH).toHex();
    r.ok = true;
    return r;
}

static bool copyFileBuffered(const QString& src, const QString& dst,
                             qint64 bufferSize = 1024 * 1024) {
    QFile in(src);
    QFile out(dst);
    if (!in.open(QIODevice::ReadOnly) || !out.open(QIODevice::WriteOnly | QIODevice::Truncate))
        return false;

    QByteArray buffer;
    buffer.resize(static_cast<int>(bufferSize));
    while (true) {
        qint64 n = in.read(buffer.data(), buffer.size());
        if (n <= 0) break;
        if (out.write(buffer.constData(), n) != n) return false;
    }
    out.flush();
    return true;
}

class HttpClient {
public:
    explicit HttpClient(Config* config) : config_(config) {
        manager_.setCookieJar(new QNetworkCookieJar(&manager_));
    }

    HttpResult request(const QUrl& url, const QByteArray& method,
                       const QByteArray& body = {}, bool json = false,
                       int timeoutMs = 30000) {
        QNetworkRequest req(url);
        req.setHeader(QNetworkRequest::UserAgentHeader,
                      "HomeGridBackupCpp/5.0");
        req.setRawHeader("Accept", "application/json, text/html, */*");
        if (json) req.setHeader(QNetworkRequest::ContentTypeHeader,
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
        reply->setReadBufferSize(0);

        QEventLoop loop;
        QTimer timer;
        timer.setSingleShot(true);
        QObject::connect(&timer, &QTimer::timeout, &loop, &QEventLoop::quit);
        QObject::connect(reply, &QNetworkReply::finished, &loop, &QEventLoop::quit);
        timer.start(timeoutMs);
        loop.exec();
        if (!timer.isActive()) {
            reply->abort();
            reply->deleteLater();
            return {false, 0, {}, "Network timeout"};
        }
        timer.stop();

        HttpResult r;
        r.status = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
        r.body = reply->readAll();
        r.ok = reply->error() == QNetworkReply::NoError &&
              r.status >= 200 && r.status < 400;
        r.error = reply->errorString();
        if (reply->rawHeader("Set-Cookie").contains("homegrid_dash_session=")) {
            QList<QNetworkCookie> cookies =
                QNetworkCookie::parseCookies(reply->rawHeader("Set-Cookie"));
            for (const QNetworkCookie& cookie : cookies) {
                if (cookie.name() == "homegrid_dash_session")
                    config_->sessionToken = QString::fromUtf8(cookie.value());
            }
        }
        reply->deleteLater();
        return r;
    }

private:
    Config* config_;
    QNetworkAccessManager manager_;
};

static QString normalizeServer(QString server) {
    server = server.trimmed();
    if (server.isEmpty()) return {};
    if (!server.contains("://")) server.prepend("http://");
    if (server.endsWith('/')) server.chop(1);
    return server;
}

static QString nowStamp() {
    return QDateTime::currentDateTime().toString("yyyyMMdd_HHmmss");
}

static bool downloadFile(HttpClient& http, const QUrl& url,
                        const QString& dst, std::function<void(int, quint64, quint64)> progress,
                        Config* config) {
    QNetworkRequest req(url);
    req.setHeader(QNetworkRequest::UserAgentHeader, "HomeGridBackupCpp/5.0");
    if (!config->sessionToken.isEmpty())
        req.setRawHeader("Cookie", "homegrid_dash_session=" +
                         config->sessionToken.toUtf8());
    if (!config->clientToken.isEmpty())
        req.setRawHeader("X-Client-Token", config->clientToken.toUtf8());

    QNetworkAccessManager manager;
    QNetworkReply* reply = manager.get(req);
    QFile file(dst);
    if (!file.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        reply->abort();
        reply->deleteLater();
        return false;
    }

    QObject::connect(reply, &QNetworkReply::downloadProgress,
                     [&progress](qint64 received, qint64 total) {
        int pct = total > 0 ? static_cast<int>(received * 100 / total) : 0;
        progress(pct, static_cast<quint64>(received),
                 static_cast<quint64>(total));
    });
    QObject::connect(reply, &QNetworkReply::readyRead, [&]() {
        file.write(reply->readAll());
    });

    QEventLoop loop;
    QObject::connect(reply, &QNetworkReply::finished, &loop, &QEventLoop::quit);
    loop.exec();
    file.write(reply->readAll());
    file.close();

    bool ok = reply->error() == QNetworkReply::NoError &&
              reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt() >= 200 &&
              reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt() < 400;
    reply->deleteLater();
    return ok;
}

struct BackupCallbacks {
    std::function<void(const QString&)> log;
    std::function<void(int)> progress;
};

static bool runBackupLegacy(Config& config, const BackupCallbacks& cb, QString* error) {
    const QString server = normalizeServer(config.server);
    if (server.isEmpty()) {
        *error = "Server address is required";
        return false;
    }

    const fs::path backupDir = expandPath(config.backupDir);
    std::error_code ec;
    fs::create_directories(backupDir, ec);
    if (ec) {
        *error = "Cannot create backup directory";
        return false;
    }

    HttpClient http(&config);

    HttpResult status = http.request(
        QUrl(server + "/api/auth/status?_t=" +
             QString::number(QDateTime::currentMSecsSinceEpoch())),
        "GET");
    bool authenticated = status.ok &&
        status.body.contains("\"authenticated\"")
        && status.body.contains("true");

    if (!authenticated) {
        if (config.loginPin.isEmpty()) {
            *error = "LOGIN PIN is required";
            return false;
        }
        QJsonObject login;
        login["pin"] = config.loginPin;
        HttpResult auth = http.request(
            QUrl(server + "/api/auth/login"), "POST",
            QJsonDocument(login).toJson(QJsonDocument::Compact), true);
        if (!auth.ok) {
            *error = "Authorization failed: " + auth.error;
            return false;
        }
        cb.log("Authorization successful.");
    } else {
        cb.log("Active session confirmed.");
    }

    cb.progress(5);
    cb.log("Preparing server archive...");
    QJsonObject preparePayload;
    preparePayload["format"] = "zip";
    HttpResult prepare = http.request(
        QUrl(server + "/api/migration/export/prepare?format=zip"),
        "POST", QJsonDocument(preparePayload).toJson(QJsonDocument::Compact),
        true, 20000);
    if (!prepare.ok) {
        *error = "Archive preparation failed: " + prepare.error;
        return false;
    }

    QJsonObject prepareJson =
        QJsonDocument::fromJson(prepare.body).object();
    const QString jobId = prepareJson.value("job_id").toString();
    if (jobId.isEmpty()) {
        *error = "Server did not return job_id";
        return false;
    }

    QJsonObject statusJson;
    for (int attempt = 0; attempt < 300; ++attempt) {
        HttpResult build = http.request(
            QUrl(server + "/api/migration/export/status?job_id=" + jobId),
            "GET", {}, false, 45000);
        if (!build.ok) {
            QThread::msleep(1500);
            continue;
        }
        statusJson = QJsonDocument::fromJson(build.body).object();
        int pct = statusJson.value("progress").toInt(0);
        cb.progress(5 + pct * 55 / 100);
        if (statusJson.value("ok").toBool(false) &&
            (statusJson.value("ready").toBool(false) ||
             statusJson.value("phase").toString() == "ready"))
            break;
        if (statusJson.contains("error") &&
            !statusJson.value("error").toString().isEmpty()) {
            *error = "Server archive build failed: " +
                     statusJson.value("error").toString();
            return false;
        }
        QThread::msleep(1500);
    }

    if (!statusJson.value("ok").toBool(false)) {
        *error = "Timed out while building the archive";
        return false;
    }

    cb.progress(65);
    cb.log("Downloading archive...");
    const QString fileName = "hgb_" + nowStamp() + ".zip";
    const fs::path finalPath = backupDir / fileName.toStdString();
    const fs::path partPath = finalPath.string() + ".part";

    QString downloadUrl = statusJson.value("download_url").toString();
    QUrl url;
    if (!downloadUrl.isEmpty()) {
        url = downloadUrl.startsWith("http")
            ? QUrl(downloadUrl)
            : QUrl(server + downloadUrl);
    } else {
        QString token = statusJson.value("download_token").toString();
        if (token.isEmpty()) token = config.clientToken;
        url = QUrl(server +
            "/api/migration/export?_t=" +
            QString::number(QDateTime::currentMSecsSinceEpoch()) +
            "&job_id=" + jobId +
            "&_download_token=" + token);
    }

    bool downloaded = downloadFile(
        http, url, QString::fromStdString(partPath.string()),
        [&cb](int pct, quint64, quint64) {
            cb.progress(65 + pct * 25 / 100);
        }, &config);
    if (!downloaded) {
        *error = "Archive download failed";
        return false;
    }

    cb.progress(92);
    cb.log("Verifying archive...");
    fs::rename(partPath, finalPath, ec);
    if (ec) {
        fs::remove(partPath, ec);
        *error = "Cannot finalize downloaded archive";
        return false;
    }

    const QString finalQt = QString::fromStdString(finalPath.string());
    VerifyResult verify = verifyFile(finalQt);
    if (!verify.ok) {
        *error = verify.error;
        return false;
    }
    QFile::remove(finalQt + ".sha256");
    QFile shaFile(finalQt + ".sha256");
    if (shaFile.open(QIODevice::WriteOnly | QIODevice::Truncate))
        shaFile.write(verify.sha256.toUtf8() + "\n");

    cb.progress(100);
    cb.log("Backup completed: " + finalQt);
    saveConfig(config);
    return true;
}

static bool runBackup(Config& config, const BackupCallbacks& cb, QString* error) {
    AppConfig cppConfig;
    cppConfig.server = config.server;
    cppConfig.loginPin = config.loginPin;
    cppConfig.editorPin = config.editorPin;
    cppConfig.sessionToken = config.sessionToken;
    cppConfig.clientToken = config.clientToken;
    cppConfig.backupDir = config.backupDir;
    cppConfig.localEnabled = config.localEnabled;
    cppConfig.noClean = config.noClean;
    cppConfig.keepLast = config.keepLast;
    cppConfig.language = config.language;

    struct CallbackState {
        const BackupCallbacks* callbacks;
    };
    CallbackState state{&cb};

    auto logBridge = [](void* context, const QString& text) {
        auto* s = static_cast<CallbackState*>(context);
        s->callbacks->log(text);
    };
    auto progressBridge =
        [](void* context, const BackupProgress& value) {
            auto* s = static_cast<CallbackState*>(context);
            s->callbacks->progress(value.percent);
        };

    bool ok = runCppBackup(cppConfig, &state, logBridge, progressBridge, error);
    if (ok) {
        config.server = cppConfig.server;
        config.sessionToken = cppConfig.sessionToken;
    }
    return ok;
}

class ArcGauge : public QWidget {
public:
    ArcGauge(const QString& title, QWidget* parent = nullptr)
        : QWidget(parent), title_(title) {
        setMinimumSize(120, 128);
    }
    void setTextColor(const QColor& c) {
        textColor_ = c;
        update();
    }
    void setValue(int pct, const QString& sub) {
        pct_ = qBound(0, pct, 100);
        sub_ = sub;
        update();
    }

protected:
    void paintEvent(QPaintEvent*) override {
        QPainter p(this);
        p.setRenderHint(QPainter::Antialiasing);
        const QRectF r = QRectF(rect()).adjusted(14, 14, -14, -40);
        p.setPen(QPen(QColor("#334463"), 10, Qt::SolidLine, Qt::RoundCap));
        p.drawArc(r, 225 * 16, -270 * 16);
        p.setPen(QPen(QColor("#10b981"), 10, Qt::SolidLine, Qt::RoundCap));
        p.drawArc(r, 225 * 16, -int(270 * 16 * pct_ / 100.0));
        p.setPen(textColor_);
        QFont big = font();
        big.setBold(true);
        big.setPointSizeF(font().pointSizeF() * 1.2);
        p.setFont(big);
        p.drawText(r, Qt::AlignCenter, QString("%1%").arg(pct_));
        QFont small = font();
        small.setPointSizeF(font().pointSizeF() * 0.85);
        p.setFont(small);
        p.drawText(QRectF(0, height() - 36, width(), 16), Qt::AlignCenter, title_);
        p.drawText(QRectF(0, height() - 20, width(), 16), Qt::AlignCenter, sub_);
    }

private:
    QString title_;
    QString sub_;
    int pct_ = 0;
    QColor textColor_ = QColor("#e2e8f0");
};

class MainWindow : public QMainWindow {
public:
    explicit MainWindow(Config config)
        : config_(std::move(config)) {
        setWindowTitle(QString("HomeGrid Backup C++ %1").arg(APP_VERSION));
        resize(980, 640);

        cppConfig_.server = config_.server;
        cppConfig_.loginPin = config_.loginPin;
        cppConfig_.editorPin = config_.editorPin;
        cppConfig_.sessionToken = config_.sessionToken;
        cppConfig_.clientToken = config_.clientToken;
        cppConfig_.backupDir = config_.backupDir;
        cppConfig_.localEnabled = config_.localEnabled;
        cppConfig_.noClean = config_.noClean;
        cppConfig_.keepLast = config_.keepLast;
        cppConfig_.language = config_.language;
        cppConfig_.theme = loadTheme();

        buildUi();
        applyTheme(cppConfig_.theme);
        refreshStorage();
        refreshFavorites();
    }

private:
    bool uk() const { return cppConfig_.language == "uk"; }
    QString T(const QString& uaText, const QString& enText) const {
        return uk() ? uaText : enText;
    }

    QString loadTheme() const {
        QSettings s("HomeGrid", "HomeGridBackupCpp");
        return s.value("theme", cppConfig_.theme).toString();
    }
    void saveSetting(const QString& key, const QVariant& value) {
        QSettings s("HomeGrid", "HomeGridBackupCpp");
        s.setValue(key, value);
    }

    QFrame* card(const QString& name) {
        auto* f = new QFrame(this);
        f->setObjectName(name);
        f->setProperty("card", true);
        return f;
    }

    void buildUi() {
        auto* central = new QWidget(this);
        central->setObjectName("root");
        setCentralWidget(central);
        auto* root = new QVBoxLayout(central);
        root->setContentsMargins(12, 10, 12, 10);
        root->setSpacing(8);

        // Header
        auto* header = card("header");
        auto* hl = new QHBoxLayout(header);
        burger_ = new QToolButton(header);
        burger_->setText("\u2630");
        burger_->setPopupMode(QToolButton::InstantPopup);
        burger_->setMenu(buildBurgerMenu());
        title_ = new QLabel(T("HomeGrid Backup", "HomeGrid Backup"), header);
        title_->setAlignment(Qt::AlignCenter);
        QFont tf = title_->font();
        tf.setBold(true);
        tf.setPointSize(tf.pointSize() + 4);
        title_->setFont(tf);
        themeBtn_ = new QPushButton(header);
        connect(themeBtn_, &QPushButton::clicked, this, &MainWindow::toggleTheme);
        modeBtn_ = new QPushButton(T("Графіка \u25be", "Graphics \u25be"), header);
        connect(modeBtn_, &QPushButton::clicked, this, [this]() {
            QMenu m(this);
            m.addAction(T("Повна графіка", "Full graphics"));
            m.addAction(T("LITE (швидкий текст)", "LITE (fast text)"));
            m.exec(modeBtn_->mapToGlobal(QPoint(0, modeBtn_->height())));
        });
        hl->addWidget(burger_);
        hl->addWidget(title_, 1);
        hl->addWidget(themeBtn_);
        hl->addWidget(modeBtn_);
        root->addWidget(header);

        // Top split: connection | storage & analytics
        auto* top = new QHBoxLayout();
        top->setSpacing(8);

        auto* conn = card("cardConn");
        auto* cl = new QVBoxLayout(conn);
        auto* cTitle = new QLabel(T("Підключення", "Connection"), conn);
        cTitle->setAlignment(Qt::AlignCenter);
        cl->addWidget(cTitle);
        auto* grid = new QGridLayout();
        grid->addWidget(new QLabel(T("Сервер:", "Server:"), conn), 0, 0);
        server_ = new QLineEdit(config_.server, conn);
        grid->addWidget(server_, 0, 1);
        scanBtn_ = new QPushButton(T("Сканувати", "Scan"), conn);
        connect(scanBtn_, &QPushButton::clicked, this, &MainWindow::scanServers);
        grid->addWidget(scanBtn_, 0, 2);
        grid->addWidget(new QLabel("LOGIN PIN:", conn), 1, 0);
        pin_ = new QLineEdit(config_.loginPin, conn);
        pin_->setEchoMode(QLineEdit::Password);
        grid->addWidget(pin_, 1, 1);
        connectBtn_ = new QPushButton(T("Підключитися", "Connect"), conn);
        connect(connectBtn_, &QPushButton::clicked, this, &MainWindow::doConnect);
        grid->addWidget(connectBtn_, 1, 2);
        grid->addWidget(new QLabel("EDITOR PIN:", conn), 2, 0);
        editorPin_ = new QLineEdit(config_.editorPin, conn);
        editorPin_->setEchoMode(QLineEdit::Password);
        grid->addWidget(editorPin_, 2, 1);
        historyBtn_ = new QPushButton(T("Історія", "History"), conn);
        connect(historyBtn_, &QPushButton::clicked, this, &MainWindow::showHistory);
        grid->addWidget(historyBtn_, 2, 2);
        grid->addWidget(new QLabel(T("Обрані:", "Favorites:"), conn), 3, 0);
        favBar_ = new QHBoxLayout();
        grid->addLayout(favBar_, 3, 1, 1, 2);
        cl->addLayout(grid);
        cl->addStretch(1);
        top->addWidget(conn, 1);

        auto* stat = card("cardStat");
        auto* sl = new QVBoxLayout(stat);
        auto* sTitle = new QLabel(T("Сховище та аналітика", "Storage & analytics"), stat);
        sTitle->setAlignment(Qt::AlignCenter);
        sl->addWidget(sTitle);
        auto* statBtns = new QGridLayout();
        auto addStat = [&](const QString& text, auto slot) {
            auto* b = new QPushButton(text, stat);
            connect(b, &QPushButton::clicked, this, slot);
            return b;
        };
        statBtns->addWidget(addStat(T("Локальна статистика", "Local stats"),
            &MainWindow::openStats), 0, 0);
        statBtns->addWidget(addStat(T("Швидкість", "Work speed"),
            &MainWindow::openGlobalStats), 0, 1);
        statBtns->addWidget(addStat(T("Журнал", "Journal"),
            &MainWindow::openOperations), 0, 2);
        statBtns->addWidget(addStat(T("Перевірка SHA", "Verify SHA"),
            &MainWindow::openAnalyzer), 0, 3);
        sl->addLayout(statBtns);
        kpi_ = new QLabel(stat);
        kpi_->setAlignment(Qt::AlignCenter);
        sl->addWidget(kpi_);
        sl->addStretch(1);
        top->addWidget(stat, 1);
        root->addLayout(top);

        // Progress card
        auto* prog = card("cardProg");
        auto* pl = new QVBoxLayout(prog);
        auto* pTop = new QHBoxLayout();
        auto* left = new QVBoxLayout();
        stage_ = new QLabel(T("Очікування", "Idle"), prog);
        QFont sf = stage_->font();
        sf.setBold(true);
        stage_->setFont(sf);
        left->addWidget(stage_);
        auto* dirRow = new QHBoxLayout();
        dirRow->addWidget(new QLabel(T("Локальна папка:", "Local folder:"), prog));
        dirEdit_ = new QLineEdit(cppConfig_.backupDir, prog);
        dirRow->addWidget(dirEdit_, 1);
        chooseDirBtn_ = new QPushButton(T("Обрати", "Choose"), prog);
        connect(chooseDirBtn_, &QPushButton::clicked, this, &MainWindow::chooseDir);
        dirRow->addWidget(chooseDirBtn_);
        openDirBtn_ = new QPushButton("\u2197", prog);
        connect(openDirBtn_, &QPushButton::clicked, this, &MainWindow::openFolder);
        dirRow->addWidget(openDirBtn_);
        left->addLayout(dirRow);
        diskLbl_ = new QLabel(prog);
        left->addWidget(diskLbl_);
        lastLbl_ = new QLabel(prog);
        left->addWidget(lastLbl_);
        left->addStretch(1);
        pTop->addLayout(left, 1);

        auto* gauges = new QHBoxLayout();
        gaugeMain_ = new ArcGauge(T("Загальний", "Overall"), prog);
        gaugePack_ = new ArcGauge(T("Стиснення", "Compression"), prog);
        gaugeCopy_ = new ArcGauge(T("Копіювання", "Copy"), prog);
        gauges->addWidget(gaugeMain_);
        gauges->addWidget(gaugePack_);
        gauges->addWidget(gaugeCopy_);
        pTop->addLayout(gauges, 2);
        pl->addLayout(pTop);

        progress_ = new QProgressBar(prog);
        progress_->setRange(0, 100);
        pl->addWidget(progress_);
        root->addWidget(prog);

        // Log card
        auto* logCard = card("cardLog");
        auto* ll = new QVBoxLayout(logCard);
        auto* lh = new QHBoxLayout();
        auto* lt = new QLabel(T("Системний лог", "System log"), logCard);
        lh->addWidget(lt);
        lh->addStretch(1);
        auto addLogBtn = [&](const QString& text, auto slot) {
            auto* b = new QPushButton(text, logCard);
            connect(b, &QPushButton::clicked, this, slot);
            lh->addWidget(b);
            return b;
        };
        addLogBtn(T("Очистити", "Clear"), &MainWindow::clearLog);
        copyErrBtn_ = addLogBtn(T("Копіювати помилку", "Copy error"),
                                &MainWindow::copyLastError);
        copyErrBtn_->setEnabled(false);
        addLogBtn(T("Відкрити лог", "Open log"), &MainWindow::openLogFile);
        filterBtn_ = addLogBtn(T("Фільтр WARN + ERR", "Filter WARN + ERR"),
                               &MainWindow::toggleFilter);
        filterBtn_->setCheckable(true);
        ll->addLayout(lh);
        log_ = new QPlainTextEdit(logCard);
        log_->setReadOnly(true);
        log_->setMaximumBlockCount(5000);
        ll->addWidget(log_, 1);
        root->addWidget(logCard, 1);

        // Footer
        auto* footer = card("footer");
        auto* fl = new QHBoxLayout(footer);
        startBtn_ = new QPushButton(T("▶ ЗАПУСТИТИ БЕКАП", "▶ START BACKUP"), footer);
        startBtn_->setObjectName("startBtn");
        connect(startBtn_, &QPushButton::clicked, this, &MainWindow::startBackup);
        fl->addWidget(startBtn_);
        fl->addStretch(1);
        auto* settingsBtn = new QPushButton(T("⚙ Налаштування", "⚙ Settings"), footer);
        connect(settingsBtn, &QPushButton::clicked, this, &MainWindow::openSettings);
        auto* aboutBtn = new QPushButton(T("ℹ Про програму", "ℹ About"), footer);
        connect(aboutBtn, &QPushButton::clicked, this, &MainWindow::openAbout);
        auto* exitBtn = new QPushButton(T("✖ Вихід", "✖ Exit"), footer);
        connect(exitBtn, &QPushButton::clicked, this, &QWidget::close);
        fl->addWidget(settingsBtn);
        fl->addWidget(aboutBtn);
        fl->addWidget(exitBtn);
        root->addWidget(footer);
    }

    QMenu* buildBurgerMenu() {
        auto* m = new QMenu(this);
        m->addAction(T("▶  Запустити бекап", "▶  Start backup"), this,
                     &MainWindow::startBackup);
        m->addAction(T("🔍  Автопошук", "🔍  Auto scan"), this,
                     &MainWindow::scanServers);
        m->addAction(T("📂  Відкрити папку бекапів", "📂  Open backup folder"),
                     this, &MainWindow::openFolder);
        m->addSeparator();
        m->addAction(T("📊  Статистика", "📊  Statistics"), this,
                     &MainWindow::openStats);
        m->addAction(T("📋  Журнал операцій", "📋  Operations"), this,
                     &MainWindow::openOperations);
        m->addAction(T("🛡  Аналіз GFS / SHA-256", "🛡  GFS / SHA-256 analyzer"),
                     this, &MainWindow::openAnalyzer);
        m->addAction(T("📄  Звіт", "📄  Report"), this, &MainWindow::openReport);
        m->addAction(T("⚡  Локальний тест швидкості", "⚡  Local benchmark"),
                     this, &MainWindow::openBenchmark);
        m->addSeparator();
        m->addAction(T("⚙  Налаштування", "⚙  Settings"), this,
                     &MainWindow::openSettings);
        m->addAction(T("ℹ  Про програму", "ℹ  About"), this,
                     &MainWindow::openAbout);
        m->addSeparator();
        m->addAction(T("✖  Вихід", "✖  Exit"), this, &QWidget::close);
        return m;
    }

    void applyTheme(const QString& theme) {
        cppConfig_.theme = theme;
        const bool dark = theme != "light";
        const QColor gaugeText = dark ? QColor("#e2e8f0") : QColor("#0f172a");
        for (ArcGauge* g : {gaugeMain_, gaugePack_, gaugeCopy_})
            if (g) g->setTextColor(gaugeText);
        themeBtn_->setText(dark ? T("🌙 Темна", "🌙 Dark") : T("☀ Світла", "☀ Light"));
        const QString bg = dark ? "#090e1a" : "#eef2f8";
        const QString card = dark ? "#1e2b45" : "#e6ecf5";
        const QString text = dark ? "#e2e8f0" : "#0f172a";
        const QString field = dark ? "#0d1526" : "#f8fafc";
        const QString border = dark ? "#334463" : "#cbd5e1";
        const QString muted = dark ? "#94a3b8" : "#64748b";
        setStyleSheet(QString(
            "QWidget#root { background: %1; color: %3; }"
            "QFrame[card=\"true\"] { background: %2; border-radius: 12px; }"
            "QFrame#header { background: %2; border-radius: 11px; }"
            "QFrame#footer { background: %2; border-radius: 11px; }"
            "QDialog, QMessageBox { background: %1; color: %3; }"
            "QLabel, QCheckBox, QRadioButton { color: %3; background: transparent; }"
            "QCheckBox:disabled, QLabel:disabled { color: %6; }"
            "QComboBox, QSpinBox, QDoubleSpinBox, QListWidget, QTableWidget,"
            "QTextEdit, QPlainTextEdit, QLineEdit { background: %4; color: %3;"
            "  border: 1px solid %5; border-radius: 6px; padding: 3px; }"
            "QComboBox QAbstractItemView, QListView { background: %4; color: %3;"
            "  selection-background-color: #2563eb; selection-color: white; }"
            "QHeaderView::section { background: %2; color: %3; border: 0;"
            "  padding: 4px; }"
            "QTableWidget { gridline-color: %5; }"
            "QLineEdit, QPlainTextEdit { background: %4; color: %3;"
            "  border: 1px solid %5; border-radius: 6px; padding: 4px; }"
            "QPushButton, QToolButton { background: %4; color: %3;"
            "  border: 1px solid %5; border-radius: 7px; padding: 4px 10px; }"
            "QPushButton:hover, QToolButton:hover { border-color: #60a5fa; }"
            "QPushButton#startBtn { background: #059669; color: white; font-weight: bold; }"
            "QProgressBar { background: %4; border: 1px solid %5; border-radius: 6px;"
            "  text-align: center; color: %3; }"
            "QProgressBar::chunk { background: #10b981; border-radius: 5px; }"
            "QMenu { background: %4; color: %3; }"
        ).arg(bg, card, text, field, border, muted));
        saveSetting("theme", theme);
    }

    void toggleTheme() {
        applyTheme(cppConfig_.theme == "light" ? "dark" : "light");
    }

    void refreshStorage() {
        const QString dir = dirEdit_->text().trimmed();
        QStorageInfo info(dir.isEmpty() ? QDir::homePath() : dir);
        if (info.isValid() && info.bytesTotal() > 0) {
            const double freeGb = info.bytesAvailable() / 1073741824.0;
            const double totalGb = info.bytesTotal() / 1073741824.0;
            const int usedPct = int(100.0 * (totalGb - freeGb) / totalGb);
            diskLbl_->setText(T("Диск: %1% · вільно %2 ГБ", "Disk: %1% · free %2 GB")
                .arg(usedPct).arg(QString::number(freeGb, 'f', 1)));
            gaugeMain_->setValue(0, "");
        } else {
            diskLbl_->setText(T("Диск: —", "Disk: —"));
        }
        const QString last = QSettings("HomeGrid", "HomeGridBackupCpp")
                                 .value("lastBackup").toString();
        lastLbl_->setText(T("Останній бекап: ", "Last backup: ") +
                          (last.isEmpty() ? QString::fromUtf8("—") : last));
        int archives = QDir(dir).entryList({"*.zip", "*.tar.zst"}, QDir::Files).size();
        kpi_->setText(T("Бекапів: ", "Backups: ") + QString::number(archives));
    }

    void refreshFavorites() {
        QLayoutItem* item;
        while ((item = favBar_->takeAt(0))) {
            if (item->widget()) item->widget()->deleteLater();
            delete item;
        }
        QSettings s("HomeGrid", "HomeGridBackupCpp");
        const QStringList favs = s.value("favorites").toStringList();
        for (const QString& url : favs) {
            auto* b = new QPushButton(url, this);
            b->setToolTip(url + T(" (ПКМ — прибрати)", " (right-click to remove)"));
            connect(b, &QPushButton::clicked, this, [this, url]() {
                server_->setText(url);
            });
            b->setContextMenuPolicy(Qt::CustomContextMenu);
            connect(b, &QWidget::customContextMenuRequested, this, [this, url]() {
                QStringList list = QSettings("HomeGrid", "HomeGridBackupCpp")
                                       .value("favorites").toStringList();
                list.removeAll(url);
                saveSetting("favorites", list);
                refreshFavorites();
            });
            favBar_->addWidget(b);
        }
        auto* add = new QPushButton(T("+ Додати", "+ Add"), this);
        connect(add, &QPushButton::clicked, this, [this]() {
            QString url = server_->text().trimmed();
            if (url.isEmpty()) return;
            QStringList list = QSettings("HomeGrid", "HomeGridBackupCpp")
                                   .value("favorites").toStringList();
            if (!list.contains(url) && list.size() < 8) list << url;
            saveSetting("favorites", list);
            refreshFavorites();
        });
        favBar_->addWidget(add);
        favBar_->addStretch(1);
    }

    void doConnect() {
        config_.server = server_->text().trimmed();
        config_.loginPin = pin_->text().trimmed();
        config_.editorPin = editorPin_->text().trimmed();
        cppConfig_.server = config_.server;
        cppConfig_.loginPin = config_.loginPin;
        cppConfig_.editorPin = config_.editorPin;
        saveAppConfig(cppConfig_);
        log_->appendPlainText(T("Сервер: ", "Server: ") + config_.server);
    }

    void scanServers() {
        log_->appendPlainText(T("Сканування LAN для HomeGrid Monitor...",
                                "Scanning LAN for HomeGrid Monitor..."));
        std::thread([this]() {
            QStringList servers = scanLanServers();
            QMetaObject::invokeMethod(this, [this, servers]() {
                if (servers.isEmpty()) {
                    log_->appendPlainText(T("Сервери не знайдено.", "No servers found."));
                    return;
                }
                QMenu m(this);
                for (const QString& s : servers) {
                    m.addAction(s, this, [this, s]() { server_->setText(s); });
                }
                m.exec(scanBtn_->mapToGlobal(QPoint(0, scanBtn_->height())));
            }, Qt::QueuedConnection);
        }).detach();
    }

    void showHistory() {
        QStringList list = QSettings("HomeGrid", "HomeGridBackupCpp")
                               .value("favorites").toStringList();
        if (list.isEmpty()) {
            log_->appendPlainText(T("Історія порожня.", "History is empty."));
            return;
        }
        QMenu m(this);
        for (const QString& s : list) m.addAction(s, this, [this, s]() { server_->setText(s); });
        m.exec(historyBtn_->mapToGlobal(QPoint(0, historyBtn_->height())));
    }

    void chooseDir() {
        const QString dir = QFileDialog::getExistingDirectory(
            this, T("Оберіть папку", "Choose folder"), dirEdit_->text());
        if (dir.isEmpty()) return;
        dirEdit_->setText(dir);
        cppConfig_.backupDir = dir;
        config_.backupDir = dir;
        saveAppConfig(cppConfig_);
        refreshStorage();
    }

    void openFolder() { openPathNative(dirEdit_->text()); }
    void openStats() { StatsDialog d(cppConfig_, this); d.exec(); }
    void openGlobalStats() { GlobalStatsDialog d(cppConfig_, this); d.exec(); }
    void openOperations() { OperationsDialog d(cppConfig_, this); d.exec(); }
    void openAnalyzer() { AnalyzerDialog d(cppConfig_, this); d.exec(); }
    void openReport() { ReportDialog d(cppConfig_, this); d.exec(); }
    void openBenchmark() { BenchmarkDialog d(cppConfig_, this); d.exec(); }
    void openSettings() {
        SettingsDialog d(cppConfig_, this);
        if (d.exec() == QDialog::Accepted) {
            config_.server = cppConfig_.server;
            config_.loginPin = cppConfig_.loginPin;
            server_->setText(cppConfig_.server);
            pin_->setText(cppConfig_.loginPin);
            editorPin_->setText(cppConfig_.editorPin);
            dirEdit_->setText(cppConfig_.backupDir);
            applyTheme(cppConfig_.theme);
        }
        refreshStorage();
    }
    void openAbout() {
        QMessageBox::about(this, T("Про програму", "About"),
                           QString("HomeGrid Backup C++ %1").arg(APP_VERSION));
    }

    void clearLog() {
        log_->clear();
        copyErrBtn_->setEnabled(false);
        lastError_.clear();
    }
    void copyLastError() {
        if (!lastError_.isEmpty()) QApplication::clipboard()->setText(lastError_);
    }
    void openLogFile() {
        const QString path = backupLogPath(cppConfig_);
        if (!QFileInfo::exists(path)) appendFileLog(cppConfig_, "Log file created.");
        openPathNative(path);
    }
    void toggleFilter() {
        const bool on = filterBtn_->isChecked();
        filterOn_ = on;
        QStringList lines = allLog_;
        log_->clear();
        for (const QString& l : lines) {
            if (!on || l.contains("WARN") || l.contains("ERR")) log_->appendPlainText(l);
        }
    }
    void appendLog(const QString& text) {
        appendFileLog(cppConfig_, text);
        allLog_ << text;
        if (!filterOn_ || text.contains("WARN") || text.contains("ERR"))
            log_->appendPlainText(text);
        if (text.contains("ERR")) {
            lastError_ = text;
            copyErrBtn_->setEnabled(true);
        }
    }

    void startBackup() {
        config_.server = server_->text().trimmed();
        config_.loginPin = pin_->text().trimmed();
        config_.editorPin = editorPin_->text().trimmed();
        startBtn_->setEnabled(false);
        progress_->setValue(0);
        gaugeMain_->setValue(0, "");
        stage_->setText(T("Бекап триває", "Backup running"));
        allLog_.clear();
        log_->clear();

        std::thread([this]() {
            QString error;
            BackupCallbacks cb;
            cb.log = [this](const QString& text) {
                QMetaObject::invokeMethod(this, [this, text]() {
                    appendLog(text);
                }, Qt::QueuedConnection);
            };
            cb.progress = [this](int pct) {
                QMetaObject::invokeMethod(this, [this, pct]() {
                    progress_->setValue(pct);
                    gaugeMain_->setValue(pct, "");
                }, Qt::QueuedConnection);
            };
            bool ok = runBackup(config_, cb, &error);
            QMetaObject::invokeMethod(this, [this, ok, error]() {
                startBtn_->setEnabled(true);
                if (ok) {
                    stage_->setText(T("Готово", "Done"));
                    saveSetting("lastBackup",
                                QDateTime::currentDateTime().toString("dd.MM.yyyy HH:mm"));
                    refreshStorage();
                } else {
                    stage_->setText(T("Помилка", "Error"));
                    appendLog("ERROR: " + error);
                    QMessageBox::warning(this, T("Помилка бекапу", "Backup failed"), error);
                }
            }, Qt::QueuedConnection);
        }).detach();
    }

    Config config_;
    AppConfig cppConfig_;
    QToolButton* burger_ = nullptr;
    QLabel* title_ = nullptr;
    QPushButton* themeBtn_ = nullptr;
    QPushButton* modeBtn_ = nullptr;
    QLineEdit* server_ = nullptr;
    QLineEdit* pin_ = nullptr;
    QLineEdit* editorPin_ = nullptr;
    QPushButton* scanBtn_ = nullptr;
    QPushButton* connectBtn_ = nullptr;
    QPushButton* historyBtn_ = nullptr;
    QHBoxLayout* favBar_ = nullptr;
    QLabel* kpi_ = nullptr;
    QLabel* stage_ = nullptr;
    QLineEdit* dirEdit_ = nullptr;
    QPushButton* chooseDirBtn_ = nullptr;
    QPushButton* openDirBtn_ = nullptr;
    QLabel* diskLbl_ = nullptr;
    QLabel* lastLbl_ = nullptr;
    ArcGauge* gaugeMain_ = nullptr;
    ArcGauge* gaugePack_ = nullptr;
    ArcGauge* gaugeCopy_ = nullptr;
    QProgressBar* progress_ = nullptr;
    QPlainTextEdit* log_ = nullptr;
    QPushButton* copyErrBtn_ = nullptr;
    QPushButton* filterBtn_ = nullptr;
    QPushButton* startBtn_ = nullptr;
    QStringList allLog_;
    QString lastError_;
    bool filterOn_ = false;
};

static int runCli(Config& config, const QStringList& args) {
    if (args.contains("--verify") && args.size() >= 3) {
        int index = args.indexOf("--verify");
        QString path = args.value(index + 1);
        IntegrityResult r = verifyIntegrity(path);
        if (!r.ok) {
            std::cerr << r.error.toStdString() << '\n';
            return 1;
        }
        std::cout << "crc32=" << r.crc32.toStdString()
                  << "\nsha256=" << r.sha256.toStdString()
                  << "\nbytes=" << r.bytes << '\n';
        return 0;
    }

    if (args.contains("--copy") && args.size() >= 4) {
        int index = args.indexOf("--copy");
        QString src = args.value(index + 1);
        QString dst = args.value(index + 2);
        if (!copyBuffered(src, dst)) {
            std::cerr << "Copy failed\n";
            return 1;
        }
        std::cout << "Copied " << src.toStdString()
                  << " -> " << dst.toStdString() << '\n';
        return 0;
    }

    bool silent = args.contains("--silent") || args.contains("--hidden");
    bool cli = args.contains("--cli") || silent;
    if (!cli) return -1;

    BackupCallbacks cb;
    cb.log = [](const QString& text) {
        std::cout << text.toStdString() << '\n';
    };
    cb.progress = [](int pct) {
        std::cout << "\r" << pct << '%' << std::flush;
    };
    QString error;
    bool ok = runBackup(config, cb, &error);
    if (!ok) {
        std::cerr << "\nERROR: " << error.toStdString() << '\n';
        return 1;
    }
    return 0;
}

int main(int argc, char* argv[]) {
    Config config = loadConfig();
    QStringList args;
    for (int i = 0; i < argc; ++i) args << QString::fromLocal8Bit(argv[i]);

    for (int i = 1; i < args.size(); ++i) {
        if (args[i] == "--server" && i + 1 < args.size())
            config.server = args[++i];
        else if (args[i] == "--pin" && i + 1 < args.size())
            config.loginPin = args[++i];
        else if (args[i] == "--backup-dir" && i + 1 < args.size())
            config.backupDir = args[++i];
        else if (args[i] == "--no-clean")
            config.noClean = true;
    }

    if (args.contains("--version") || args.contains("-v")) {
        std::cout << "homegrid-backup-cpp " << APP_VERSION << '\n';
        return 0;
    }
    if (args.contains("--help") || args.contains("-h")) {
        QCoreApplication::setApplicationName("HomeGrid Backup C++");
        std::cout <<
            "Usage: homegrid-backup-cpp [--gui|--cli|--silent|--hidden]\n"
            "       --server URL --pin PIN --backup-dir PATH\n"
            "       --verify PATH\n"
            "       --copy SRC DST\n";
        return 0;
    }

    const bool cliRequested = args.contains("--cli") ||
                              args.contains("--silent") ||
                              args.contains("--hidden") ||
                              args.contains("--verify") ||
                              args.contains("--copy") ||
                              args.contains("--version") ||
                              args.contains("-v");
    if (cliRequested) {
        QCoreApplication app(argc, argv);
        app.setApplicationName("HomeGrid Backup C++");
        app.setApplicationVersion(APP_VERSION);
        int cliResult = runCli(config, args);
        if (cliResult >= 0) return cliResult;
    }

    QApplication app(argc, argv);
    app.setApplicationName("HomeGrid Backup C++");
    app.setApplicationVersion(APP_VERSION);

    QSharedMemory singleInstance("HomeGridBackupCppSingleInstance");
    if (!singleInstance.create(1) && singleInstance.attach()) {
        std::cerr << "Another instance is already running\n";
        return 0;
    }

    MainWindow window(config);
    window.show();
    return app.exec();
}
