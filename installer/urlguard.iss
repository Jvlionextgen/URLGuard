[Setup]
AppName=URLGuard
AppVersion={#AppVer}
AppPublisher=URLGuard
AppPublisherURL=https://github.com/Jvlionextgen/URLGuard
DefaultDirName={autopf}\URLGuard
DefaultGroupName=URLGuard
OutputDir=..\dist
OutputBaseFilename=URLGuard-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayName=URLGuard
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\URLGuard.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\URLGuard"; Filename: "{app}\URLGuard.exe"
Name: "{group}\Uninstall URLGuard"; Filename: "{uninstallexe}"
Name: "{autodesktop}\URLGuard"; Filename: "{app}\URLGuard.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\URLGuard.exe"; Description: "Launch URLGuard"; Flags: nowait postinstall skipifsilent
