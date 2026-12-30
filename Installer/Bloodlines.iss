; Čeština + Neoficiální patch 12.0 v jednom instalátoru.
; Postavení: viz README.md. Soubory češtiny připraví tools/build.py do dist/files,
; původní VTMBup120.exe se přibalí beze změny a spustí se potichu s vybranými součástmi.

#ifndef TemplateDir
  #define TemplateDir "..\..\installer-template"
#endif
#ifndef Files
  #define Files "..\dist\files"
#endif
#ifndef UpExe
  #define UpExe "..\dist\VTMBup120.exe"
#endif
#define Mod "{app}\Unofficial_Patch"
; mapa, podle které se pozná už nainstalovaný patch 12.0
#define UpMapSha1 "3373ec43be253d9f0fdb4f8e78e9f9744524ffb2"
#if GetSHA1OfFile(UpExe) != "38f7777475a0e955f1b50196edbd044478c3c203"
  #error VTMBup120.exe neni puvodni soubor patche 12.0
#endif

#define AppGuid "A38C7804-5646-4516-B41F-9835C551792A"
#define GameName "Vampire: The Masquerade - Bloodlines"
#define FileSafeName "VTMB_Bloodlines_UP12.0"
#define GameCheckFile "Vampire.exe"
#define GameSteamFolder "Vampire The Masquerade - Bloodlines"
#define GameTitle "Vampire: The Masquerade - Bloodlines"
#define GameVersion "Unofficial Patch 12.0"
#define AppVerNameText "Vampire: Bloodlines - čeština a Neoficiální patch 12.0"
#define GameNoRunCheckbox
#include TemplateDir + "\include\LocalizationInstaller.iss"

[Setup]
DisableDirPage=no
ExtraDiskSpaceRequired=1300000000

[CustomMessages]
UpRunning=Instaluje se Neoficiální patch 12.0. Trvá to několik minut, okno prosím nezavírejte...
UpFailed=Neoficiální patch 12.0 se nepodařilo nainstalovat (kód %1).%n%nZavřete hru i její launcher a spusťte instalaci znovu.
GameRunning=Hra Vampire: Bloodlines nebo její Loader právě běží. Zavřete ji a pokračujte.
SavesPresent=Ve hře jsou uložené pozice ze starší verze patche.%n%nS patchem 12.0 nejsou kompatibilní, proto se přesunou do složky save\incompatible. Pokud chcete rozehranou hru dohrát, instalaci teď zrušte.%n%nPokračovat?
FinishedShortcut=Hru spouštějte zástupcem „Unofficial Patch“ na ploše. Při spuštění přímo z GOG nebo Steam bez parametru „-game Unofficial_Patch“ by běžela původní verze bez patche i češtiny.
OldFonts=Odstranit z Windows písma VTMB_*, která tam nahrála stará čeština (už nejsou potřeba)

[Types]
Name: "plus"; Description: "Doporučená instalace (Basic + Plus)"
Name: "basic"; Description: "Jen opravy chyb, jinak co nejblíž původní hře (Basic)"
Name: "full"; Description: "Úplná instalace včetně doplňků"
Name: "custom"; Description: "Vlastní výběr"; Flags: iscustom

[Components]
Name: "cz"; Description: "Čeština - texty, titulky, textury a písma"; Types: plus basic full custom; Flags: fixed
Name: "basic"; Description: "Neoficiální patch 12.0 Basic - opravy chyb"; Types: plus basic full custom; Flags: fixed
Name: "readme"; Description: "Popis změn v patchi (anglicky)"; Types: plus basic full
Name: "plus"; Description: "Patch Plus - obnovený obsah a herní úpravy"; Types: plus full
Name: "extras"; Description: "Doplňky patche - návod, shadery, nástroje, další mody (anglicky)"; Types: full

[Tasks]
Name: "oldfonts"; Description: "{cm:OldFonts}"; Check: OldFontsPresent

[Files]
; 1. původní instalátor patche: rozbalí se do dočasné složky a hned se spustí
Source: "{#UpExe}"; DestDir: "{tmp}"; Flags: ignoreversion nocompression deleteafterinstall; AfterInstall: RunPatch
; 2. čeština; přepsané soubory patche se zálohují pro odinstalaci
Source: "{#Files}\basic\*"; DestDir: "{#Mod}"; Excludes: "\materials\interface\mainmenu\vtm_title.*"; Flags: ignoreversion recursesubdirs createallsubdirs; BeforeInstall: BackupFile
Source: "{#Files}\basic\materials\interface\mainmenu\vtm_title.*"; DestDir: "{#Mod}\materials\interface\mainmenu"; Flags: ignoreversion; Components: not plus; BeforeInstall: BackupFile
Source: "{#Files}\plus\*"; DestDir: "{#Mod}"; Flags: ignoreversion recursesubdirs createallsubdirs; Components: plus; BeforeInstall: BackupFile
; 3. hlasy pro repliky v ženském rodě: kopie zvuků z hráčovy hry
#include Files + "\female.iss"

[Run]
Filename: "{app}\Vampire.exe"; Parameters: "-game Unofficial_Patch"; WorkingDir: "{app}"; Description: "Spustit hru"; Flags: postinstall nowait skipifsilent runasoriginaluser

