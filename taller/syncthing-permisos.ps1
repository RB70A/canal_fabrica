# Correr como administrador. OK de Agus, 24/12/2026.
# 1) Firewall: solo Syncthing, solo desde la red local. 2) Arranque al iniciar sesion, sin privilegios.
param([string]$Usuario, [string]$Salida)
$ErrorActionPreference = 'Stop'
try {
  $raiz = Split-Path $PSScriptRoot -Parent
  $exe = "$raiz\herramientas\syncthing-2.2.0\syncthing.exe"
  $datos = "$raiz\herramientas\syncthing-datos"
  Get-NetFirewallRule -DisplayName 'Canal Syncthing*' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
  $c = @{Direction='Inbound'; Action='Allow'; Program=$exe; RemoteAddress='LocalSubnet'; Profile='Any'}
  New-NetFirewallRule @c -DisplayName 'Canal Syncthing (datos)' -Protocol TCP -LocalPort 22000 | Out-Null
  New-NetFirewallRule @c -DisplayName 'Canal Syncthing (descubrir)' -Protocol UDP -LocalPort 21027 | Out-Null
  $a = New-ScheduledTaskAction -Execute $exe -Argument "serve --home=`"$datos`" --no-console --no-browser --no-upgrade --no-port-probing --log-file=`"$datos\syncthing.log`""
  $t = New-ScheduledTaskTrigger -AtLogOn -User $Usuario
  $p = New-ScheduledTaskPrincipal -UserId $Usuario -LogonType Interactive -RunLevel Limited
  $s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -Priority 8 -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
  Register-ScheduledTask -TaskName 'Canal Syncthing' -Action $a -Trigger $t -Principal $p -Settings $s -Force | Out-Null
  'OK' | Out-File $Salida -Encoding ascii
} catch { "ERROR $_" | Out-File $Salida -Encoding ascii }
