#include "Integrity.h"

#include <QCoreApplication>
#include <QFile>
#include <QTemporaryDir>
#include <iostream>

int main(int argc, char* argv[]) {
    QCoreApplication app(argc, argv);

    QTemporaryDir dir;
    if (!dir.isValid()) return 1;
    QString path = dir.filePath("abc.txt");
    QFile file(path);
    if (!file.open(QIODevice::WriteOnly)) return 2;
    file.write("abc");
    file.close();

    std::cerr << "test: before integrity" << std::endl;
    IntegrityResult result;
    std::cerr << "test: result created" << std::endl;
    verifyIntegrity(path, result);
    std::cerr << "test: after integrity" << std::endl;
    if (!result.ok) return 3;
    if (result.bytes != 3) return 4;
    if (result.crc32 != "352441c2") return 5;
    if (result.sha256 !=
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        return 6;

    QString copyPath = dir.filePath("abc-copy.txt");
    if (!copyBuffered(path, copyPath)) return 7;
    IntegrityResult copyResult;
    verifyIntegrity(copyPath, copyResult);
    if (!copyResult.ok || copyResult.sha256 != result.sha256) return 8;
    return 0;
}
