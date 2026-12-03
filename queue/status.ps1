# Shows the state of the queue
$root = if ($env:QUEUE_HOME) { $env:QUEUE_HOME } else { $PSScriptRoot }
foreach ($state in 'running', 'pending', 'failed', 'done') {
  $f = Get-ChildItem (Join-Path $root $state) -Filter *.json -ErrorAction SilentlyContinue | Sort-Object Name
  if ($state -eq 'done') { $f = $f | Select-Object -Last 5 }
  "== $state ($(@($f).Count)) =="
  $f | ForEach-Object { $j = Get-Content $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json; "  $($j.name)   [added $($j.added)]" }
}
$lock = Join-Path $root 'engine.lock'
$id = if (Test-Path $lock) { Get-Content $lock } else { $null }
if ($id -and (Get-Process -Id $id -ErrorAction SilentlyContinue)) { "Engine: running (PID $id)" } else { "Engine: stopped" }
