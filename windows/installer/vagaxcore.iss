; Inno Setup installer script for VagaXcore (per-user, no admin required).
;
; Build example:
;   ISCC.exe /DAppVersion=0.10.0 /DStagingDir=C:\path\to\stage-win /DOutputDir=C:\path\to\dist-win windows\installer\vagaxcore.iss

#ifndef AppVersion
  #define AppVersion "0.10.0"
#endif
#ifndef StagingDir
  #define StagingDir "..\..\dist\stage-win"
#endif
#ifndef OutputDir
  #define OutputDir "..\..\dist"
#endif

[Setup]
AppId={{8D6B5E2E-4A31-4C93-9E71-3E0B2D9C6F12}
AppName=VagaXcore
AppVersion={#AppVersion}
VersionInfoVersion={#AppVersion}.0
VersionInfoProductName=VagaXcore
VersionInfoProductVersion={#AppVersion}
AppPublisher=VagaXcore Contributors
AppPublisherURL=https://vagaxcore.thales-salata.dev
AppSupportURL=https://github.com/Taresu/vagaxcore/issues
AppUpdatesURL=https://github.com/Taresu/vagaxcore/releases
DefaultDirName={localappdata}\VagaXcore
DefaultGroupName=VagaXcore
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutputDir}
OutputBaseFilename=VagaXcore-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
LicenseFile={#StagingDir}\LICENSE
UninstallDisplayIcon={app}\VagaXcore.exe
CloseApplications=yes

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "{#StagingDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\VagaXcore"; Filename: "{app}\VagaXcore.exe"
Name: "{group}\{cm:UninstallProgram,VagaXcore}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\VagaXcore"; Filename: "{app}\VagaXcore.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\VagaXcore.exe"; Description: "{cm:LaunchProgram,VagaXcore}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Never delete {app}\data so candidate profile, applications and history stay safe.
Type: filesandordirs; Name: "{app}\app\.venv"
Type: filesandordirs; Name: "{app}\.update"
