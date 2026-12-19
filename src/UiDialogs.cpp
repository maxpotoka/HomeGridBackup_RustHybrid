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
#include <QDoubleSpinBox>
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
#include <QPainter>
#include <QProgressBar>
#include <QGridLayout>
#include <QDateTime>
#include <QFrame>
#include <QMouseEvent>
#include <QToolTip>
#include <QMessageBox>
#include <thread>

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
    auto* minMb = new QDoubleSpinBox(p0);
    minMb->setRange(0, 100000);
    minMb->setValue(config.minArchiveMb);
    auto* minRatio = new QDoubleSpinBox(p0);
    minRatio->setRange(0, 0.95);
    minRatio->setSingleStep(0.05);
    minRatio->setValue(config.minRatio);
    f0->addRow(T("Мін. розмір архіву, МБ", "Min archive size, MB"), minMb);
    f0->addRow(T("Мін. співвідношення до медіани", "Min ratio to median"), minRatio);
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
        config.minArchiveMb = minMb->value();
        config.minRatio = minRatio->value();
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

namespace {

QString tr2(const AppConfig& c, const char* ua, const char* en) {
    return QString::fromUtf8(c.language == "uk" ? ua : en);
}

QFrame* metricCard(QWidget* parent, const QString& caption,
                   const QString& value, const QString& sub) {
    auto* f = new QFrame(parent);
    f->setProperty("card", true);
    auto* l = new QVBoxLayout(f);
    auto* cap = new QLabel(caption, f);
    cap->setStyleSheet("font-size: 11px; opacity: 0.8;");
    auto* val = new QLabel(value, f);
    QFont vf = val->font();
    vf.setBold(true);
    vf.setPointSize(vf.pointSize() + 4);
    val->setFont(vf);
    auto* s = new QLabel(sub, f);
    s->setStyleSheet("font-size: 11px; opacity: 0.7;");
    l->addWidget(cap);
    l->addWidget(val);
    l->addWidget(s);
    return f;
}

QStringList archiveNames(const QString& dirPath) {
    QDir dir(dirPath);
    return dir.entryList({"*.zip", "*.tar.zst"}, QDir::Files, QDir::Time);
}

QString mb(qint64 bytes) {
    return QString::number(bytes / 1048576.0, 'f', 1);
}

// Monthly bar chart: archive counts for the last 12 months.
class MonthlyChart : public QWidget {
public:
    MonthlyChart(const QVector<QPair<QString, int>>& months, QWidget* parent)
        : QWidget(parent), months_(months) {
        setMinimumHeight(180);
        setMouseTracking(true);
    }
    void setData(const QVector<QPair<QString, int>>& months) {
        months_ = months;
        update();
    }

protected:
    void mouseMoveEvent(QMouseEvent* e) override {
        if (months_.isEmpty()) return;
        const double slot = double(width() - 80) / months_.size();
        int i = int((e->x() - 40) / slot);
        if (i < 0 || i >= months_.size()) { QToolTip::hideText(); return; }
        QToolTip::showText(e->globalPos(),
            QString("%1: %2").arg(months_[i].first).arg(months_[i].second), this);
    }

protected:
    void paintEvent(QPaintEvent*) override {
        QPainter p(this);
        p.setRenderHint(QPainter::Antialiasing);
        const int padX = 40, top = 20, bottom = height() - 30;
        int maxV = 1;
        for (auto& m : months_) maxV = qMax(maxV, m.second);
        const double slot = double(width() - padX * 2) / qMax<int>(1, months_.size());
        p.setPen(QPen(palette().color(QPalette::Mid), 1, Qt::DashLine));
        for (int i = 1; i <= 4; ++i) {
            int gy = bottom - (bottom - top) * i / 4;
            p.drawLine(padX - 6, gy, width() - padX + 6, gy);
        }
        for (int i = 0; i < months_.size(); ++i) {
            const double cx = padX + slot * (i + 0.5);
            const double barW = qMin(40.0, qMax(16.0, slot * 0.5));
            const int v = months_[i].second;
            if (v > 0) {
                int h = qMax(6, int((bottom - top) * v / maxV));
                p.setPen(Qt::NoPen);
                p.setBrush(QColor("#10b981"));
                p.drawRoundedRect(QRectF(cx - barW / 2, bottom - h, barW, h), 4, 4);
            }
            p.setPen(palette().color(QPalette::WindowText));
            p.drawText(QRectF(cx - slot / 2, bottom + 2, slot, 20), Qt::AlignCenter,
                       months_[i].first);
            if (v > 0) {
                int h = qMax(6, int((bottom - top) * v / maxV));
                p.drawText(QRectF(cx - slot / 2, bottom - h - 18, slot, 16),
                           Qt::AlignCenter, QString::number(v));
            }
        }
    }

private:
    QVector<QPair<QString, int>> months_;
};

} // namespace

