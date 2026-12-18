#pragma once

#include <QString>

class QWidget;
QString selectFolderNative(const QString& initial, QWidget* parent);
bool openPathNative(const QString& path);
