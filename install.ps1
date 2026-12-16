param(
  [ValidateSet("agents", "claude")]
  [string]$Runtime = "agents",
  [switch]$Project
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Base = if ($Project) { (Get-Location).Path } else { $HOME }
$Dest = Join-Path $Base ".$Runtime" "skills"
New-Item -ItemType Directory -Force -Path $Dest | Out-Null

foreach ($Skill in @("freeing-disk-space", "freeing-disk-space-full-access")) {
  $Src = Join-Path $Root "skills\$Skill"
  if (-not (Test-Path (Join-Path $Src "SKILL.md"))) {
    throw "Missing skill: $Src"
  }
  $Dst = Join-Path $Dest $Skill
  if (Test-Path $Dst) {
    Remove-Item -Force -Recurse -Path $Dst
  }
  Copy-Item -Recurse -Force -Path $Src -Destination $Dst
}

Write-Host "Installed 2 skills to $Dest"