StatsDialog::StatsDialog(const AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    setWindowTitle(tr2(config, "HomeGrid Backup - Статистика", "HomeGrid Backup - Statistics"));
    resize(820, 580);
    auto* layout = new QVBoxLayout(this);

    const QString dirPath = config.backupDir;
    const QStringList names = archiveNames(dirPath);
    const QDate today = QDate::currentDate();
    int cToday = 0, cWeek = 0, cMonth = 0, withSha = 0;
    qint64 bytesAll = 0;
    QList<QDate> dates;
    for (const QString& name : names) {
        QFileInfo fi(QDir(dirPath).filePath(name));
        const QDate d = fi.lastModified().date();
        dates.append(d);
        bytesAll += fi.size();
        if (d == today) ++cToday;
        if (d.daysTo(today) < 7) ++cWeek;
        if (d.year() == today.year() && d.month() == today.month()) ++cMonth;
        if (QFile::exists(fi.filePath() + ".sha256")) ++withSha;
    }
    const int cAll = names.size();

    auto* grid = new QGridLayout();
    grid->addWidget(metricCard(this, tr2(config, "Сьогодні", "Today"),
        QString::number(cToday), tr2(config, "архівів", "archives")), 0, 0);
    grid->addWidget(metricCard(this, tr2(config, "Тиждень", "This week"),
        QString::number(cWeek), tr2(config, "архівів", "archives")), 0, 1);
    grid->addWidget(metricCard(this, tr2(config, "Місяць", "This month"),
        QString::number(cMonth), tr2(config, "архівів", "archives")), 0, 2);
    grid->addWidget(metricCard(this, tr2(config, "Усього", "All time"),
        QString::number(cAll), QString("%1 MB").arg(mb(bytesAll))), 0, 3);
    layout->addLayout(grid);

    const int pct = cAll > 0 ? int(100.0 * withSha / cAll) : 100;
    layout->addWidget(metricCard(this, tr2(config, "Захист SHA-256", "SHA-256 coverage"),
        QString("%1%").arg(pct),
        tr2(config, "з .sha256 файлом: ", "with .sha256 file: ") +
            QString("%1 / %2").arg(withSha).arg(cAll)));

    // Period selector: daily buckets for 7/30/90 days, monthly for all time.
    auto* periodRow = new QHBoxLayout();
    periodRow->addWidget(new QLabel(tr2(config, "Період:", "Period:"), this));
    auto* chartTitle = new QLabel(this);
    auto* chart = new MonthlyChart({}, this);
    chart->setMinimumHeight(200);
    auto build = [=](int days) {
        QVector<QPair<QString, int>> out;
        if (days > 0) {
            for (int i = days - 1; i >= 0; --i) {
                const QDate d = today.addDays(-i);
                int n = 0;
                for (const QDate& x : dates) if (x == d) ++n;
                out.append({d.toString("dd.MM"), n});
            }
            chartTitle->setText(tr2(config, "Архіви по днях", "Archives per day"));
        } else {
            for (int i = 11; i >= 0; --i) {
                const QDate m = QDate(today.year(), today.month(), 1).addMonths(-i);
                int n = 0;
                for (const QDate& x : dates)
                    if (x.year() == m.year() && x.month() == m.month()) ++n;
                out.append({m.toString("MM.yy"), n});
            }
            chartTitle->setText(tr2(config, "Архіви по місяцях (12 місяців)",
                                    "Archives per month (12 months)"));
        }
        chart->setData(out);
    };
    const QList<QPair<int, QString>> periods = {
        {7, tr2(config, "7 днів", "7 days")},
        {30, tr2(config, "30 днів", "30 days")},
        {90, tr2(config, "90 днів", "90 days")},
        {0, tr2(config, "Усі", "All")}};
    for (const auto& p : periods) {
        auto* b = new QPushButton(p.second, this);
        periodRow->addWidget(b);
        connect(b, &QPushButton::clicked, this, [=]() { build(p.first); });
    }
    periodRow->addStretch(1);
    layout->addLayout(periodRow);
    layout->addWidget(chartTitle);
    layout->addWidget(chart, 1);
    build(0);

    auto* close = new QPushButton(tr2(config, "Закрити", "Close"), this);
    layout->addWidget(close, 0, Qt::AlignRight);
    connect(close, &QPushButton::clicked, this, &QDialog::accept);
}

