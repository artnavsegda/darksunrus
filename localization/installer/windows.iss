; Inno Setup 7 script for the Windows installer.
; Build from the repository:
;   iscc /Qp windows.iss
; The payload/ folder must contain install.py, PYTHON/, patch/, engine/,
; DOSBOX/ and VERSION.txt.

#define AppName "Dark Sun: Shattered Lands — Russian"
#define AppVersion "0.99.1"
#define AppExe "DarkSunRU-Setup-" + AppVersion

[Setup]
AppId={{7F2D9C4A-4D7B-4A0E-9C2E-6B1B2C3D4E5F}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Dark Sun Russian translation
SetupIconFile=icons\DarkSunRU.ico
DefaultDirName={userdocs}\Dark Sun RU
DefaultGroupName=Dark Sun RU
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=output
OutputBaseFilename={#AppExe}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayName={#AppName}
AllowNoIcons=yes
SetupLogging=yes

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "dosbox"; Description: "DOSBox-версия (GAME и ярлык DOSBox)"; GroupDescription: "Что установить:"; Flags: checkedonce
Name: "yuanti"; Description: "yuan-ti (движок и ярлык)"; GroupDescription: "Что установить:"; Flags: checkedonce
Name: "desktopicon"; Description: "Ярлыки на рабочем столе"; GroupDescription: "Ярлыки:"; Flags: unchecked

[Files]
Source: "payload\install.py"; DestDir: "{tmp}\DarkSunRU"; Flags: deleteafterinstall
Source: "payload\VERSION.txt"; DestDir: "{tmp}\DarkSunRU"; Flags: deleteafterinstall
Source: "payload\PYTHON\*"; DestDir: "{tmp}\DarkSunRU\PYTHON"; Flags: recursesubdirs createallsubdirs deleteafterinstall
Source: "payload\patch\*"; DestDir: "{tmp}\DarkSunRU\patch"; Flags: recursesubdirs createallsubdirs deleteafterinstall
Source: "payload\engine\*"; DestDir: "{tmp}\DarkSunRU\engine"; Flags: recursesubdirs createallsubdirs deleteafterinstall
Source: "payload\DOSBOX\*"; DestDir: "{tmp}\DarkSunRU\DOSBOX"; Flags: recursesubdirs createallsubdirs deleteafterinstall
Source: "icons\*.ico"; DestDir: "{tmp}\DarkSunRU"; Flags: deleteafterinstall

[Icons]
Name: "{group}\Dark Sun (yuan-ti)"; Filename: "{app}\Запустить Dark Sun (yuan-ti).bat"; WorkingDir: "{app}"; IconFilename: "{app}\icons\DarkSunYuanTi.ico"; Tasks: yuanti
Name: "{group}\Dark Sun (DOSBox, AdLib)"; Filename: "{app}\Запустить Dark Sun (DOSBox).bat"; WorkingDir: "{app}"; IconFilename: "{app}\icons\DarkSunAdLib.ico"; Tasks: dosbox
Name: "{group}\Dark Sun (DOSBox, SoundFont)"; Filename: "{app}\Запустить Dark Sun (DOSBox, MIDI).bat"; WorkingDir: "{app}"; IconFilename: "{app}\icons\DarkSunSoundFont.ico"; Tasks: dosbox
Name: "{group}\Удалить Dark Sun"; Filename: "{uninstallexe}"; IconFilename: "{app}\icons\DarkSunRU.ico"
Name: "{autodesktop}\Dark Sun (yuan-ti)"; Filename: "{app}\Запустить Dark Sun (yuan-ti).bat"; WorkingDir: "{app}"; IconFilename: "{app}\icons\DarkSunYuanTi.ico"; Tasks: yuanti desktopicon
Name: "{autodesktop}\Dark Sun (DOSBox, AdLib)"; Filename: "{app}\Запустить Dark Sun (DOSBox).bat"; WorkingDir: "{app}"; IconFilename: "{app}\icons\DarkSunAdLib.ico"; Tasks: dosbox desktopicon
Name: "{autodesktop}\Dark Sun (DOSBox, SoundFont)"; Filename: "{app}\Запустить Dark Sun (DOSBox, MIDI).bat"; WorkingDir: "{app}"; IconFilename: "{app}\icons\DarkSunSoundFont.ico"; Tasks: dosbox desktopicon

[UninstallDelete]
Type: filesandordirs; Name: "{app}\GAME"
Type: filesandordirs; Name: "{app}\GAME-EN"
Type: filesandordirs; Name: "{app}\YUANTI"
Type: filesandordirs; Name: "{app}\DOSBOX"
Type: filesandordirs; Name: "{app}\icons"
Type: files; Name: "{app}\language.cfg"
Type: files; Name: "{app}\install.log"
Type: files; Name: "{app}\README-RU.txt"
Type: files; Name: "{app}\Запустить Dark Sun (DOSBox).bat"
Type: files; Name: "{app}\Запустить Dark Sun (yuan-ti).bat"

[Run]
Filename: "{app}\Запустить Dark Sun (yuan-ti).bat"; Check: CanLaunch(0, 'Запустить Dark Sun (yuan-ti).bat'); Flags: nowait skipifsilent; Tasks: yuanti
Filename: "{app}\Запустить Dark Sun (DOSBox).bat"; Check: CanLaunch(1, 'Запустить Dark Sun (DOSBox).bat'); Flags: nowait skipifsilent; Tasks: dosbox
Filename: "{app}\Запустить Dark Sun (DOSBox, MIDI).bat"; Check: CanLaunch(2, 'Запустить Dark Sun (DOSBox, MIDI).bat'); Flags: nowait skipifsilent; Tasks: dosbox

[Code]
var
  SourcePage: TInputDirWizardPage;
  LaunchPage: TInputOptionWizardPage;

procedure InitializeWizard;
begin
  SourcePage := CreateInputDirPage(wpSelectDir,
    'Папка Dark Sun',
    'Где установлена английская версия игры?',
    'Выберите папку, в которой лежат DSUN.EXE, GPLDATA.GFF, RESOURCE.GFF, CINE.GFF и SEGOBJEX.GFF.',
    False, '');
  SourcePage.Add('Папка игры (GOG/retail 1.10):');
  SourcePage.Values[0] := ExpandConstant('{param:SOURCE|}');

  LaunchPage := CreateInputOptionPage(wpSelectTasks,
    'Запуск после установки',
    'Что запустить после завершения?',
    'Можно выбрать только один вариант.',
    True, False);
  LaunchPage.Add('Запустить Dark Sun (yuan-ti)');
  LaunchPage.Add('Запустить Dark Sun (DOSBox, AdLib)');
  LaunchPage.Add('Запустить Dark Sun (DOSBox, SoundFont)');
  LaunchPage.Add('Не запускать');
  LaunchPage.Values[0] := True;
end;

function GetSource(Param: String): String;
begin
  Result := '';
  if SourcePage <> nil then
    Result := SourcePage.Values[0];
  if Result = '' then
    Result := ExpandConstant('{param:SOURCE|}');
end;

function LaunchMode(Index: Integer): Boolean;
begin
  Result := (LaunchPage <> nil) and LaunchPage.Values[Index];
end;

function CanLaunch(Index: Integer; FileName: String): Boolean;
begin
  Result := LaunchMode(Index) and FileExists(ExpandConstant('{app}\') + FileName);
end;

function GetFlags(Param: String): String;
begin
  Result := '';
  if not WizardIsTaskSelected('dosbox') then
    Result := Result + ' --no-dosbox';
  if not WizardIsTaskSelected('yuanti') then
    Result := Result + ' --no-yuanti';
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Folder: String;
begin
  Result := True;
  if CurPageID = SourcePage.ID then
  begin
    Folder := GetSource('');
    if not FileExists(AddBackslash(Folder) + 'DSUN.EXE') or
       not FileExists(AddBackslash(Folder) + 'GPLDATA.GFF') then
    begin
      MsgBox('В этой папке нет DSUN.EXE и GPLDATA.GFF.' + #13#10 +
             'Укажите папку установленной игры Dark Sun 1.10.', mbError, MB_OK);
      Result := False;
    end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Code: Integer;
  Params, Source, LogFile: String;
begin
  if CurStep = ssPostInstall then
  begin
    Source := GetSource('');
    LogFile := ExpandConstant('{app}\install.log');
    Params := '"' + ExpandConstant('{tmp}\DarkSunRU\install.py') + '"' +
      ' --source "' + Source + '"' +
      ' --dest "' + ExpandConstant('{app}') + '"' +
      ' --log "' + LogFile + '"' +
      GetFlags('');
    if (Source = '') or
       (not Exec(ExpandConstant('{tmp}\DarkSunRU\PYTHON\python.exe'), Params, '',
                 SW_HIDE, ewWaitUntilTerminated, Code)) or (Code <> 0) then
    begin
      MsgBox('Установка не завершена. Подробности: ' + #13#10 + LogFile,
             mbError, MB_OK);
      Abort;
    end;
    FileCopy(ExpandConstant('{tmp}\DarkSunRU\VERSION.txt'),
             ExpandConstant('{app}\VERSION.txt'), False);
    ForceDirectories(ExpandConstant('{app}\icons'));
    FileCopy(ExpandConstant('{tmp}\DarkSunRU\DarkSunRU.ico'),
             ExpandConstant('{app}\icons\DarkSunRU.ico'), False);
    FileCopy(ExpandConstant('{tmp}\DarkSunRU\DarkSunYuanTi.ico'),
             ExpandConstant('{app}\icons\DarkSunYuanTi.ico'), False);
    FileCopy(ExpandConstant('{tmp}\DarkSunRU\DarkSunAdLib.ico'),
             ExpandConstant('{app}\icons\DarkSunAdLib.ico'), False);
    FileCopy(ExpandConstant('{tmp}\DarkSunRU\DarkSunSoundFont.ico'),
             ExpandConstant('{app}\icons\DarkSunSoundFont.ico'), False);
  end;
end;
