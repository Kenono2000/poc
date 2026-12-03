<#
.SYNOPSIS
    Test suite for run.ps1 - validates syntax, action routing, and safety invariants.
    Does NOT launch any services, open windows, or modify the workspace.

.DESCRIPTION
    Runs static analysis on run.ps1 to catch regressions after changes.
    Execute with:  pwsh -File tests\run.ps1.tests.ps1
#>

$ErrorActionPreference = 'Stop'
$ScriptRoot = Split-Path -Parent $PSCommandPath
$RunPs1 = Resolve-Path (Join-Path $ScriptRoot "..\run.ps1")

$passed = 0
$failed = 0

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if ($Condition) {
        Write-Host "  [PASS] $Message" -ForegroundColor Green
        $script:passed++
    } else {
        Write-Host "  [FAIL] $Message" -ForegroundColor Red
        $script:failed++
    }
}

function Assert-Matches {
    param([string]$Content, [string]$Pattern, [string]$Message)
    $found = $content -match $Pattern
    Assert-True -Condition $found -Message $Message
}

function Count-Matches {
    param([string]$Content, [string]$Pattern)
    [regex]::Matches($Content, $Pattern).Count
}

Write-Host "==============================================" -ForegroundColor Cyan
Write-Host " run.ps1 Test Suite" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "Target: $RunPs1`n" -ForegroundColor DarkGray

# -----------------------------------------------------------------
# Test 1: File exists and is readable
# -----------------------------------------------------------------
Write-Host "[1] File existence" -ForegroundColor Yellow
Assert-True -Condition (Test-Path $RunPs1) -Message "run.ps1 exists at $RunPs1"

# -----------------------------------------------------------------
# Test 2: PowerShell syntax parse
# -----------------------------------------------------------------
Write-Host "`n[2] PowerShell syntax parse" -ForegroundColor Yellow
$errors = $null
$tokens = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile($RunPs1, [ref] $tokens, [ref] $errors)
Assert-True -Condition (-not $errors) -Message "No PowerShell parse errors"
if ($errors) {
    $errors | ForEach-Object { Write-Host "    Line $($_.Line):$($_.Column) - $($_.Message)" -ForegroundColor Red }
}

# -----------------------------------------------------------------
# Test 3: All menu items have valid, non-empty actions
# -----------------------------------------------------------------
Write-Host "`n[3] Menu item actions" -ForegroundColor Yellow
$content = Get-Content $RunPs1 -Raw

# Use single-quoted regex strings so PowerShell doesn't eat backslashes
$menuPattern = '"\d+"\s*=\s*@\{\s*Action\s*="([^"]+)"'
$menuMatches = [regex]::Matches($content, $menuPattern)
$menuItemCount = $menuMatches.Count
Assert-True -Condition ($menuItemCount -ge 15) -Message "Found $menuItemCount menu items (expect >= 15)"

# Extract all menu actions
$menuActions = @()
foreach ($m in $menuMatches) {
    $menuActions += $m.Groups[1].Value.ToLower()
}
$menuActions = @($menuActions | Select-Object -Unique)

# Check each numbered menu item has an Action
for ($i = 1; $i -le 25; $i++) {
    $pattern = '"' + $i + '"\s*=\s*@\{\s*Action\s*="([^"]+)"'
    $m = [regex]::Match($content, $pattern)
    if ($m.Success) {
        $action = $m.Groups[1].Value
        Assert-True -Condition ([string]::IsNullOrWhiteSpace($action) -eq $false) -Message "Menu [$i] has non-empty action '$action'"
    }
}

# -----------------------------------------------------------------
# Test 4: Every menu action target is handled by a switch case
# -----------------------------------------------------------------
Write-Host "`n[4] Switch case coverage for menu actions" -ForegroundColor Yellow

foreach ($action in $menuActions) {
    # A switch case either uses -in list: { $_ -in "action", ... } or single: "action" {
    $escaped = [regex]::Escape($action)
    $pattern = '-in\s*"' + $escaped + '"|"' + $escaped + '"\s*\}'
    $inSwitch = $content -match $pattern
    Assert-True -Condition $inSwitch -Message "Switch handles menu action '$action'"
}