OperationsDialog::OperationsDialog(const AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    setWindowTitle(tr2(config, "HomeGrid Backup - Журнал операцій",
                       "HomeGrid Backup - Operations"));
    resize(820, 480);
    auto* layout = new QVBoxLayout(this);
    layout->addWidget(new QLabel(tr2(config,
        "Останні 25 операцій (найновіші зверху):",
        "Last 25 operations (newest first):"), this));
    auto* table = new QTableWidget(this);
    table->setColumnCount(4);
    table->setHorizontalHeaderLabels({
        tr2(config, "Час", "Time"), tr2(config, "Статус", "Status"),
        tr2(config, "Архів", "Archive"), tr2(config, "Розмір, МБ", "Size, MB")});
    table->horizontalHeader()->setStretchLastSection(true);
    table->setEditTriggers(QAbstractItemView::NoEditTriggers);
    table->verticalHeader()->setVisible(false);
    QList<QJsonObject> rows;
    const int total = config.operationHistory.size();
    for (int i = total - 1; i >= 0 && rows.size() < 25; --i)
        rows.append(config.operationHistory.at(i).toObject());
    if (rows.isEmpty()) {
        // Same as core/engine.py: seed from the newest archives on disk.
        QDir dir(config.backupDir);
        for (const QString& name : archiveNames(config.backupDir)) {
            if (rows.size() >= 25) break;
            QFileInfo fi(dir.filePath(name));
            QJsonObject o;
            o["ts"] = fi.lastModified().toString("yyyy-MM-dd HH:mm:ss");
            o["status"] = "ok";
            o["archive"] = name;
            o["size_mb"] = QString::number(fi.size() / 1048576.0, 'f', 1);
            rows.append(o);
        }
    }
    table->setRowCount(rows.size());
    for (int r = 0; r < rows.size(); ++r) {
        const QJsonObject& item = rows[r];
        table->setItem(r, 0, new QTableWidgetItem(item.value("ts").toString()));
        table->setItem(r, 1, new QTableWidgetItem(item.value("status").toString()));
        table->setItem(r, 2, new QTableWidgetItem(item.value("archive").toString()));
        table->setItem(r, 3, new QTableWidgetItem(item.value("size_mb").toVariant().toString()));
    }
    layout->addWidget(table, 1);
    auto* close = new QPushButton(tr2(config, "Закрити", "Close"), this);
    layout->addWidget(close, 0, Qt::AlignRight);
    connect(close, &QPushButton::clicked, this, &QDialog::accept);
}

