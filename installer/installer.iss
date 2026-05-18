; ============================================================================
;  Hunyuan3D2 OneClick3D - Inno Setup installer
;
;  Compile with:    iscc installer.iss
;  (Inno Setup 6.x required: https://jrsoftware.org/isdl.php)
;
;  Produces:        Output\Hunyuan3D2_Setup.exe  (~6-8 GB, slim - no models)
;
;  Pre-flight check: GPU/driver/disk space
;  Post-install:    desktop + start menu shortcut to RUN.bat
; ============================================================================

#define MyAppName        "Hunyuan3D2 OneClick3D"
#define MyAppVersion     "2.1.0"
#define MyAppPublisher   "Tencent / OneClick3D port"
#define MyAppURL         "https://github.com/Tencent/Hunyuan3D"
#define MyAppExeName     "RUN.bat"
#define MyStagingDir     "_staging"

[Setup]
AppId={{A7F3D8E2-4C9B-4F1A-B6E3-9D5C2F8A1B47}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\Hunyuan3D2
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=no
LicenseFile={#MyStagingDir}\Hunyuan3D-2.1\LICENSE
OutputDir=Output
OutputBaseFilename=Hunyuan3D2_Setup
SetupIconFile={#MyStagingDir}\assets\branding\oneclick3d.ico
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
LZMANumBlockThreads=4
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
ArchitecturesAllowed=x64compatible
; ~11 GB extracted to disk + ~60 GB for model downloads on first launch
ExtraDiskSpaceRequired=75161927680
; Slim build may fit in a single EXE, but keep spanning as safety net
; for edge cases where the compressed output exceeds 4.2 GB.
; All slice files MUST be kept together when distributing or running setup.
DiskSpanning=yes
DiskSliceSize=2100000000
SlicesPerDisk=1
; Disallow running while installer is running
CloseApplications=yes
RestartApplications=no
UninstallDisplayName={#MyAppName} {#MyAppVersion}
UninstallDisplayIcon={app}\assets\branding\oneclick3d.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "french";  MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Whole staging tree -> {app}
Source: "{#MyStagingDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; first-run helper (overwrites any one in staging)
Source: "first_run.bat"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}";       Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; IconFilename: "{app}\assets\branding\oneclick3d.ico"
Name: "{group}\Update";             Filename: "{app}\UPDATE.bat";      WorkingDir: "{app}"; IconFilename: "{app}\assets\branding\oneclick3d.ico"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; IconFilename: "{app}\assets\branding\oneclick3d.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\first_run.bat";  Description: "View first-launch info"; Flags: postinstall shellexec skipifsilent
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: postinstall nowait shellexec skipifsilent unchecked

[Code]
function HasNvidiaGpu(): Boolean;
var
  ResultCode: Integer;
  TmpFile: String;
  Lines: TArrayOfString;
begin
  Result := False;
  TmpFile := ExpandConstant('{tmp}\nvsmi.txt');
  // run nvidia-smi -L; capture output via cmd /c
  if Exec(ExpandConstant('{cmd}'),
          '/c nvidia-smi -L > "' + TmpFile + '" 2>&1',
          '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    if (ResultCode = 0) and FileExists(TmpFile) then
    begin
      if LoadStringsFromFile(TmpFile, Lines) then
      begin
        if (GetArrayLength(Lines) > 0) and (Pos('GPU', Lines[0]) > 0) then
          Result := True;
      end;
    end;
  end;
end;

function InitializeSetup(): Boolean;
var
  Msg: String;
begin
  Result := True;
  if not HasNvidiaGpu() then
  begin
    Msg := 'No NVIDIA GPU detected (nvidia-smi failed).' + #13#10 + #13#10 +
           'Hunyuan3D2 requires an NVIDIA GPU with a recent driver ' +
           '(CUDA 12.x compatible, ~RTX 20 series or newer recommended, 8 GB VRAM minimum).' + #13#10 + #13#10 +
           'Continue installation anyway?';
    if MsgBox(Msg, mbConfirmation, MB_YESNO) = IDNO then
      Result := False;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  HfDir: String;
begin
  if CurStep = ssPostInstall then
  begin
    // ensure HF cache dir exists so first-run download works without surprises
    HfDir := ExpandConstant('{app}\HuggingFaceHub');
    if not DirExists(HfDir) then
      CreateDir(HfDir);
  end;
end;
