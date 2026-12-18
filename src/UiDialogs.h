#pragma once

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

class AnalyzerDialog : public QDialog {
    Q_OBJECT
public:
    explicit AnalyzerDialog(const AppConfig& config,
                            QWidget* parent = nullptr);
};

class ReportDialog : public QDialog {
    Q_OBJECT
public:
    explicit ReportDialog(const AppConfig& config,
                          QWidget* parent = nullptr);
};
