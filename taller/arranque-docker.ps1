# Prende Docker (n8n arranca con él) y deja su ventana minimizada: en el monitor siempre queda Claude Code (Agus, 28/12/2026).
$exe = (Get-Command docker -ErrorAction SilentlyContinue).Source
if (-not $exe) { $exe = "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin\docker.exe" }
Start-Process $exe -ArgumentList 'desktop','start' -WindowStyle Hidden
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern bool ShowWindowAsync(System.IntPtr h,int n); [DllImport("user32.dll")] public static extern bool IsIconic(System.IntPtr h);'
$fin = (Get-Date).AddMinutes(3); $quieta = 0
while ((Get-Date) -lt $fin -and $quieta -lt 30) {
  Start-Sleep 1
  $v = @(Get-Process 'Docker Desktop' -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 })
  foreach ($p in $v) { if (-not [W.U]::IsIconic($p.MainWindowHandle)) { [void][W.U]::ShowWindowAsync($p.MainWindowHandle, 7); $quieta = 0 } }
  if ($v) { $quieta++ }
}