AnalyzerDialog::AnalyzerDialog(const AppConfig& config, QWidget* parent)
    : QDialog(parent), config_(config) {
    setWindowTitle(tr2(config, "HomeGrid Backup - Перевірка GFS / SHA-256",
                       "HomeGrid Backup - GFS / SHA-256 analyzer"));
    resize(860, 520);
    auto* layout = new QVBoxLayout(this);

    auto* top = new QHBoxLayout();
    verifyBtn_ = new QPushButton(tr2(config, "Перевірити SHA-256 + CRC32",
                                     "Verify SHA-256 + CRC32"), this);
    delBtn_ = new QPushButton(tr2(config, "Видалити пошкоджені", "Delete damaged"), this);
    auto* noShaBtn = new QPushButton(this);
    top->addWidget(noShaBtn);
    connect(noShaBtn, &QPushButton::clicked, this, [this, noShaBtn, config]() {
        QStringList miss;
        for (const QString& n : archiveNames(config.backupDir))
            if (!QFile::exists(QDir(config.backupDir).filePath(n) + ".sha256")) miss << n;
        if (miss.isEmpty()) {
            QMessageBox::information(this, tr2(config, "Перевірка SHA-256", "SHA-256 check"),
                tr2(config, "Усі архіви мають .sha256 файл.", "All archives have a .sha256 file."));
            return;
        }
        QString text = tr2(config, "Архіви без .sha256 файлу:\n\n", "Archives without .sha256 file:\n\n");
        const int shown = qMin<int>(12, miss.size());
        for (int i = 0; i < shown; ++i) text += "• " + miss[i] + "\n";
        if (miss.size() > shown)
            text += QString("… +%1").arg(miss.size() - shown);
        QMessageBox::information(this, tr2(config, "Перевірка SHA-256", "SHA-256 check"), text);
    });
    noShaBtn->setText(tr2(config, "Без .sha256", "Without .sha256"));
    delBtn_->setEnabled(false);
    top->addWidget(verifyBtn_);
    top->addWidget(delBtn_);
    top->addStretch(1);
    layout->addLayout(top);

    progress_ = new QProgressBar(this);
    progress_->setRange(0, 100);
    layout->addWidget(progress_);
    status_ = new QLabel(this);
    layout->addWidget(status_);

    table_ = new QTableWidget(this);
    table_->setColumnCount(5);
    table_->setHorizontalHeaderLabels({
        tr2(config, "Архів", "Archive"), tr2(config, "Розмір, МБ", "Size, MB"),
        "CRC32", tr2(config, "SHA-256 файл", "SHA-256 file"),
        tr2(config, "Статус", "Status")});
    table_->horizontalHeader()->setStretchLastSection(true);
    table_->setEditTriggers(QAbstractItemView::NoEditTriggers);
    table_->verticalHeader()->setVisible(false);
    layout->addWidget(table_, 1);

    auto* close = new QPushButton(tr2(config, "Закрити", "Close"), this);
    layout->addWidget(close, 0, Qt::AlignRight);
    connect(close, &QPushButton::clicked, this, &QDialog::accept);
    connect(verifyBtn_, &QPushButton::clicked, this, &AnalyzerDialog::runVerify);
    connect(delBtn_, &QPushButton::clicked, this, &AnalyzerDialog::deleteDamaged);

    // Show the list immediately, without checksums.
    const QStringList names = archiveNames(config.backupDir);
    table_->setRowCount(names.size());
    for (int r = 0; r < names.size(); ++r) {
        QFileInfo fi(QDir(config.backupDir).filePath(names[r]));
        table_->setItem(r, 0, new QTableWidgetItem(names[r]));
        table_->setItem(r, 1, new QTableWidgetItem(mb(fi.size())));
        table_->setItem(r, 2, new QTableWidgetItem("—"));
        table_->setItem(r, 3, new QTableWidgetItem(
            QFile::exists(fi.filePath() + ".sha256") ? "✔" : "✘"));
        table_->setItem(r, 4, new QTableWidgetItem(tr2(config, "не перевірено", "not checked")));
    }
    int missingSha = 0;
    for (const QString& n : names)
        if (!QFile::exists(QDir(config.backupDir).filePath(n) + ".sha256")) ++missingSha;
    status_->setText(tr2(config, "Архівів: ", "Archives: ") + QString::number(names.size()) +
                     tr2(config, ", без .sha256: ", ", without .sha256: ") +
                     QString::number(missingSha));
}

void AnalyzerDialog::runVerify() {
    const QStringList names = archiveNames(config_.backupDir);
    verifyBtn_->setEnabled(false);
    delBtn_->setEnabled(false);
    progress_->setValue(0);
    damaged_.clear();
    std::thread([this, names]() {
        QDir dir(config_.backupDir);
        for (int i = 0; i < names.size(); ++i) {
            IntegrityResult r = verifyIntegrity(dir.filePath(names[i]));
            const int pct = int(100.0 * (i + 1) / qMax(1, names.size()));
            QMetaObject::invokeMethod(this, [this, i, r, pct, name = names[i]]() {
                progress_->setValue(pct);
                table_->setItem(i, 2, new QTableWidgetItem(r.crc32));
                table_->setItem(i, 4, new QTableWidgetItem(r.ok ? "OK" : r.error));
                if (!r.ok) damaged_ << name;
            }, Qt::QueuedConnection);
        }
        QMetaObject::invokeMethod(this, [this, names]() {
            verifyBtn_->setEnabled(true);
            status_->setText(tr2(config_, "Перевірка завершена. Пошкоджених: ",
                                 "Verification done. Damaged: ") +
                             QString::number(damaged_.size()) + " / " +
                             QString::number(names.size()));
            delBtn_->setEnabled(!damaged_.isEmpty());
            delBtn_->setText(tr2(config_, "Видалити пошкоджені (", "Delete damaged (") +
                             QString::number(damaged_.size()) + ")");
        }, Qt::QueuedConnection);
    }).detach();
}

void AnalyzerDialog::deleteDamaged() {
    if (damaged_.isEmpty()) return;
    QDir dir(config_.backupDir);
    for (const QString& name : damaged_) {
        const QString path = dir.filePath(name);
        QFile::moveToTrash(path);
        QFile::moveToTrash(path + ".sha256");
    }
    status_->setText(tr2(config_, "Видалено пошкоджених архівів: ",
                         "Deleted damaged archives: ") + QString::number(damaged_.size()));
    damaged_.clear();
    delBtn_->setEnabled(false);
    delBtn_->setText(tr2(config_, "Видалити пошкоджені", "Delete damaged"));
}

