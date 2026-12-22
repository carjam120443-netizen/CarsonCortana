#define AppName "Carson Cortana"
#define AppVersion "1.0.0"
#define AppPublisher "CarsonTech"
#define AppExeName "CarsonCortana.exe"

[Setup]
AppId={{B3F8B23D-2B5D-4E3D-9F2D-1A7E3B9C4100}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\Carson Cortana
DefaultGroupName=Carson Cortana
UninstallDisplayIcon={app}\{#AppExeName}
OutputDir=..\installer-output
OutputBaseFilename=CarsonCortana-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
DisableProgramGroupPage=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\CarsonCortana\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Carson Cortana"; Filename: "{app}\{#AppExeName}"
Name: "{autodesktop}\Carson Cortana"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch Carson Cortana"; Flags: postinstall nowait skipifsilent
