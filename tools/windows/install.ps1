# Horsebox Nav fuel prices - Windows installer. Run in PowerShell (no admin needed):
#   irm https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/windows/install.ps1 | iex
# To keep the saved keys and only refresh the scripts and the task, set $env:HBF_KEEP_KEYS='1' first.
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Dir  = Join-Path $env:LOCALAPPDATA 'HorseboxFuel'
$Raw  = 'https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools'
$Task = 'Horsebox Nav fuel prices'
Write-Host '== Horsebox Nav fuel prices =='

# Python: the py launcher first, then python; the Microsoft Store placeholder doesn't count
function Find-Python($exe) {
  if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { return $null }
  try { $out = & $exe -c 'import sys;print(sys.executable)' 2>$null } catch { return $null }
  if ($LASTEXITCODE -ne 0 -or -not $out) { return $null }
  $out = ([string]($out | Select-Object -Last 1)).Trim()
  if (Test-Path $out) { return $out } else { return $null }
}
$py = Find-Python 'py'
if (-not $py) { $py = Find-Python 'python' }
if (-not $py) {
  Write-Host "Python isn't installed yet. Run this, close PowerShell, open it again and run the installer again:" -ForegroundColor Yellow
  Write-Host '  winget install -e --id Python.Python.3.12'
  return
}
$pyw = Join-Path (Split-Path $py) 'pythonw.exe'
if (-not (Test-Path $pyw)) { $pyw = $py }
Write-Host "Python: $py"

New-Item -ItemType Directory -Force -Path $Dir | Out-Null
Invoke-WebRequest -UseBasicParsing "$Raw/fuel_sync.py" -OutFile (Join-Path $Dir 'fuel_sync.py')
Invoke-WebRequest -UseBasicParsing "$Raw/windows/fuel_win.py" -OutFile (Join-Path $Dir 'fuel_win.py')
$script = Join-Path $Dir 'fuel_win.py'

if ($env:HBF_KEEP_KEYS -ne '1' -or -not (Test-Path (Join-Path $Dir 'keys.bin'))) {
  & $py $script --setup
  if ($LASTEXITCODE -ne 0) { Write-Host 'Keys were not saved - run the installer again.' -ForegroundColor Red; return }
}

# Every 2 hours while you're signed in, plus at sign-in; a run missed while the PC was off starts when it's back
$daily = New-ScheduledTaskTrigger -Daily -At '00:05'
$daily.Repetition = (New-ScheduledTaskTrigger -Once -At '00:05' -RepetitionInterval (New-TimeSpan -Hours 2) -RepetitionDuration (New-TimeSpan -Days 1)).Repetition
$logon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$logon.Delay = 'PT3M'
$action = New-ScheduledTaskAction -Execute $pyw -Argument ('"' + $script + '"') -WorkingDirectory $Dir
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -RunOnlyIfNetworkAvailable `
         -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -MultipleInstances IgnoreNew
$who = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $Task -Action $action -Trigger @($daily, $logon) -Settings $set -Principal $who -Force | Out-Null

Write-Host 'Running a first download now (about 1-2 minutes)...'
& $py $script
if ($LASTEXITCODE -eq 0) { Write-Host 'SUCCESS - prices are published.' -ForegroundColor Green }
else { Write-Host "It didn't work - tell Claude, it can read the status." -ForegroundColor Red }
Write-Host "Set to run every 2 hours while you're signed in to this PC. Log: $(Join-Path $Dir 'fuel.log')"
