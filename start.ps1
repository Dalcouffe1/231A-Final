param(
    [string]$Python,
    [string]$Archive,
    [int]$Port = 18765,
    # -Open: start the server in its own minimized window (or reuse a running one) and open the browser.
    [switch]$Open,
    [switch]$NoBrowser
)

$ErrorActionPreference = 'Stop'
$url = "http://127.0.0.1:$Port/"

function Test-Workspace {
    try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 "$($url)api/state" | Out-Null; return $true } catch { return $false }
}

if (-not $Python) {
    $local = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    if (Test-Path -LiteralPath $local) {
        $Python = $local
    } else {
        $runtime = Get-AppxPackage -Name 'OpenAI.CodexPrimaryRuntime*' -ErrorAction SilentlyContinue |
            Sort-Object Version -Descending |
            ForEach-Object { Join-Path $_.InstallLocation 'dependencies/python/python.exe' } |
            Where-Object { Test-Path -LiteralPath $_ } |
            Select-Object -First 1
        $Python = if ($runtime) { $runtime } else { 'python' }
    }
}

$arguments = @((Join-Path $PSScriptRoot 'server.py'), '--port', $Port)
if ($Archive) {
    $arguments += @('--import', $Archive)
}

if (-not $Open) {
    & $Python @arguments
    exit $LASTEXITCODE
}

if (-not (Test-Workspace)) {
    $quoted = $arguments | ForEach-Object { '"' + $_ + '"' }
    Start-Process -FilePath $Python -ArgumentList $quoted -WorkingDirectory $PSScriptRoot -WindowStyle Minimized
    $deadline = (Get-Date).AddSeconds(60)
    while (-not (Test-Workspace)) {
        if ((Get-Date) -gt $deadline) {
            (New-Object -ComObject WScript.Shell).Popup("The study workspace did not start within 60 seconds. Open PowerShell in this folder and run .\start.ps1 to see the error.", 0, 'Advanced Controls', 48) | Out-Null
            exit 1
        }
        Start-Sleep -Milliseconds 500
    }
}
if (-not $NoBrowser) { Start-Process $url }
