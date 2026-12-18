#include "UiDialogs.h"

#include "Files.h"
#include "Integrity.h"
#include "Scheduler.h"
#include "Benchmark.h"
#include "SpeedStats.h"

#include <QCheckBox>
#include <QComboBox>
#include <QDialogButtonBox>
#include <QDir>
#include <QFormLayout>
#include <QFileInfo>
#include <QHeaderView>
#include <QLabel>
#include <QLineEdit>
#include <QPushButton>
#include <QStorageInfo>
#include <QTableWidget>
#include <QTextEdit>
#include <QVBoxLayout>
#include <QJsonObject>
#include <QAbstractItemView>

SettingsDialog::SettingsDialog(AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    setWindowTitle("HomeGrid Backup - Settings");
    resize(620, 520);
    auto* layout = new QVBoxLayout(this);
    auto* form = new QFormLayout();

    auto* server = new QLineEdit(config.server);
    auto* loginPin = new QLineEdit(config.loginPin);
    loginPin->setEchoMode(QLineEdit::Password);
    auto* editorPin = new QLineEdit(config.editorPin);
    editorPin->setEchoMode(QLineEdit::Password);
    auto* backupDir = new QLineEdit(config.backupDir);
    auto* mirrorDir = new QLineEdit(config.mirrorDir);
    auto* networkDir = new QLineEdit(config.networkDir);
    auto* cloudRemote = new QLineEdit(config.cloudRemote);
    auto* cloudPath = new QLineEdit(config.cloudPath);
    auto* schedule = new QLineEdit(config.scheduleTime);
    auto* keep = new QLineEdit(QString::number(config.keepLast));
    auto* lang = new QComboBox();
    lang->addItem("English", "en");
    lang->addItem("Ukrainian", "uk");
    lang->setCurrentIndex(lang->findData(config.language));
    auto* theme = new QComboBox();
    theme->addItems({"dark", "light"});
    theme->setCurrentText(config.theme);
    auto* archive = new QComboBox();
    archive->addItems({"auto", "zip", "tar.zst"});
    archive->setCurrentText(config.archiveFormat);
    auto* local = new QCheckBox("Local storage");
    local->setChecked(config.localEnabled);
    auto* mirror = new QCheckBox("Mirror");
    mirror->setChecked(config.mirrorEnabled);
    auto* network = new QCheckBox("Network storage");
    network->setChecked(config.networkEnabled);
    auto* cloud = new QCheckBox("Cloud storage");
    cloud->setChecked(config.cloudEnabled);
    auto* tray = new QCheckBox("System tray");
    tray->setChecked(config.trayEnabled);

    form->addRow("Server", server);
    form->addRow("LOGIN PIN", loginPin);
    form->addRow("EDITOR PIN", editorPin);
    form->addRow("Backup folder", backupDir);
    form->addRow("Mirror folder", mirrorDir);
    form->addRow("Network folder", networkDir);
    form->addRow("Cloud remote", cloudRemote);
    form->addRow("Cloud path", cloudPath);
    form->addRow("Schedule (HH:MM)", schedule);
    form->addRow("Archives to keep", keep);
    form->addRow("Language", lang);
    form->addRow("Theme", theme);
    form->addRow("Archive format", archive);
    form->addRow(local);
    form->addRow(mirror);
    form->addRow(network);
    form->addRow(cloud);
    form->addRow(tray);
    layout->addLayout(form);

    auto* buttons =
        new QDialogButtonBox(QDialogButtonBox::Save |
                             QDialogButtonBox::Cancel);
    layout->addWidget(buttons);
    connect(buttons, &QDialogButtonBox::accepted, this, [&]() {
        config.server = server->text().trimmed();
        config.loginPin = loginPin->text().trimmed();
        config.editorPin = editorPin->text().trimmed();
        config.backupDir = backupDir->text().trimmed();
        config.mirrorDir = mirrorDir->text().trimmed();
        config.networkDir = networkDir->text().trimmed();
        config.cloudRemote = cloudRemote->text().trimmed();
        config.cloudPath = cloudPath->text().trimmed();
        config.scheduleTime = schedule->text().trimmed();
        config.keepLast = keep->text().toInt();
        config.language = lang->currentData().toString();
        config.theme = theme->currentText();
        config.archiveFormat = archive->currentText();
        config.localEnabled = local->isChecked();
        config.mirrorEnabled = mirror->isChecked();
        config.networkEnabled = network->isChecked();
        config.cloudEnabled = cloud->isChecked();
        config.trayEnabled = tray->isChecked();
        saveAppConfig(config);
        QString schedulerError;
        if (!schedule->text().isEmpty())
            installScheduledBackup(config, schedule->text(),
                                   &schedulerError);
        accept();
    });
    connect(buttons, &QDialogButtonBox::rejected, this, &QDialog::reject);
}

StatsDialog::StatsDialog(const AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    setWindowTitle("HomeGrid Backup - Statistics");
    resize(560, 360);
    auto* layout = new QVBoxLayout(this);
    QDir dir(config.backupDir);
    QStringList names =
        dir.entryList({"*.zip", "*.tar.zst"}, QDir::Files, QDir::Time);
    quint64 total = 0;
    for (const QString& name : names)
        total += QFileInfo(dir.filePath(name)).size();
    QStorageInfo storage(config.backupDir);
    storage.refresh();
    auto* text = new QTextEdit();
    text->setReadOnly(true);
    text->setPlainText(
        QString("Archives: %1\nSize: %2 MB\nFree disk: %3 GB")
            .arg(names.size())
            .arg(total / 1048576.0, 0, 'f', 1)
            .arg(storage.bytesFree() / 1073741824.0, 0, 'f', 1));
    layout->addWidget(text);
    auto* close =
        new QPushButton("Close");
    layout->addWidget(close);
    connect(close, &QPushButton::clicked, this, &QDialog::accept);
}

