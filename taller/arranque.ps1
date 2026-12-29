# Deja al servicio y a Docker arrancando al iniciar sesion en Windows, sin ventanas y sin privilegios. OK de Agus, 28/12/2026.
# Uso: arranque.ps1            los instala     |     arranque.ps1 -Sacar     los saca
param([switch]$Sacar)
$ErrorActionPreference = 'Stop'; $raiz = Split-Path $PSScriptRoot -Parent; $yo = "$env:USERDOMAIN\$env:USERNAME"
if ($Sacar) { 'Canal Servicio','Canal Docker' | ForEach-Object { Unregister-ScheduledTask -TaskName $_ -Confirm:$false }; 'sacados'; exit }
$t = New-ScheduledTaskTrigger -AtLogOn -User $yo
$p = New-ScheduledTaskPrincipal -UserId $yo -LogonType Interactive -RunLevel Limited
$s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -RestartCount 20 -RestartInterval (New-TimeSpan -Minutes 1) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$a = New-ScheduledTaskAction -Execute "$raiz\.venv\Scripts\pythonw.exe" -Argument 'taller\servicio.py' -WorkingDirectory $raiz
Register-ScheduledTask -TaskName 'Canal Servicio' -Action $a -Trigger $t -Principal $p -Settings $s -Force | Out-Null
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$raiz\taller\arranque-docker.ps1`"" -WorkingDirectory $raiz
Register-ScheduledTask -TaskName 'Canal Docker' -Action $a -Trigger $t -Principal $p -Settings $s -Force | Out-Null
Get-ScheduledTask -TaskName 'Canal *' | Select-Object TaskName, State
