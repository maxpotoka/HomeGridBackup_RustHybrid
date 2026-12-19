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
#include <QListWidget>
#include <QStackedWidget>
#include <QSpinBox>
#include <QFileDialog>
#include <QDialogButtonBox>
#include <QFormLayout>
#include <QPushButton>
#include <QStorageInfo>
#include <QTableWidget>
#include <QTextEdit>
#include <QVBoxLayout>
#include <QJsonObject>
#include <QAbstractItemView>

SettingsDialog::SettingsDialog(AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    const bool uk = config.language == "uk";
    auto T = [uk](const char* ua, const char* en) {
        return QString::fromUtf8(uk ? ua : en);
    };
    setWindowTitle(T("HomeGrid Backup - Налаштування", "HomeGrid Backup - Settings"));
    resize(780, 520);

    auto* root = new QVBoxLayout(this);
    auto* body = new QHBoxLayout();
    auto* nav = new QListWidget(this);
    nav->setFixedWidth(200);
    nav->addItem(T("Зберігання та GFS", "Storage & GFS"));
    nav->addItem(T("Розклад та запуск", "Schedule & launch"));
    nav->addItem(T("Інтерфейс", "Interface"));
    nav->addItem(T("Трей та безпека", "Tray & security"));
    auto* pages = new QStackedWidget(this);
    body->addWidget(nav);
    body->addWidget(pages, 1);
    root->addLayout(body, 1);

    // Page 0: storage & GFS
    auto* p0 = new QWidget(this);
    auto* f0 = new QFormLayout(p0);
    auto* localCheck = new QCheckBox(T("Локальне сховище", "Local storage"), p0);
    localCheck->setChecked(config.localEnabled);
    auto* backupDir = new QLineEdit(config.backupDir, p0);
    auto* pickDir = new QPushButton(T("Обрати", "Choose"), p0);
    QObject::connect(pickDir, &QPushButton::clicked, p0, [=]() {
        QString d = QFileDialog::getExistingDirectory(p0, T("Оберіть папку", "Choose folder"),
                                                      backupDir->text());
        if (!d.isEmpty()) backupDir->setText(d);
    });
    auto* dirRow = new QHBoxLayout();
    dirRow->addWidget(backupDir, 1);
    dirRow->addWidget(pickDir);
    auto* logsDir = new QLineEdit(config.logsDir, p0);
    logsDir->setPlaceholderText(T("як папка архівів", "same as archive folder"));
    auto* pickLogs = new QPushButton(T("Обрати", "Choose"), p0);
    QObject::connect(pickLogs, &QPushButton::clicked, p0, [=]() {
        QString d = QFileDialog::getExistingDirectory(p0, T("Оберіть папку логів", "Choose logs folder"),
                                                      logsDir->text());
        if (!d.isEmpty()) logsDir->setText(d);
    });
    auto* logsRow = new QHBoxLayout();
    logsRow->addWidget(logsDir, 1);
    logsRow->addWidget(pickLogs);
    auto* keep = new QSpinBox(p0);
    keep->setRange(1, 1000);
    keep->setValue(config.keepLast);
    auto* daily = new QSpinBox(p0);
    daily->setRange(0, 365);
    daily->setValue(config.dailyDays);
    auto* today = new QSpinBox(p0);
    today->setRange(0, 50);
    today->setValue(config.todayMax);
    auto* weekly = new QSpinBox(p0);
    weekly->setRange(0, 520);
    weekly->setValue(config.weeklyCount);
    auto* monthly = new QSpinBox(p0);
    monthly->setRange(0, 240);
    monthly->setValue(config.monthlyCount);
    auto* yearly = new QSpinBox(p0);
    yearly->setRange(0, 50);
    yearly->setValue(config.yearlyCount);
    auto* archive = new QComboBox(p0);
    archive->addItems({"auto", "zip", "tar.zst"});
    archive->setCurrentText(config.archiveFormat);
    auto* deleteMode = new QComboBox(p0);
    deleteMode->addItem(T("Кошик", "Trash"), "trash");
    deleteMode->addItem(T("Напряму", "Direct"), "direct");
    deleteMode->setCurrentIndex(deleteMode->findData(config.deleteMode));
    f0->addRow(localCheck);
    f0->addRow(T("Локальна папка:", "Local folder:"), dirRow);
    f0->addRow(T("Папка логів:", "Logs folder:"), logsRow);
    f0->addRow(T("Архівів зберігати:", "Archives to keep:"), keep);
    f0->addRow(T("GFS: щоденних днів", "GFS: daily days"), daily);
    f0->addRow(T("GFS: архівів на день", "GFS: archives per day"), today);
    f0->addRow(T("GFS: тижневих", "GFS: weekly"), weekly);
    f0->addRow(T("GFS: місячних", "GFS: monthly"), monthly);
    f0->addRow(T("GFS: річних", "GFS: yearly"), yearly);
    f0->addRow(T("Формат архіву:", "Archive format:"), archive);
    f0->addRow(T("Видалення:", "Deletion:"), deleteMode);
    pages->addWidget(p0);

    // Page 1: schedule
    auto* p1 = new QWidget(this);
    auto* f1 = new QFormLayout(p1);
    auto* hour = new QSpinBox(p1);
    hour->setRange(0, 23);
    auto* minute = new QSpinBox(p1);
    minute->setRange(0, 59);
    const QStringList hm = config.scheduleTime.split(':');
    hour->setValue(hm.value(0).toInt());
    minute->setValue(hm.value(1).toInt());
    auto* timeRow = new QHBoxLayout();
    timeRow->addWidget(hour);
    timeRow->addWidget(new QLabel(":", p1));
    timeRow->addWidget(minute);
    timeRow->addStretch(1);
    auto* missed = new QCheckBox(T("Запускати пропущений бекап", "Run missed backup"), p1);
    missed->setChecked(config.schedMissed);
    auto* wake = new QCheckBox(T("Будити комп'ютер для бекапу", "Wake computer for backup"), p1);
    wake->setChecked(config.schedWake);
    auto* schedMsg = new QLabel(p1);
    schedMsg->setWordWrap(true);
    auto* addTask = new QPushButton(T("Додати в планувальник", "Add to scheduler"), p1);
    auto* delTask = new QPushButton(T("Видалити з планувальника", "Remove from scheduler"), p1);
    auto* taskRow = new QHBoxLayout();
    taskRow->addWidget(addTask);
    taskRow->addWidget(delTask);
    taskRow->addStretch(1);
    f1->addRow(T("Час запуску:", "Run time:"), timeRow);
    f1->addRow(missed);
    f1->addRow(wake);
    f1->addRow(taskRow);
    f1->addRow(schedMsg);
    pages->addWidget(p1);

    // Page 2: interface
    auto* p2 = new QWidget(this);
    auto* f2 = new QFormLayout(p2);
    auto* lang = new QComboBox(p2);
    lang->addItem("Українська", "uk");
    lang->addItem("English", "en");
    lang->setCurrentIndex(lang->findData(config.language));
    auto* theme = new QComboBox(p2);
    theme->addItem(T("Темна тема", "Dark theme"), "dark");
    theme->addItem(T("Світла тема", "Light theme"), "light");
    theme->setCurrentIndex(theme->findData(config.theme));
    auto* scale = new QComboBox(p2);
    scale->addItem(T("Авто", "Auto"), "auto");
    scale->addItem("100%", "100");
    scale->addItem("125%", "125");
    scale->addItem("150%", "150");
    scale->setCurrentIndex(scale->findData(config.uiScale));
    auto* langNote = new QLabel(
        T("Мова та тема застосуються після перезапуску програми.",
          "Language and theme apply after restarting the app."), p2);
    langNote->setWordWrap(true);
    f2->addRow(T("Мова:", "Language:"), lang);
    f2->addRow(T("Тема:", "Theme:"), theme);
    f2->addRow(T("Масштаб:", "Scale:"), scale);
    f2->addRow(langNote);
    pages->addWidget(p2);

    // Page 3: tray & security
    auto* p3 = new QWidget(this);
    auto* f3 = new QFormLayout(p3);
    auto* server = new QLineEdit(config.server, p3);
    auto* loginPin = new QLineEdit(config.loginPin, p3);
    loginPin->setEchoMode(QLineEdit::Password);
    auto* editorPin = new QLineEdit(config.editorPin, p3);
    editorPin->setEchoMode(QLineEdit::Password);
    auto* tray = new QCheckBox(T("Показувати іконку в треї", "Show tray icon"), p3);
    tray->setChecked(config.trayEnabled);
    auto* minTray = new QCheckBox(T("Згортати в трей", "Minimize to tray"), p3);
    minTray->setChecked(config.minimizeToTray);
    auto* noClean = new QCheckBox(T("Не очищати старі архіви", "Do not clean old archives"), p3);
    noClean->setChecked(config.noClean);
    f3->addRow(T("Сервер:", "Server:"), server);
    f3->addRow("LOGIN PIN:", loginPin);
    f3->addRow("EDITOR PIN:", editorPin);
    f3->addRow(tray);
    f3->addRow(minTray);
    f3->addRow(noClean);
    pages->addWidget(p3);

    QObject::connect(nav, &QListWidget::currentRowChanged, pages,
                     &QStackedWidget::setCurrentIndex);
    nav->setCurrentRow(0);

    // Scheduler actions
    auto timeText = [hour, minute]() {
        return QString("%1:%2").arg(hour->value(), 2, 10, QChar('0'))
            .arg(minute->value(), 2, 10, QChar('0'));
    };
    QObject::connect(addTask, &QPushButton::clicked, this, [=, &config]() {
        AppConfig tmp = config;
        tmp.scheduleTime = timeText();
        tmp.schedMissed = missed->isChecked();
        tmp.schedWake = wake->isChecked();
        QString err;
        bool ok = installScheduledBackup(tmp, tmp.scheduleTime, &err);
        schedMsg->setText(ok ? T("Завдання додано в планувальник.", "Task added to scheduler.")
                             : err);
    });
    QObject::connect(delTask, &QPushButton::clicked, this, [=]() {
        QString err;
        bool ok = removeScheduledBackup(&err);
        schedMsg->setText(ok ? T("Завдання видалено.", "Task removed.") : err);
    });

    // Buttons
    auto* buttons = new QDialogButtonBox(QDialogButtonBox::Save | QDialogButtonBox::Cancel, this);
    root->addWidget(buttons);
    QObject::connect(buttons, &QDialogButtonBox::accepted, this, [=, &config]() {
        config.localEnabled = localCheck->isChecked();
        config.backupDir = backupDir->text().trimmed();
        config.logsDir = logsDir->text().trimmed();
        config.keepLast = keep->value();
        config.dailyDays = daily->value();
        config.todayMax = today->value();
        config.weeklyCount = weekly->value();
        config.monthlyCount = monthly->value();
        config.yearlyCount = yearly->value();
        config.archiveFormat = archive->currentText();
        config.deleteMode = deleteMode->currentData().toString();
        config.scheduleTime = timeText();
        config.schedMissed = missed->isChecked();
        config.schedWake = wake->isChecked();
        config.language = lang->currentData().toString();
        config.theme = theme->currentData().toString();
        config.uiScale = scale->currentData().toString();
        config.server = server->text().trimmed();
        config.loginPin = loginPin->text().trimmed();
        config.editorPin = editorPin->text().trimmed();
        config.trayEnabled = tray->isChecked();
        config.minimizeToTray = minTray->isChecked();
        config.noClean = noClean->isChecked();
        saveAppConfig(config);
        accept();
    });
    QObject::connect(buttons, &QDialogButtonBox::rejected, this, &QDialog::reject);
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
        IntegrityResult result = verifyIntegrity(path);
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
        IntegrityResult result = verifyIntegrity(latest);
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
