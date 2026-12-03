# Installs the read-first guardrail as a MANAGED hook. Must be run by the user, from an administrator PowerShell.
#   powershell -NoProfile -ExecutionPolicy Bypass -File guardrails\install.ps1
# -Preview prints the settings that would be written and changes nothing.
param(
  [string]$Python,
  [switch]$AllowUserPython,
  [switch]$Preview
)
$ErrorActionPreference = 'Stop'
$base = Join-Path $env:ProgramFiles 'ClaudeCode'
$target = Join-Path $base 'guardrails'
$settings = Join-Path $base 'managed-settings.json'

if (-not $Python) { $Python = (Get-Command python.exe).Source }
if (-not $Preview) {
  $admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  if (-not $admin) { throw 'Run this from an administrator PowerShell.' }
  if (-not $Python.StartsWith($env:ProgramFiles, [StringComparison]::OrdinalIgnoreCase) -and -not $AllowUserPython) {
    throw "Python at '$Python' is not under Program Files: a non-admin process could replace it. Install Python for all users and pass -Python, or accept the risk with -AllowUserPython."
  }
  if (Test-Path $settings) { throw "$settings already exists. Merge the hooks by hand (see -Preview); nothing was changed." }
}

$hook = [ordered]@{ type = 'command'; command = $Python; args = @('-I', (Join-Path $target 'guard.py')); timeout = 30; onFailure = 'block' }
$post = [ordered]@{ type = 'command'; command = $Python; args = @('-I', (Join-Path $target 'guard.py')); timeout = 30 }
$json = [ordered]@{ hooks = [ordered]@{
  SessionStart = @(@{ hooks = @($post) })
  PreToolUse   = @(@{ matcher = '*'; hooks = @($hook) })
  PostToolUse  = @(@{ matcher = 'Read'; hooks = @($post) })
} } | ConvertTo-Json -Depth 8

if ($Preview) { $json; return }
New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'guard.py'), (Join-Path $PSScriptRoot 'config.json') $target
[IO.File]::WriteAllText($settings, $json)
"Installed. Guardrail: $target"
"Settings: $settings"
"To remove it: delete both, from an administrator PowerShell."
