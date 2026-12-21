#define Version "8.1.0"
[Setup]
AppId=Kankan059.Mira.Offline
AppName=Mira
AppVersion={#Version}
AppPublisher=kankan059
AppPublisherURL=https://github.com/kankan059/personal-ai
DefaultDirName={localappdata}\Programs\Mira
DefaultGroupName=Mira
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
MinVersion=10.0.22000
DisableProgramGroupPage=yes
WizardStyle=modern
OutputDir=..\dist
OutputBaseFilename=Mira-Setup-{#Version}-x64
SetupIconFile=Mira.ico
UninstallDisplayIcon={app}\Mira.ico
Compression=lzma2
SolidCompression=yes
CloseApplications=no
InfoBeforeFile=before.txt

[Tasks]
Name: desktopicon; Description: "Create a Mira shortcut on my desktop"
Name: download; Description: "Install dependencies and download AI models now (internet required)"

[Files]
Source: "..\dist\source\*.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\source\*.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\source\*.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\source\models.lock.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\source\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\source\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "Mira.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "Mira.cmd"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Mira"; Filename: "{app}\Mira.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\Mira.ico"
Name: "{group}\Repair Mira"; Filename: "{app}\Setup.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\Mira.ico"
Name: "{userdesktop}\Mira"; Filename: "{app}\Mira.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\Mira.ico"; Tasks: desktopicon

[Code]
var
  Ready: Boolean;
  Attempted: Boolean;
procedure CurStepChanged(CurStep: TSetupStep);
var
  ExitCode: Integer;
begin
  if CurStep = ssPostInstall then begin
    DeleteFile(ExpandConstant('{app}\.mira-ready'));
    if WizardIsTaskSelected('download') then begin
      Attempted := True;
      WizardForm.StatusLabel.Caption := 'Preparing Python and AI models. See the download window for progress.';
      Ready := Exec(ExpandConstant('{cmd}'), '/D /C Setup.cmd --yes', ExpandConstant('{app}'), SW_SHOW, ewWaitUntilTerminated, ExitCode);
      Ready := Ready and (ExitCode = 0) and FileExists(ExpandConstant('{app}\.mira-ready'));
    end;
  end;
end;
procedure CurPageChanged(CurPageID: Integer);
begin
  if (CurPageID = wpFinished) and not Ready then begin
    WizardForm.FinishedHeadingLabel.Caption := 'Mira needs first-run setup';
    WizardForm.FinishedLabel.Caption := 'Open Mira with an internet connection to finish downloading dependencies and AI models. Verified files will be reused.';
  end;
end;
function GetCustomSetupExitCode: Integer;
begin
  if Attempted and not Ready then Result := 2 else Result := 0;
end;
