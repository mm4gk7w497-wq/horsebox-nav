# Horsebox Nav fuel prices - remove from this Windows PC (task, scripts and saved keys). Run in PowerShell:
#   irm https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/windows/uninstall.ps1 | iex
$Dir = Join-Path $env:LOCALAPPDATA 'HorseboxFuel'
Unregister-ScheduledTask -TaskName 'Horsebox Nav fuel prices' -Confirm:$false -ErrorAction SilentlyContinue
if (Test-Path $Dir) { Remove-Item -Recurse -Force $Dir }
Write-Host 'Removed: scheduled task, scripts and saved keys.'
