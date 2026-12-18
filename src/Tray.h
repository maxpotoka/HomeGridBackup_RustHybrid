#pragma once

#include <QObject>
#include <QString>

class QSystemTrayIcon;
class QMenu;

class TrayManager : public QObject {
    Q_OBJECT
public:
    explicit TrayManager(QObject* parent = nullptr);
    bool available() const;
    void setProgress(int percent);
    void setVisible(bool visible);
    void setTooltip(const QString& tooltip);

private:
    QSystemTrayIcon* icon_;
    QMenu* menu_;
};
