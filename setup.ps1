# Installs what the studio needs on Windows. Safe to run again. Asks before installing a program.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function Update-SessionPath {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ";$env:USERPROFILE\.local\bin"
}
function Assert-Ok($what) { if ($LASTEXITCODE) { throw "$what failed, see the message above" } }

Update-SessionPath
foreach ($p in @(@('ffmpeg', 'Gyan.FFmpeg'), @('uv', 'astral-sh.uv'), @('agy', 'Google.AntigravityCLI'))) {
    if (Get-Command $p[0] -ErrorAction SilentlyContinue) { Write-Host "$($p[0]) is installed"; continue }
    if ((Read-Host "$($p[0]) is missing. Install $($p[1]) with winget? (y/n)") -ne 'y') { throw "$($p[0]) is needed" }
    winget install --id $p[1] -e --source winget
    Assert-Ok $p[1]
    Update-SessionPath
}

if (-not (Test-Path .venv)) { uv venv --python 3.13 .venv; Assert-Ok 'uv venv' }
uv pip install --python .venv\Scripts\python.exe --only-binary :all: -r requirements.txt; Assert-Ok 'Python packages'
.venv\Scripts\python.exe -m playwright install chromium; Assert-Ok 'Chromium'
if (-not (Get-Command colab -ErrorAction SilentlyContinue)) { uv tool install google-colab-cli==0.8.1; Assert-Ok 'Colab CLI' }
New-Item -ItemType Directory -Force channel, footage, music, reels, UPLOAD | Out-Null
foreach ($s in 'gpu', 'voice', 'images', 'animate', 'reel', 'lyric') { .venv\Scripts\python.exe "$s.py" --self-test; Assert-Ok "$s.py" }

Write-Host "`nReady. Two steps are left, once:"
Write-Host "1. Run: colab usage     and sign in with a personal Google account."
Write-Host "2. Run: agy             in this folder, sign in, and say: make a video"
