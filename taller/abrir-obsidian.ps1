# Abre la boveda del canal en Obsidian. La primera vez la registra; si Obsidian ya tiene su lista, no la toca.
$exe = "$env:LOCALAPPDATA\Programs\Obsidian\Obsidian.exe"
if (-not (Test-Path $exe)) { Write-Output 'Obsidian no esta instalado'; exit 1 }
$cfg = "$env:APPDATA\obsidian\obsidian.json"
$boveda = (Resolve-Path "$PSScriptRoot\..\guiones").Path
if (-not (Test-Path $cfg)) {
    New-Item -ItemType Directory -Force (Split-Path $cfg) | Out-Null
    $ts = [DateTimeOffset]::Now.ToUnixTimeMilliseconds()
    $j = @{ vaults = @{ 'ca9a100000000001' = @{ path = $boveda; ts = $ts; open = $true } } } | ConvertTo-Json -Depth 5 -Compress
    [IO.File]::WriteAllText($cfg, $j)
    Write-Output 'Boveda registrada'
}
Start-Process $exe 'obsidian://open?vault=guiones&file=Archivo.base'
Write-Output "Abierto: $boveda"