OperationsDialog::OperationsDialog(const AppConfig& config,
                                   QWidget* parent)
    : QDialog(parent) {
    setWindowTitle("HomeGrid Backup - Operations");
    resize(760, 430);
    auto* layout = new QVBoxLayout(this);
    auto* table = new QTableWidget();
    table->setColumnCount(4);
    table->setHorizontalHeaderLabels(
        {"Time", "Status", "Archive", "Size MB"});
    table->horizontalHeader()->setStretchLastSection(true);
    table->setEditTriggers(QAbstractItemView::NoEditTriggers);
    table->setRowCount(config.operationHistory.size());
    for (int i = 0; i < config.operationHistory.size(); ++i) {
        QJsonObject item =
            config.operationHistory.at(i).toObject();
        table->setItem(i, 0, new QTableWidgetItem(
            item.value("ts").toString()));
        table->setItem(i, 1, new QTableWidgetItem(
            item.value("status").toString()));
        table->setItem(i, 2, new QTableWidgetItem(
            item.value("archive").toString()));
        table->setItem(i, 3, new QTableWidgetItem(
            item.value("size_mb").toVariant().toString()));
    }
    layout->addWidget(table);
}

AnalyzerDialog::AnalyzerDialog(const AppConfig& config,
                               QWidget* parent)
    : QDialog(parent) {
    setWindowTitle("HomeGrid Backup - GFS / SHA-256 Analyzer");
    resize(760, 430);
    auto* layout = new QVBoxLayout(this);
    auto* table = new QTableWidget();
    table->setColumnCount(5);
    table->setHorizontalHeaderLabels(
        {"Archive", "CRC32", "SHA-256", "Size", "Status"});
    table->horizontalHeader()->setStretchLastSection(true);
    table->setEditTriggers(QAbstractItemView::NoEditTriggers);

    QDir dir(config.backupDir);
    QStringList names =
        dir.entryList({"*.zip", "*.tar.zst"}, QDir::Files, QDir::Time);
    table->setRowCount(names.size());
    int row = 0;
    for (const QString& name : names) {
        QString path = dir.filePath(name);
        IntegrityResult result;
        verifyIntegrity(path, result);
        table->setItem(row, 0, new QTableWidgetItem(name));
        table->setItem(row, 1,
                       new QTableWidgetItem(result.crc32));
        table->setItem(row, 2,
                       new QTableWidgetItem(result.sha256));
        table->setItem(row, 3,
                       new QTableWidgetItem(
                           QString::number(
                               QFileInfo(path).size() / 1048576.0, 'f', 1)));
        table->setItem(row, 4,
                       new QTableWidgetItem(
                           result.ok ? "OK" : result.error));
        ++row;
    }
    layout->addWidget(table);
}

ReportDialog::ReportDialog(const AppConfig& config,
                           QWidget* parent)
    : QDialog(parent) {
    setWindowTitle("HomeGrid Backup - Report");
    resize(620, 390);
    auto* layout = new QVBoxLayout(this);
    auto* text = new QTextEdit();
    text->setReadOnly(true);
    QDir dir(config.backupDir);
    QStringList names =
        dir.entryList({"*.zip", "*.tar.zst"}, QDir::Files, QDir::Time);
    if (names.isEmpty()) {
        text->setPlainText("No backup archives found.");
    } else {
        QString latest = dir.filePath(names.first());
        IntegrityResult result;
        verifyIntegrity(latest, result);
        text->setPlainText(
            QString("Latest archive: %1\nSize: %2 MB\n"
                    "CRC32: %3\nSHA-256: %4\nStatus: %5")
                .arg(names.first())
                .arg(QFileInfo(latest).size() / 1048576.0, 0, 'f', 1)
                .arg(result.crc32)
                .arg(result.sha256)
                .arg(result.ok ? "OK" : result.error));
    }
    layout->addWidget(text);
}

BenchmarkDialog::BenchmarkDialog(const AppConfig& config,
                                 QWidget* parent)
    : QDialog(parent) {
    setWindowTitle("HomeGrid Backup - Local Benchmark");
    resize(520, 300);
    auto* layout = new QVBoxLayout(this);
    QJsonObject result = runLocalBenchmark(config.backupDir);
    auto* text = new QTextEdit();
    text->setReadOnly(true);
    text->setPlainText(
        QString("CPU/SHA: %1 MB/s\n"
                "Disk write: %2 MB/s\n"
                "Disk read: %3 MB/s")
            .arg(result.value("sha_mbs").toDouble(), 0, 'f', 1)
            .arg(result.value("disk_w_mbs").toDouble(), 0, 'f', 1)
            .arg(result.value("disk_r_mbs").toDouble(), 0, 'f', 1));
    layout->addWidget(text);
}

GlobalStatsDialog::GlobalStatsDialog(AppConfig& config,
                                     QWidget* parent)
    : QDialog(parent) {
    setWindowTitle("HomeGrid Backup - Global Speed Statistics");
    resize(700, 420);
    auto* layout = new QVBoxLayout(this);
    auto* text = new QTextEdit();
    text->setReadOnly(true);
    SpeedStats stats = submitAndFetchGlobalStats(config);
    if (stats.rows.isEmpty()) {
        text->setPlainText(
            stats.cacheUsed
                ? "No cached global samples."
                : "Global statistics unavailable: " + stats.error);
    } else {
        text->setPlainText(
            QString("%1 global samples%2")
                .arg(stats.samples)
                .arg(stats.cacheUsed ? " (cache)" : ""));
    }
    layout->addWidget(text);
}
