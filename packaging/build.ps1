$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$compiler = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") | Where-Object {Test-Path $_} | Select-Object -First 1
if (!$compiler) {throw 'Install Inno Setup 6 first.'}
New-Item -ItemType Directory -Force dist | Out-Null
git archive --format=zip -o dist/source.zip HEAD
if ($LASTEXITCODE) {throw 'Git archive failed.'}
$stage = Join-Path $PWD 'dist\source'
if (Test-Path $stage) {throw 'Move the old dist/source staging directory before rebuilding.'}
Expand-Archive -LiteralPath dist/source.zip -DestinationPath $stage
& $compiler /Qp packaging/Mira.iss
if ($LASTEXITCODE) {throw 'Inno compilation failed.'}
Get-ChildItem dist -Filter 'Mira-Setup-*.exe' | ForEach-Object {
    $hash=(Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $($_.Name)" | Set-Content -Encoding ascii -LiteralPath ($_.FullName+'.sha256')
}
