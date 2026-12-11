; Save this file in the project root as installer.iss
; MyAppVersion is supplied by compressor_launcher.ps1 from pyproject.toml.
; Build the dist directory with compressor_launcher_tkinter.spec so its FFmpeg
; manifest check runs before Inno Setup packages the application.

#define MyAppName "PDF_JPG_PNG_Compressor"
#define MyAppPublisher "Kawasaki Sho"
#define MyAppExeName "PDF_JPG_PNG_Compressor.exe"
; Optional overrides isolate packaging tests without changing release defaults.
#ifndef MyAppSourceDir
#define MyAppSourceDir "dist\PDF_JPG_PNG_Compressor"
#endif
#ifndef MyAppId
#define MyAppId "{{D0B6D2D6-8E4F-4F9B-AB5B-2B5D3D4E9E11}"
#endif

[Setup]
AppId={#MyAppId}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename={#MyAppName}-v{#MyAppVersion}-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
SetupIconFile=images\pjp_compressor_icon.ico
UninstallDisplayIcon={app}\images\pjp_compressor_icon.ico

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop icon"; GroupDescription: "Additional icons:"; Flags: checkedonce

[InstallDelete]
; インストール前に古い _internal フォルダを中身ごと削除する
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#MyAppSourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "Documentation\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "USER_GUIDE.md"; DestDir: "{app}"; Flags: ignoreversion

#ifndef MyAppSkipShortcuts
[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{userdesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
#endif

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Languages]
Name: "japanese"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"