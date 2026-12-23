# Registers a Windows scheduled task (for this user only, no admin needed) that keeps Orbit running:
# it starts Orbit when you log in and checks every 10 minutes, restarting it if it has stopped.
# Remove it with .\scripts\uninstall-autostart.ps1
. "$PSScriptRoot\_common.ps1"
$TaskName = "Orbit Trading Lab"
# Goes through pythonw.exe so that no window flashes up every 10 minutes.
$script = Join-Path $PSScriptRoot "ensure-running-hidden.pyw"
$pyw = Get-Command pythonw.exe -All -ErrorAction SilentlyContinue | Where-Object Source -notlike "*\WindowsApps\*" |
  Select-Object -First 1 -ExpandProperty Source
if (-not $pyw) { throw "pythonw.exe not found. Install Python and make sure it is on PATH." }
$action = New-ScheduledTaskAction -Execute $pyw -WorkingDirectory $Root -Argument "`"$script`""
$user = "$env:USERDOMAIN\$env:USERNAME"
$atLogon = New-ScheduledTaskTrigger -AtLogOn -User $user
$atLogon.Delay = "PT1M"  # give the network a minute after login
$every10 = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 10)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
  -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 5)
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger @($atLogon, $every10) -Settings $settings `
  -Principal $principal -Description "Keeps Orbit Trading Lab (paper trading) running. Created by scripts\install-autostart.ps1." -Force | Out-Null
Write-Host "Scheduled task '$TaskName' installed: starts Orbit at login and checks every 10 minutes." -ForegroundColor Green
Write-Host "A deliberate .\scripts\stop.ps1 is respected until you run .\scripts\start.ps1 again."
