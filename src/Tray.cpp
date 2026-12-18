#include "Tray.h"

#include <QApplication>
#include <QIcon>
#include <QMenu>
#include <QSystemTrayIcon>

TrayManager::TrayManager(QObject* parent)
    : QObject(parent),
      icon_(new QSystemTrayIcon(this)),
      menu_(new QMenu()) {
    menu_->addAction("Open");
    menu_->addAction("Start backup");
    menu_->addAction("Exit");
    icon_->setContextMenu(menu_);
}

bool TrayManager::available() const {
    return QSystemTrayIcon::isSystemTrayAvailable();
}

void TrayManager::setProgress(int percent) {
    setTooltip(QString("HomeGrid Backup: %1%").arg(percent));
}

void TrayManager::setVisible(bool visible) {
    if (visible && available()) icon_->show();
    else icon_->hide();
}

void TrayManager::setTooltip(const QString& tooltip) {
    icon_->setToolTip(tooltip);
}
