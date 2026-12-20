<#
.SYNOPSIS
    Unattended daily runner for the Enterprise RAG UI E2E suite.

.DESCRIPTION
    Wraps tests\run_rag_e2e.ps1 for scheduled/agent execution:
      - uses a dedicated port (default 8511) so a manually running UI on 8501 is untouched
      - reuses -StopExisting to clear stale listeners left by a previous run
      - streams console output to a timestamped log under artifacts\daily
      - archives summary.json / report.html per run
      - prunes logs older than -LogRetentionDays
      - returns the pytest exit code (0 = all selected specs passed)

    Prerequisites (must be running/configured before the schedule fires):
      - PostgreSQL + pgvector container (docker compose up -d db) reachable by the RAG app
      - RAG app .env with embedding/LLM credentials
      - uv installed and dependencies synced at least once:
            uv sync
            uv run playwright install chromium
      - REQUIRE_GOOGLE_AUTH is forced to "false" by run_rag_e2e.ps1 (Dev Simulator mode)

.EXAMPLE
    pwsh -NoProfile -ExecutionPolicy Bypass -File .\tests\run_rag_e2e_daily.ps1 -Port 8511
#>
[CmdletBinding()]
param(
    [int]$Port = 8511,
    [string]$RagDir = "d:\src\enterprise-rag-pgvector-rbac",
    [string]$TesterDir = (Split-Path -Parent $PSScriptRoot),
    [int]$HealthTimeoutSeconds = 60,
    [int]$LogRetentionDays = 30,
    [switch]$SkipArchive
)

$ErrorActionPreference = "Stop"

$runner = Join-Path $PSScriptRoot "run_rag_e2e.ps1"
if (-not (Test-Path $runner)) {
    throw "E2E runner not found: $runner"
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$logDir = Join-Path $TesterDir "artifacts\daily"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$logPath = Join-Path $logDir "rag-e2e-$stamp.log"

# Playwright creates temp artifact dirs under TEMP/TMP. Scheduled/agent sessions
# may not be able to write to C:\WINDOWS\TEMP, so point temp at the workspace.
$tmpDir = Join-Path $TesterDir "artifacts\tmp"
New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null
$env:TEMP = $tmpDir
$env:TMP = $tmpDir

Write-Host "RAG UI E2E daily run: $stamp (port $Port)" -ForegroundColor Cyan
Write-Host "Log: $logPath" -ForegroundColor DarkGray

$exitCode = 1
try {
    & pwsh -NoProfile -ExecutionPolicy Bypass -File $runner `
        -Port $Port `
        -RagDir $RagDir `
        -TesterDir $TesterDir `
        -HealthTimeoutSeconds $HealthTimeoutSeconds `
        -StopExisting 2>&1 | Tee-Object -FilePath $logPath
    $exitCode = $LASTEXITCODE
} catch {
    $_ | Out-String | Tee-Object -FilePath $logPath -Append
    $exitCode = 1
} finally {
    $artifacts = Join-Path $TesterDir "artifacts"
    if (-not $SkipArchive) {
        foreach ($name in @("summary.json", "report.html")) {
            $src = Join-Path $artifacts $name
            if (Test-Path $src) {
                $destName = "{0}_{1}" -f [System.IO.Path]::GetFileNameWithoutExtension($name), $stamp
                $extension = [System.IO.Path]::GetExtension($name)
                Copy-Item -Path $src -Destination (Join-Path $logDir "$destName$extension") -Force
            }
        }
    }

    if ($LogRetentionDays -gt 0) {
        $cutoff = (Get-Date).AddDays(-$LogRetentionDays)
        Get-ChildItem -Path $logDir -File -ErrorAction SilentlyContinue |
            Where-Object { $_.LastWriteTime -lt $cutoff } |
            Remove-Item -Force -ErrorAction SilentlyContinue
        Get-ChildItem -Path $tmpDir -Force -ErrorAction SilentlyContinue |
            Where-Object { $_.LastWriteTime -lt $cutoff } |
            Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    }

    $finishColor = "Green"
    if ($exitCode -ne 0) { $finishColor = "Red" }
    Write-Host ("RAG UI E2E daily run finished with exit code {0}." -f $exitCode) -ForegroundColor $finishColor
}

exit $exitCode
