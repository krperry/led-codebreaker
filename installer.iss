; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.1.0"
#endif

[Setup]
AppId={{32C5C42F-269A-525C-9A2C-CDA64D29CF8F}
AppName=LED Codebreaker
AppVersion={#AppVersion}
AppVerName=LED Codebreaker {#AppVersion}
DefaultDirName={autopf}\LED Codebreaker
DefaultGroupName=LED Codebreaker
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDCodebreakerSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDCodebreaker.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDCodebreaker\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Codebreaker"; Filename: "{app}\LEDCodebreaker.exe"
Name: "{autodesktop}\LED Codebreaker"; Filename: "{app}\LEDCodebreaker.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDCodebreaker.exe"; Description: "&Play LED Codebreaker now"; Flags: nowait postinstall skipifsilent
