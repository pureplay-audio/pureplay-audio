; Instalador de Windows (Inno Setup 6). Uso: ISCC /DVersion=2.0.0 packaging\instalador.iss
; Se instala solo para el usuario, sin pedir permisos de administrador.
#define App "PurePlay Audio"

[Setup]
AppId={{6E0B1B0C-6B0E-4C39-9D0B-0C5B7D1E2A54}
AppName={#App}
AppVersion={#Version}
AppVerName={#App} {#Version}
AppPublisher=Nico Ludueña
AppPublisherURL=https://github.com/pureplay-audio/pureplay-audio
DefaultDirName={localappdata}\Programs\{#App}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir=..\dist
OutputBaseFilename=PurePlay-Audio-Setup
SetupIconFile=..\src\pureplay\gui\icon.ico
UninstallDisplayIcon={app}\{#App}.exe
UninstallDisplayName={#App}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
LZMAUseSeparateProcess=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
es.DeleteData=¿Borrar también las canciones ya separadas y los modelos descargados?%n%nSi pensás volver a instalar {#App}, elegí No.
en.DeleteData=Also delete the songs already split and the downloaded models?%n%nIf you plan to install {#App} again, choose No.

[Tasks]
Name: "escritorio"; Description: "{cm:CreateDesktopIcon}"

[InstallDelete]
; Al actualizar, que no queden piezas de la versión anterior.
Type: filesandordirs; Name: "{app}\_internal"
Type: filesandordirs; Name: "{app}\licenses"

[Files]
Source: "..\dist\{#App}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{userprograms}\{#App}"; Filename: "{app}\{#App}.exe"
Name: "{userdesktop}\{#App}"; Filename: "{app}\{#App}.exe"; Tasks: escritorio

[Run]
Filename: "{app}\{#App}.exe"; Description: "{cm:LaunchProgram,{#App}}"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurUninstallStepChanged(Step: TUninstallStep);
begin
  if Step = usPostUninstall then
    if SuppressibleMsgBox(CustomMessage('DeleteData'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES then
      DelTree(ExpandConstant('{localappdata}\PurePlay'), True, True, True);
end;
