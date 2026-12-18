#include "I18n.h"

QString trApp(const QString& text, const QString& language) {
    if (language != "uk") return text;
    static const struct {
        const char* en;
        const char* uk;
    } map[] = {
        {"Server:", "Сервер:"},
        {"LOGIN PIN:", "LOGIN PIN:"},
        {"Start backup", "Запустити бекап"},
        {"Backup completed", "Резервну копію створено"},
        {"Authorization successful.", "Авторизацію підтверджено."},
        {"Preparing server archive...", "Підготовка архіву на сервері..."},
        {"Downloading archive...", "Завантаження архіву..."},
        {"Verifying archive...", "Перевірка архіву..."},
        {"Active session confirmed.", "Активну сесію підтверджено."},
    };
    for (const auto& item : map) {
        if (text == item.en) return QString::fromUtf8(item.uk);
    }
    return text;
}
