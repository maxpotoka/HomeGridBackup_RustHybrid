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

static const char* APP_VERSION = "5.0.0-cpp";
static const char* DEFAULT_CLIENT_TOKEN =
    "pK5hquN9wdrSgIr55FR0WyL16qnpC_cEf1Y6jUjyd14";

struct Config {
    QString server;
    QString loginPin;
    QString editorPin;
    QString sessionToken;
    QString clientToken = DEFAULT_CLIENT_TOKEN;
    QString backupDir;
    QString mirrorDir;
    bool localEnabled = true;
    bool mirrorEnabled = false;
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
    c.mirrorDir = o.value("mirror_dir").toString();
    c.localEnabled = o.value("local_enabled").toBool(true);
    c.mirrorEnabled = o.value("mirror_enabled").toBool(false);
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
    o["mirror_dir"] = c.mirrorDir;
    o["local_enabled"] = c.localEnabled;
    o["mirror_enabled"] = c.mirrorEnabled;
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

    if (config.mirrorEnabled && !config.mirrorDir.isEmpty()) {
        const fs::path mirrorDir = expandPath(config.mirrorDir);
        fs::create_directories(mirrorDir, ec);
        if (!ec) {
            fs::copy_file(finalPath, mirrorDir / finalPath.filename(),
                          fs::copy_options::overwrite_existing, ec);
            fs::copy_file(finalQt.toStdString() + ".sha256",
                          mirrorDir / (finalPath.filename().string() + ".sha256"),
                          fs::copy_options::overwrite_existing, ec);
        }
    }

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
    cppConfig.mirrorDir = config.mirrorDir;
    cppConfig.localEnabled = config.localEnabled;
    cppConfig.mirrorEnabled = config.mirrorEnabled;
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

class MainWindow : public QMainWindow {
public:
    explicit MainWindow(Config config)
        : config_(std::move(config)) {
        setWindowTitle("HomeGrid Backup C++");
        resize(760, 500);

        cppConfig_.server = config_.server;
        cppConfig_.loginPin = config_.loginPin;
        cppConfig_.editorPin = config_.editorPin;
        cppConfig_.sessionToken = config_.sessionToken;
        cppConfig_.clientToken = config_.clientToken;
        cppConfig_.backupDir = config_.backupDir;
        cppConfig_.mirrorDir = config_.mirrorDir;
        cppConfig_.localEnabled = config_.localEnabled;
        cppConfig_.mirrorEnabled = config_.mirrorEnabled;
        cppConfig_.noClean = config_.noClean;
        cppConfig_.keepLast = config_.keepLast;
        cppConfig_.language = config_.language;

        auto* fileMenu = menuBar()->addMenu("File");
        QAction* openFolder = fileMenu->addAction("Open backup folder");
        connect(openFolder, &QAction::triggered, this, [this]() {
            openPathNative(cppConfig_.backupDir);
        });
        QAction* exitAction = fileMenu->addAction("Exit");
        connect(exitAction, &QAction::triggered, this, &QWidget::close);
        auto* toolsMenu = menuBar()->addMenu("Tools");
        QAction* settingsAction = toolsMenu->addAction("Settings");
        connect(settingsAction, &QAction::triggered, this, [this]() {
            SettingsDialog dialog(cppConfig_, this);
            dialog.exec();
        });
        QAction* statsAction = toolsMenu->addAction("Statistics");
        connect(statsAction, &QAction::triggered, this, [this]() {
            StatsDialog dialog(cppConfig_, this);
            dialog.exec();
        });
        QAction* operationsAction = toolsMenu->addAction("Operations");
        connect(operationsAction, &QAction::triggered, this, [this]() {
            OperationsDialog dialog(cppConfig_, this);
            dialog.exec();
        });
        QAction* analyzerAction =
            toolsMenu->addAction("GFS / SHA-256 Analyzer");
        connect(analyzerAction, &QAction::triggered, this, [this]() {
            AnalyzerDialog dialog(cppConfig_, this);
            dialog.exec();
        });
        QAction* reportAction = toolsMenu->addAction("Report");
        connect(reportAction, &QAction::triggered, this, [this]() {
            ReportDialog dialog(cppConfig_, this);
            dialog.exec();
        });
        QAction* lanAction = toolsMenu->addAction("Scan LAN");
        connect(lanAction, &QAction::triggered, this, [this]() {
            log_->append("Scanning LAN for HomeGrid Monitor...");
            std::thread([this]() {
                QStringList servers = scanLanServers();
                QString text = servers.isEmpty()
                    ? "No servers found."
                    : "Found: " + servers.join(", ");
                QMetaObject::invokeMethod(this, [this, text]() {
                    log_->append(text);
                }, Qt::QueuedConnection);
            }).detach();
        });
        QAction* benchmarkAction =
            toolsMenu->addAction("Local Benchmark");
        connect(benchmarkAction, &QAction::triggered, this, [this]() {
            BenchmarkDialog dialog(cppConfig_, this);
            dialog.exec();
        });
        QAction* globalStatsAction =
            toolsMenu->addAction("Global Speed Statistics");
        connect(globalStatsAction, &QAction::triggered, this, [this]() {
            GlobalStatsDialog dialog(cppConfig_, this);
            dialog.exec();
        });

        auto* central = new QWidget(this);
        auto* layout = new QVBoxLayout(central);
        server_ = new QLineEdit(config_.server, central);
        pin_ = new QLineEdit(config_.loginPin, central);
        pin_->setEchoMode(QLineEdit::Password);
        progress_ = new QProgressBar(central);
        log_ = new QTextEdit(central);
        log_->setReadOnly(true);

        layout->addWidget(new QLabel("Server:"));
        layout->addWidget(server_);
        layout->addWidget(new QLabel("LOGIN PIN:"));
        layout->addWidget(pin_);
        layout->addWidget(progress_);

        start_ = new QPushButton("Start backup");
        layout->addWidget(start_);
        layout->addWidget(log_);
        setCentralWidget(central);

        connect(start_, &QPushButton::clicked, this, &MainWindow::startBackup);
    }

private:
    void startBackup() {
        config_.server = server_->text().trimmed();
        config_.loginPin = pin_->text().trimmed();
        start_->setEnabled(false);
        progress_->setValue(0);
        log_->clear();

        std::thread([this]() {
            QString error;
            BackupCallbacks cb;
            cb.log = [this](const QString& text) {
                QMetaObject::invokeMethod(this, [this, text]() {
                    log_->append(text);
                }, Qt::QueuedConnection);
            };
            cb.progress = [this](int pct) {
                QMetaObject::invokeMethod(this, [this, pct]() {
                    progress_->setValue(pct);
                }, Qt::QueuedConnection);
            };
            bool ok = runBackup(config_, cb, &error);
            QMetaObject::invokeMethod(this, [this, ok, error]() {
                start_->setEnabled(true);
                if (!ok) {
                    log_->append("ERROR: " + error);
                    QMessageBox::warning(this, "Backup failed", error);
                }
            }, Qt::QueuedConnection);
        }).detach();
    }

    Config config_;
    AppConfig cppConfig_;
    QLineEdit* server_ = nullptr;
    QLineEdit* pin_ = nullptr;
    QProgressBar* progress_ = nullptr;
    QTextEdit* log_ = nullptr;
    QPushButton* start_ = nullptr;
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
