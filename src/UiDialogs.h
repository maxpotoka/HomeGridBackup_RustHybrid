#pragma once
#include <QStringList>

#include "AppConfig.h"

#include <QDialog>

class SettingsDialog : public QDialog {
    Q_OBJECT
public:
    explicit SettingsDialog(AppConfig& config, QWidget* parent = nullptr);
};

class StatsDialog : public QDialog {
    Q_OBJECT
public:
    explicit StatsDialog(const AppConfig& config, QWidget* parent = nullptr);
};

class OperationsDialog : public QDialog {
    Q_OBJECT
public:
    explicit OperationsDialog(const AppConfig& config,
                              QWidget* parent = nullptr);
};

class QPushButton;
class QProgressBar;
class QLabel;
class QTableWidget;

class AnalyzerDialog : public QDialog {
    Q_OBJECT
public:
    explicit AnalyzerDialog(const AppConfig& config,
                            QWidget* parent = nullptr);

private:
    void runVerify();
    void deleteDamaged();

    AppConfig config_;
    QPushButton* verifyBtn_ = nullptr;
    QPushButton* delBtn_ = nullptr;
    QProgressBar* progress_ = nullptr;
    QLabel* status_ = nullptr;
    QTableWidget* table_ = nullptr;
    QStringList damaged_;
};

class ReportDialog : public QDialog {
    Q_OBJECT
public:
    explicit ReportDialog(const AppConfig& config,
                          QWidget* parent = nullptr);
};

class BenchmarkDialog : public QDialog {
    Q_OBJECT
public:
    explicit BenchmarkDialog(const AppConfig& config,
                             QWidget* parent = nullptr);
};

class GlobalStatsDialog : public QDialog {
    Q_OBJECT
public:
    explicit GlobalStatsDialog(AppConfig& config,
                               QWidget* parent = nullptr);
};
