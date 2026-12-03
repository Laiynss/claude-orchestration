# Queue engine: runs jobs one at a time, urgent ones first.
# Stops by itself after 10 minutes with nothing to do.
$root = if ($env:QUEUE_HOME) { $env:QUEUE_HOME } else { $PSScriptRoot }
$dirs = 'pending','running','done','failed','logs' | ForEach-Object { $d = Join-Path $root $_; New-Item -ItemType Directory -Force $d | Out-Null; $d }
$pending, $running, $done, $failed, $logs = $dirs

# Single instance
$lock = Join-Path $root 'engine.lock'
if (Test-Path $lock) {
  $id = Get-Content $lock -ErrorAction SilentlyContinue
  if ($id -and $id -ne $PID -and (Get-Process -Id $id -ErrorAction SilentlyContinue)) { "Engine already running (PID $id)."; exit }
}
Set-Content $lock $PID
$host.UI.RawUI.WindowTitle = 'Job queue'

# A job still in "running" means the engine was interrupted: put it back at the head of the queue
Get-ChildItem $running -Filter *.json | ForEach-Object { Move-Item $_.FullName (Join-Path $pending ('0_' + $_.Name)) -Force }

$idle = 0
try {
  while ($true) {
    $job = Get-ChildItem $pending -Filter *.json | Sort-Object Name | Select-Object -First 1
    if (-not $job) {
      if ($idle -ge 60) { break }
      Start-Sleep -Seconds 10; $idle++; continue
    }
    $idle = 0
    # Optional hook run before each job (for example a script that frees memory)
    if ($env:QUEUE_PRE_JOB) { & cmd.exe /c $env:QUEUE_PRE_JOB | Out-Null }
    $current = Join-Path $running $job.Name
    Move-Item $job.FullName $current -Force
    $j = Get-Content $current -Raw -Encoding UTF8 | ConvertFrom-Json
    $log = Join-Path $logs (($j.name -replace '[^\w\-]', '_') + '.log')
    $start = Get-Date
    Write-Host ("[{0:HH:mm}] Start : {1}" -f $start, $j.name) -ForegroundColor Cyan
    "=== $($j.name) - started $start`r`n$($j.command)`r`n" | Set-Content $log -Encoding UTF8

    # Outer quotes: cmd /c strips the first and last one, which keeps the command's own quotes intact.
    # Parentheses: the redirection covers the whole command, even with && or |
    $line = '/c "(' + $j.command + ') >> "' + $log + '" 2>&1"'
    $p = Start-Process cmd.exe -ArgumentList $line -WorkingDirectory $j.directory -WindowStyle Hidden -PassThru
    $null = $p.Handle   # required to read ExitCode afterwards
    try { $p.PriorityClass = 'BelowNormal' } catch {}
    $p.WaitForExit()
    $code = $p.ExitCode
    $minutes = [int]((Get-Date) - $start).TotalMinutes
    "`r`n=== end $(Get-Date) - exit code $code - $minutes min" | Add-Content $log -Encoding UTF8

    if ($code -eq 0) {
      Move-Item $current (Join-Path $done $job.Name) -Force
      Write-Host ("[{0:HH:mm}] OK    : {1}" -f (Get-Date), $j.name) -ForegroundColor Green
    } else {
      Move-Item $current (Join-Path $failed $job.Name) -Force
      Write-Host ("[{0:HH:mm}] FAILED: {1} (code {2}) -> {3}" -f (Get-Date), $j.name, $code, $log) -ForegroundColor Red
    }
  }
} finally {
  Remove-Item $lock -ErrorAction SilentlyContinue
}