# -----------------------------------------------------------------
# Test 5: Default case catches unknown actions
# -----------------------------------------------------------------
Write-Host "`n[5] Default case catches unknown actions" -ForegroundColor Yellow
Assert-Matches -Content $content -Pattern 'Default\s*\{' -Message "switch has a Default case"
Assert-Matches -Content $content -Pattern 'Unknown action' -Message "Default case reports unknown action"

# -----------------------------------------------------------------
# Test 6: Self-relaunch block present (file-change detection)
# -----------------------------------------------------------------
Write-Host "`n[6] Self-relaunch on file change" -ForegroundColor Yellow
Assert-Matches -Content $content -Pattern 'Self-relaunch on file change' -Message "Self-relaunch comment present"
Assert-Matches -Content $content -Pattern 'LastWriteTime' -Message "File last-write check present"
Assert-Matches -Content $content -Pattern 'Start-Process\s+powershell' -Message "Relaunch uses Start-Process powershell"
Assert-Matches -Content $content -Pattern '-File\s*.*\$scriptFile' -Message "Relaunch passes script file path"

# -----------------------------------------------------------------
# Test 7: Double-execution guard at resume prompt
# -----------------------------------------------------------------
Write-Host "`n[7] Resume prompt double-execution guard" -ForegroundColor Yellow
Assert-Matches -Content $content -Pattern '\$lastAction' -Message "lastAction variable declared"
Assert-Matches -Content $content -Pattern 'Skipping repeat of' -Message "Repeat-guard message present"

# -----------------------------------------------------------------
# Test 8: stop-all sweeps orphaned service processes
# -----------------------------------------------------------------
Write-Host "`n[8] stop-all orphan sweep" -ForegroundColor Yellow
Assert-Matches -Content $content -Pattern 'Sweeping orphaned service processes' -Message "Orphan sweep comment present"
Assert-Matches -Content $content -Pattern 'app\\.mcp' -Message "Sweep matches app.mcp processes"
Assert-Matches -Content $content -Pattern 'uvicorn' -Message "Sweep matches uvicorn processes"
Assert-Matches -Content $content -Pattern 'streamlit' -Message "Sweep matches streamlit processes"

# -----------------------------------------------------------------
# Test 9: All Start-Process powershell calls use -NoExit -ExecutionPolicy Bypass
# -----------------------------------------------------------------
Write-Host "`n[9] Start-Process safety" -ForegroundColor Yellow
$startProcCount = Count-Matches -Content $content -Pattern 'Start-Process\s+powershell'
Assert-True -Condition ($startProcCount -ge 1) -Message "Found $startProcCount Start-Process powershell calls"

# Check each one has -NoExit and -ExecutionPolicy Bypass
$noExitCount = Count-Matches -Content $content -Pattern 'Start-Process\s+powershell.*?-NoExit'
$bypassCount = Count-Matches -Content $content -Pattern '-ExecutionPolicy\s+.*?Bypass'
Assert-True -Condition ($noExitCount -eq $startProcCount) -Message "All $startProcCount Start-Process calls use -NoExit"
Assert-True -Condition ($bypassCount -eq $startProcCount) -Message "All $startProcCount Start-Process calls use -ExecutionPolicy Bypass"

# -----------------------------------------------------------------
# Test 10: ExtraArgs are quoted before joining (no raw string injection)
# -----------------------------------------------------------------
Write-Host "`n[10] ExtraArgs quoting safety" -ForegroundColor Yellow
Assert-Matches -Content $content -Pattern '\$extra\s*=\s*\(\$ExtraArgs\s*\|\s*ForEach-Object' -Message "ExtraArgs are quoted before joining"

# -----------------------------------------------------------------
# Summary
# -----------------------------------------------------------------
Write-Host "`n==============================================" -ForegroundColor Cyan
Write-Host " Results: $passed passed, $failed failed" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan

if ($failed -gt 0) {
    exit 1
} else {
    Write-Host "All tests passed.`n" -ForegroundColor Green
    exit 0
}