ReportDialog::ReportDialog(const AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    setWindowTitle(tr2(config, "HomeGrid Backup - Звіт", "HomeGrid Backup - Report"));
    resize(640, 420);
    auto* layout = new QVBoxLayout(this);
    const QStringList names = archiveNames(config.backupDir);
    if (names.isEmpty()) {
        layout->addWidget(new QLabel(tr2(config, "Архівів не знайдено.",
                                         "No backup archives found."), this));
    } else {
        const QString latest = QDir(config.backupDir).filePath(names.first());
        IntegrityResult r = verifyIntegrity(latest);
        layout->addWidget(metricCard(this, tr2(config, "Останній архів", "Latest archive"),
            names.first(),
            QString("%1 MB · %2").arg(mb(QFileInfo(latest).size()),
                r.ok ? tr2(config, "OK", "OK") : r.error)));
        auto* hashes = new QLabel(
            QString("CRC32: %1\nSHA-256: %2").arg(r.crc32, r.sha256), this);
        hashes->setTextInteractionFlags(Qt::TextSelectableByMouse);
        layout->addWidget(hashes);
    }
    layout->addStretch(1);
    auto* close = new QPushButton(tr2(config, "Закрити", "Close"), this);
    layout->addWidget(close, 0, Qt::AlignRight);
    connect(close, &QPushButton::clicked, this, &QDialog::accept);
}

BenchmarkDialog::BenchmarkDialog(const AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    setWindowTitle(tr2(config, "HomeGrid Backup - Локальний тест швидкості",
                       "HomeGrid Backup - Local benchmark"));
    resize(560, 320);
    auto* layout = new QVBoxLayout(this);
    QJsonObject result = runLocalBenchmark(config.backupDir);
    auto* grid = new QGridLayout();
    grid->addWidget(metricCard(this, "SHA-256", QString("%1 MB/s")
        .arg(result.value("sha_mbs").toDouble(), 0, 'f', 1), ""), 0, 0);
    grid->addWidget(metricCard(this, tr2(config, "Запис на диск", "Disk write"),
        QString("%1 MB/s").arg(result.value("disk_w_mbs").toDouble(), 0, 'f', 1), ""), 0, 1);
    grid->addWidget(metricCard(this, tr2(config, "Читання з диска", "Disk read"),
        QString("%1 MB/s").arg(result.value("disk_r_mbs").toDouble(), 0, 'f', 1), ""), 0, 2);
    layout->addLayout(grid);
    layout->addStretch(1);
    auto* close = new QPushButton(tr2(config, "Закрити", "Close"), this);
    layout->addWidget(close, 0, Qt::AlignRight);
    connect(close, &QPushButton::clicked, this, &QDialog::accept);
}

GlobalStatsDialog::GlobalStatsDialog(AppConfig& config, QWidget* parent)
    : QDialog(parent) {
    setWindowTitle(tr2(config, "HomeGrid Backup - Статистика швидкості",
                       "HomeGrid Backup - Work speed statistics"));
    resize(760, 460);
    auto* layout = new QVBoxLayout(this);
    SpeedStats stats = submitAndFetchGlobalStats(config);
    auto* head = new QLabel(this);
    if (stats.rows.isEmpty()) {
        head->setText(stats.cacheUsed
            ? tr2(config, "Немає кешованих даних.", "No cached global samples.")
            : tr2(config, "Глобальна статистика недоступна: ", "Global statistics unavailable: ") +
                  stats.error);
        layout->addWidget(head);
    } else {
        head->setText(tr2(config, "Вибірок: ", "Samples: ") +
                      QString::number(stats.samples) +
                      (stats.cacheUsed ? tr2(config, " (кеш)", " (cache)") : QString()));
        layout->addWidget(head);
        auto* table = new QTableWidget(this);
        const QJsonObject first = stats.rows.at(0).toObject();
        const QStringList keys = first.keys();
        table->setColumnCount(keys.size());
        table->setHorizontalHeaderLabels(keys);
        table->setRowCount(stats.rows.size());
        table->horizontalHeader()->setStretchLastSection(true);
        table->setEditTriggers(QAbstractItemView::NoEditTriggers);
        table->verticalHeader()->setVisible(false);
        for (int r = 0; r < stats.rows.size(); ++r) {
            const QJsonObject o = stats.rows.at(r).toObject();
            for (int c = 0; c < keys.size(); ++c) {
                table->setItem(r, c, new QTableWidgetItem(
                    o.value(keys[c]).toVariant().toString()));
            }
        }
        layout->addWidget(table, 1);
    }
    auto* close = new QPushButton(tr2(config, "Закрити", "Close"), this);
    layout->addWidget(close, 0, Qt::AlignRight);
    connect(close, &QPushButton::clicked, this, &QDialog::accept);
}
