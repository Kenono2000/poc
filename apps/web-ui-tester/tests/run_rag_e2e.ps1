param(
    [string]$RagDir = "d:\src\enterprise-rag-pgvector-rbac",
    [string]$TesterDir = (Split-Path -Parent $PSScriptRoot),
    [int]$Port = 8501,
    [int]$HealthTimeoutSeconds = 30
)

$ErrorActionPreference = "Stop"

# 1. Start Streamlit in the background (Dev Simulator mode)
$env:REQUIRE_GOOGLE_AUTH = "false"
$server = Start-Process -FilePath "uv" `
    -ArgumentList "run", "streamlit", "run", "streamlit_app.py", "--server.port", "$Port", "--server.headless", "true" `
    -WorkingDirectory $RagDir -PassThru -WindowStyle Hidden

$exitCode = 1
try {
    # 2. Wait until Streamlit health endpoint returns 200
    $ready = $false
    for ($i = 0; $i -lt $HealthTimeoutSeconds; $i++) {
        try {
            $resp = Invoke-WebRequest -Uri "http://localhost:$Port/_stcore/health" -UseBasicParsing -TimeoutSec 2
            if ($resp.StatusCode -eq 200) {
                $ready = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 1
        }
    }
    if (-not $ready) {
        throw "Streamlit did not become healthy on port $Port within ${HealthTimeoutSeconds}s."
    }

    # 3. Run unattended headless RAG UI specs and emit HTML + summary.json
    Set-Location $TesterDir
    $env:RAG_UI_URL = "http://localhost:$Port"
    $env:UITEST_HEADLESS = "true"
    $env:UITEST_SLOW_MO_MS = "0"
    $env:UITEST_PAUSE_SECONDS = "0"
    uv run uitest run tests/specs -m "rag and dev-auth" --html artifacts/report.html
    $exitCode = $LASTEXITCODE
} finally {
    # 4. Always stop Streamlit server process
    if ($server -and -not $server.HasExited) {
        Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
    }
}

exit $exitCode
