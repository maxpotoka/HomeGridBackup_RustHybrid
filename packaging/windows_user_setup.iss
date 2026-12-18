; HomeGrid Backup - Inno Setup script
; Parameters passed by CI: /DAppVersion, /DOutputBaseFilename, /DAppDirName, /DX86=1 (Win7 x86 build)

#ifndef AppVersion
  #define AppVersion "0.0"
#endif
#ifndef OutputBaseFilename
  #define OutputBaseFilename "HomeGridBackup_Setup"
#endif
#ifndef AppDirName
  #define AppDirName "HomeGridBackup"
#endif
#ifndef X86
  #define X86 "0"
#endif

[Setup]
AppId={{6B2F3E1A-4C7D-4E8B-9F21-HGB000000001}
AppName=HomeGrid Backup
AppVersion=4.41.75
AppPublisher=HomeGrid
AppPublisherURL=https://github.com/maxpotoka/HomeGridBackup
DefaultDirName={localappdata}\Programs\{#AppDirName}
DefaultGroupName=HomeGrid Backup
DisableProgramGroupPage=yes
OutputBaseFilename={#OutputBaseFilename}
SetupIconFile=installer_icon.ico
WizardImageFile=wizard_banner.bmp
WizardSmallImageFile=wizard_small.bmp
UninstallDisplayIcon={app}\HomeGridBackup.exe
Compression=lzma2/max
SolidCompression=yes
PrivilegesRequired=lowest
WizardStyle=modern
#if X86 == "1"
#else
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
#endif

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "installer_payload\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\HomeGrid Backup"; Filename: "{app}\HomeGridBackup.exe"
Name: "{group}\Uninstall HomeGrid Backup"; Filename: "{uninstallexe}"
Name: "{autodesktop}\HomeGrid Backup"; Filename: "{app}\HomeGridBackup.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\HomeGridBackup.exe"; Description: "Launch HomeGrid Backup"; Flags: nowait postinstall skipifsilent