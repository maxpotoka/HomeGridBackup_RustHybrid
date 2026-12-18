#include "Integrity.h"

#include <QCoreApplication>
#include <QFile>
#include <QTemporaryDir>
#include <iostream>

int main(int argc, char* argv[]) {
    std::cerr << "test: starting" << std::endl;
    QCoreApplication app(argc, argv);
    std::cerr << "test: Qt initialized" << std::endl;

    QTemporaryDir dir;
    if (!dir.isValid()) return 1;
    std::cerr << "test: temp directory created" << std::endl;
    QString path = dir.filePath("abc.txt");
    QFile file(path);
    if (!file.open(QIODevice::WriteOnly)) return 2;
    file.write("abc");
    file.close();
    std::cerr << "test: input file written" << std::endl;

    IntegrityResult result = verifyIntegrity(path);
    if (!result.ok) return 3;
    std::cerr << "test: integrity verified" << std::endl;
    if (result.bytes != 3) return 4;
    if (result.crc32 != "352441c2") return 5;
    if (result.sha256 !=
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        return 6;

    QString copyPath = dir.filePath("abc-copy.txt");
    if (!copyBuffered(path, copyPath)) return 7;
    std::cerr << "test: file copied" << std::endl;
    IntegrityResult copyResult = verifyIntegrity(copyPath);
    if (!copyResult.ok || copyResult.sha256 != result.sha256) return 8;
    std::cerr << "test: copy verified" << std::endl;
    return 0;
}
