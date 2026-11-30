<#
.SYNOPSIS
  Install the skills in this repository into agent skill directories.
.DESCRIPTION
  Default is a directory junction (no admin rights needed), so `git pull` updates every install.
.EXAMPLE
  .\install.ps1 -Target claude      # claude | codex | agents | all | <path>
  .\install.ps1 -Copy               # copy instead of junction
  .\install.ps1 -List
  .\install.ps1 -Uninstall
#>
[CmdletBinding()]
param(
  [string[]]$Target = @('claude'),
  [switch]$Copy,
  [switch]$List,
  [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'
$Repo = Split-Path -Parent $MyInvocation.MyCommand.Path
$Src = Join-Path $Repo 'skills'
$Marker = '.installed-by-feature-ledger'
$Home_ = [Environment]::GetFolderPath('UserProfile')

$named = @{
  claude = Join-Path $Home_ '.claude\skills'
  codex  = Join-Path $Home_ '.codex\skills'
  agents = Join-Path $Home_ '.agents\skills'
}
$dirs = foreach ($t in $Target) {
  if ($t -eq 'all') { $named.Values }
  elseif ($named.ContainsKey($t)) { $named[$t] }
  else { $t }
}

$skills = Get-ChildItem -Directory $Src | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }
if (-not $skills) { throw "no skills found in $Src" }

if ($List) { $skills | ForEach-Object { "$($_.Name) -> $($_.FullName)" }; return }

function Test-Owned([string]$Path) {
  $item = Get-Item -LiteralPath $Path -Force
  if ($item.LinkType -eq 'Junction' -or $item.LinkType -eq 'SymbolicLink') {
    return ($item.Target | Where-Object { $_ -like "$Src*" }) -ne $null
  }
  return Test-Path (Join-Path $Path $Marker)
}

function Remove-Install([string]$Path) {
  $item = Get-Item -LiteralPath $Path -Force
  if ($item.LinkType) { [System.IO.Directory]::Delete($Path) }   # removes the link, never the target
  else { Remove-Item -LiteralPath $Path -Recurse -Force }
}

foreach ($dir in $dirs) {
  foreach ($skill in $skills) {
    $dest = Join-Path $dir $skill.Name
    $exists = Test-Path -LiteralPath $dest
    if ($Uninstall) {
      if ($exists -and (Test-Owned $dest)) { Remove-Install $dest; "removed $dest" }
      else { "skip   $dest (not installed from this repo)" }
      continue
    }
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    if ($exists) {
      if (Test-Owned $dest) { Remove-Install $dest }
      else { Write-Warning "skip $dest (exists and was not installed from this repo)"; continue }
    }
    if ($Copy) {
      Copy-Item -Recurse -Path $skill.FullName -Destination $dest
      New-Item -ItemType File -Path (Join-Path $dest $Marker) | Out-Null
      "copied $dest"
    } else {
      New-Item -ItemType Junction -Path $dest -Target $skill.FullName | Out-Null
      "linked $dest -> $($skill.FullName)"
    }
  }
}