[UninstallDelete]
Type: dirifempty; Name: "{app}\_CZ"

[Code]
var
  FoundLabel: AnsiString;
  Added: TStringList;       { soubory, které před češtinou neexistovaly }

function ModDir: String;
begin
  Result := ExpandConstant('{#Mod}');
end;

function BackupDir: String;
begin
  Result := ExpandConstant('{app}\_CZ\backup');
end;

function AddedFile: String;
begin
  Result := ExpandConstant('{app}\_CZ\added.txt');
end;

function Patch12Present: Boolean;
var
  Map: String;
begin
  Map := WizardDirValue + '\Unofficial_Patch\maps\sm_hub_1.bsp';
  Result := False;
  if FileExists(Map) then
    Result := CompareText(GetSHA1OfFile(Map), '{#UpMapSha1}') = 0;
end;

function HasFiles(const Mask: String): Boolean;
var
  F: TFindRec;
begin
  Result := FindFirst(Mask, F);
  if Result then FindClose(F);
end;

function GameRuns: Boolean;
begin
  Result := CheckForMutexes('hl2_singleton_mutex') or (FindWindowByWindowName('Bloodlines') <> 0);
end;

{ hra mimo GOG/Steam/Epic: cesta z původního instalátoru }
<event('InitializeWizard')>
procedure FindDirInRegistry;
var
  Dir: String;
begin
  GameDetectRun;
  if (GameDetectedDir = '') and RegQueryStringValue(HKLM32, 'SOFTWARE\Activision\Vampire - Bloodlines', 'InstallPath', Dir) and GameDirOk(Dir) then
  begin
    GameDetectedDir := RemoveBackslashUnlessRoot(Dir);
    GameDetectedStore := 'registr Windows';
    WizardForm.DirEdit.Text := GameDetectedDir;
  end;
end;

