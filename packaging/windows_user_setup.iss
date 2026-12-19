; HomeGrid Backup C++ - Inno Setup script (Windows x64)
; Parameters passed by CI: /DAppVersion, /DOutputBaseFilename

#ifndef AppVersion
  #define AppVersion "0.0"
#endif
#ifndef OutputBaseFilename
  #define OutputBaseFilename "HomeGridBackupCpp_Setup"
#endif
#define AppExeName "homegrid-backup-cpp.exe"

[Setup]
AppId={{B4E1C6A2-7F3D-4B9E-8A51-2C6D0F9E7A13}
AppName=HomeGrid Backup C++
AppVersion={#AppVersion}
AppPublisher=HomeGrid
AppPublisherURL=https://github.com/maxpotoka/HomeGridBackup_RustHybrid
DefaultDirName={localappdata}\Programs\HomeGridBackupCpp
DefaultGroupName=HomeGrid Backup C++
DisableProgramGroupPage=yes
OutputBaseFilename={#OutputBaseFilename}
SetupIconFile=installer_icon.ico
WizardImageFile=wizard_banner.bmp
WizardSmallImageFile=wizard_small.bmp
UninstallDisplayIcon={app}\{#AppExeName}
Compression=lzma2/max
SolidCompression=yes
PrivilegesRequired=lowest
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "installer_payload\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\HomeGrid Backup C++"; Filename: "{app}\{#AppExeName}"
Name: "{group}\Uninstall HomeGrid Backup C++"; Filename: "{uninstallexe}"
Name: "{autodesktop}\HomeGrid Backup C++"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch HomeGrid Backup C++"; Flags: nowait postinstall skipifsilent
