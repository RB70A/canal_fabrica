# Instala Docker Desktop para este usuario, sin administrador y con los datos en D:
# Agus acepto los terminos de Docker el 24/12/2026.
$raiz = Split-Path $PSScriptRoot -Parent
$exe = "$raiz\herramientas\docker\DockerDesktopInstaller.exe"
if ((Get-AuthenticodeSignature $exe).Status -ne 'Valid') { Write-Output 'FIRMA INVALIDA'; exit 1 }
$p = Start-Process -Wait -PassThru -FilePath $exe -ArgumentList 'install','--user','--quiet','--accept-license','--backend=wsl-2','--disable-analytics',"--wsl-default-data-root=$raiz\herramientas\docker\datos"
Write-Output "INSTALADOR TERMINADO codigo $($p.ExitCode)"
Test-Path "$env:LOCALAPPDATA\Programs\DockerDesktop"