<event('NextButtonClick')>
function AskAboutSaves(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID <> wpReady then Exit;
  while GameRuns do
    if SuppressibleMsgBox(CustomMessage('GameRunning'), mbError, MB_OKCANCEL, IDCANCEL) <> IDOK then
    begin
      Result := False;
      Exit;
    end;
  if HasFiles(ModDir + '\save\*.sav') and not Patch12Present then
    Result := SuppressibleMsgBox(CustomMessage('SavesPresent'), mbConfirmation, MB_YESNO, IDYES) = IDYES;
end;

<event('CurPageChanged')>
procedure FinishedText(CurPageID: Integer);
begin
  if CurPageID = wpFinished then
    WizardForm.FinishedLabel.Caption := WizardForm.FinishedLabel.Caption + #13#10#13#10 + CustomMessage('FinishedShortcut');
end;

{ ---- záloha a obnova přepsaných souborů ---- }

procedure BackupFile;
var
  Target, Copy_: String;
begin
  Target := ExpandConstant(CurrentFilename);
  if not FileExists(Target) then
  begin
    Added.Add(Copy(Target, Length(ModDir) + 2, Length(Target)));
    Exit;
  end;
  Copy_ := BackupDir + Copy(Target, Length(ModDir) + 1, Length(Target));
  if FileExists(Copy_) then Exit;
  ForceDirectories(ExtractFileDir(Copy_));
  if not CopyFile(Target, Copy_, False) then Log('Záloha selhala: ' + Target);
end;

procedure RestoreDir(const Source, Target: String);
var
  F: TFindRec;
begin
  if not FindFirst(Source + '\*', F) then Exit;
  try
    repeat
      if (F.Name = '.') or (F.Name = '..') then Continue;
      if F.Attributes and FILE_ATTRIBUTE_DIRECTORY <> 0 then
        RestoreDir(Source + '\' + F.Name, Target + '\' + F.Name)
      else
      begin
        ForceDirectories(Target);
        if not CopyFile(Source + '\' + F.Name, Target + '\' + F.Name, False) then
          Log('Obnova selhala: ' + Target + '\' + F.Name);
      end;
    until not FindNext(F);
  finally
    FindClose(F);
  end;
end;

{ ---- popisek zapsaný napevno v doplňku patche ----
  Bin\loader\options-console.vtm zobrazuje v nastavení "Field of View"; žádný textový soubor to nezmění.
  Přepíše se jen těchto 13 bajtů, a jen když soubor přesně odpovídá verzi z patche 12.0. }

procedure SwapLabel(const FromText, ToText: AnsiString);
var
  F: TFileStream;
  Name: String;
  Old, New: AnsiString;
begin
  Name := ExpandConstant('{app}\Bin\loader\options-console.vtm');
  if not FileExists(Name) then Exit;
  Old := FromText;
  while Length(Old) < 13 do Old := Old + #0;
  New := ToText;
  while Length(New) < 13 do New := New + #0;
  try
    F := TFileStream.Create(Name, fmOpenReadWrite);
    try
      if F.Size <> 178705 then Exit;
      F.Seek($20DB8, soFromBeginning);
      SetLength(FoundLabel, 13);
      F.ReadBuffer(FoundLabel, 13);
      if FoundLabel <> Old then Exit;
      F.Seek($20DB8, soFromBeginning);
      F.WriteBuffer(New, 13);
    finally
      F.Free;
    end;
  except
    Log('Popisek zorného pole se nepodařilo změnit: ' + GetExceptionMessage);
  end;
end;

{ vrátí stav před češtinou; volá se při odinstalaci i před každou další instalací }
procedure RemoveCzech;
var
  List: TStringList;
  I: Integer;
begin
  SwapLabel('Zorn'#$E9' pole', 'Field of View');
  if FileExists(AddedFile) then
  begin
    List := TStringList.Create;
    try
      List.LoadFromFile(AddedFile);
      for I := 0 to List.Count - 1 do
        if (List[I] <> '') and (Pos('..', List[I]) = 0) then DeleteFile(ModDir + '\' + List[I]);
    finally
      List.Free;
    end;
    DeleteFile(AddedFile);
  end;
  if DirExists(BackupDir) then
  begin
    RestoreDir(BackupDir, ModDir);
    DelTree(BackupDir, True, True, True);
  end;
end;

{ ---- původní patch ---- }

procedure RunPatch;
var
  HadPatch12: Boolean;
  Params, Components, Save, SaveKept: String;
  Code: Integer;
  Ok: Boolean;
begin
  Added := TStringList.Create;
  RemoveCzech;
  HadPatch12 := Patch12Present;
  Save := ModDir + '\save';
  SaveKept := ModDir + '\save_cz_kept';
  { patch odsouvá uložené pozice vždy; kdo už verzi 12.0 má, o ně nesmí přijít }
  if HadPatch12 and DirExists(Save) and not DirExists(SaveKept) then
    RenameFile(Save, SaveKept);

  Components := 'basic';
  if WizardIsComponentSelected('readme') then Components := Components + ',readme';
  if WizardIsComponentSelected('plus') then Components := Components + ',plus';
  if WizardIsComponentSelected('extras') then Components := Components + ',extras';
  Params := '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /TYPE=custom /COMPONENTS="' + Components + '" /DIR="' + ExpandConstant('{app}') + '"' +
    ' /LOG="' + ExpandConstant('{app}\_CZ\patch12.log') + '"';
  Log('Patch 12.0: ' + Params);
  WizardForm.StatusLabel.Caption := CustomMessage('UpRunning');
  WizardForm.FilenameLabel.Caption := '';
  WizardForm.ProgressGauge.Style := npbstMarquee;
  ForceDirectories(ExpandConstant('{app}\_CZ'));
  try
#ifdef TestWithoutPatch
    Ok := True; Code := 0;
#else
    Ok := Exec(ExpandConstant('{tmp}\VTMBup120.exe'), Params, '', SW_HIDE, ewWaitUntilTerminated, Code);
#endif
  finally
    WizardForm.ProgressGauge.Style := npbstNormal;
    if DirExists(SaveKept) then
    begin
      if DirExists(Save) then RenameFile(Save, Save + '_empty');
      if RenameFile(SaveKept, Save) then DelTree(Save + '_empty', True, True, True);
    end;
  end;
  if not Ok or (Code <> 0) then
  begin
    SuppressibleMsgBox(FmtMessage(CustomMessage('UpFailed'), [IntToStr(Code)]), mbCriticalError, MB_OK, IDOK);
    Abort;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
  begin
    if DirExists(ModDir) then RemoveCzech;
    DeleteFile(ExpandConstant('{app}\_CZ\patch12.log'));
    RemoveDir(ExpandConstant('{app}\_CZ'));
  end;
end;

{ ---- písma staré češtiny ve Windows ---- }

function RemoveFontResource(Name: String): BOOL;
  external 'RemoveFontResourceW@gdi32.dll stdcall setuponly';

function OldFontsPresent: Boolean;
begin
  Result := HasFiles(ExpandConstant('{commonfonts}\VTMB_*_IS.TTF'));
end;

procedure RemoveOldFonts;
var
  F: TFindRec;
  Names: TArrayOfString;
  I: Integer;
  Key, Value, Dir: String;
begin
  Key := 'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts';
  Dir := ExpandConstant('{commonfonts}\');
  if RegGetValueNames(HKLM, Key, Names) then
    for I := 0 to GetArrayLength(Names) - 1 do
      if RegQueryStringValue(HKLM, Key, Names[I], Value) and (Pos('VTMB_', Uppercase(ExtractFileName(Value))) = 1) then
        RegDeleteValue(HKLM, Key, Names[I]);
  if not FindFirst(Dir + 'VTMB_*_IS.TTF', F) then Exit;
  try
    repeat
      RemoveFontResource(Dir + F.Name);
      if not DeleteFile(Dir + F.Name) then RestartReplace(Dir + F.Name, '');
    until not FindNext(F);
  finally
    FindClose(F);
  end;
end;

<event('CurStepChanged')>
procedure AfterFiles(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and (Added <> nil) then
  begin
    Added.SaveToFile(AddedFile);
    SwapLabel('Field of View', 'Zorn'#$E9' pole');
  end;
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('oldfonts') then RemoveOldFonts;
end;
