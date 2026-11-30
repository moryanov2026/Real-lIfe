; Инсталаторът на Real Life (Inno Setup 6). Прави го build.bat: RealLife_Setup.exe.
; Играта се слага в папката на потребителя (без права на администратор), защото записва селото и настройките до себе си.
#define AppVer GetDateTimeString('yyyy.mm.dd', '', '')

[Setup]
AppId={{6E2B7F4A-9C1D-4B8E-A3F0-5E1A1F0C2D01}
AppName=Real Life
AppVersion={#AppVer}
AppPublisher=Николай Морянов и класът
DefaultDirName={localappdata}\Programs\Real Life
DefaultGroupName=Real Life
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=.
OutputBaseFilename=RealLife_Setup
SetupIconFile=ikona.ico
UninstallDisplayIcon={app}\RealLife.exe
UninstallDisplayName=Real Life
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
#if FileExists(CompilerPath + "Languages\Bulgarian.isl")
Name: "bg"; MessagesFile: "compiler:Languages\Bulgarian.isl"
#endif
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\RealLife\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Real Life"; Filename: "{app}\RealLife.exe"
Name: "{group}\Как да играеш"; Filename: "{app}\PROCHETI.txt"
Name: "{group}\{cm:UninstallProgram,Real Life}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Real Life"; Filename: "{app}\RealLife.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\RealLife.exe"; Description: "{cm:LaunchProgram,Real Life}"; Flags: nowait postinstall skipifsilent
