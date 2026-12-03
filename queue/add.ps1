# Adds a job to the queue. It starts as soon as the previous one is done.
# Example:
#   powershell -NoProfile -ExecutionPolicy Bypass -File queue\add.ps1 -Name demo -Directory C:\path\to\project -Command "echo hello" [-Urgent]
param(
  [Parameter(Mandatory)][string]$Name,
  [Parameter(Mandatory)][string]$Directory,
  [Parameter(Mandatory)][string]$Command,
  [switch]$Urgent
)
$root = if ($env:QUEUE_HOME) { $env:QUEUE_HOME } else { $PSScriptRoot }
$pending = Join-Path $root 'pending'
New-Item -ItemType Directory -Force $pending | Out-Null
$Directory = (Resolve-Path -LiteralPath $Directory -ErrorAction Stop).Path
$prio = if ($Urgent) { '0' } else { '5' }
$clean = ($Name -replace '[^\w\-]', '_')
$file = Join-Path $pending ("{0}_{1:yyyyMMdd-HHmmss}_{2}.json" -f $prio, (Get-Date), $clean)
[pscustomobject]@{ name = $Name; directory = $Directory; command = $Command; added = (Get-Date).ToString('s') } |
  ConvertTo-Json | Set-Content -LiteralPath $file -Encoding UTF8

# Start the engine if it is not already running
$lock = Join-Path $root 'engine.lock'
$running = $false
if (Test-Path $lock) {
  $id = Get-Content $lock -ErrorAction SilentlyContinue
  if ($id -and (Get-Process -Id $id -ErrorAction SilentlyContinue)) { $running = $true }
}
if (-not $running) {
  Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',"`"$PSScriptRoot\engine.ps1`"" -WindowStyle Minimized
}
"Added: $Name. Log: $root\logs\$clean.log"
