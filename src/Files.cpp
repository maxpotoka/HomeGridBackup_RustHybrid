#include "Files.h"

#include <QDesktopServices>
#include <QFileDialog>
#include <QUrl>
#include <QWidget>

QString selectFolderNative(const QString& initial, QWidget* parent) {
    return QFileDialog::getExistingDirectory(
        parent, "Select folder", initial,
        QFileDialog::ShowDirsOnly | QFileDialog::DontResolveSymlinks);
}

bool openPathNative(const QString& path) {
    return QDesktopServices::openUrl(QUrl::fromLocalFile(path));
}
