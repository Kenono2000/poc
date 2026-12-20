param(
    [string]$RagDir = "d:\src\enterprise-rag-pgvector-rbac",
    [string]$TesterDir = (Split-Path -Parent $PSScriptRoot),
    [int]$Port = 8501,
    [int]$HealthTimeoutSeconds = 30,
    [switch]$StopExisting
)

$ErrorActionPreference = "Stop"

function Test-PortOpen([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $client.BeginConnect("localhost", $Port, $null, $null)
        if (-not $iar.AsyncWaitHandle.WaitOne(1000)) { return $false }
        $client.EndConnect($iar)
        return $true
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

function Get-PortOwnerPid([int]$Port) {
    foreach ($line in (netstat -ano | Select-String ":$Port\s")) {
        $tokens = -split $line.Line.Trim()
        if ($tokens.Count -ge 5 -and $tokens[1] -match ":$Port$" -and $tokens[4] -match '^\d+$' -and $tokens[4] -ne '0') {
            return [int]$tokens[4]
        }
    }
    return $null
}

# 0. Refuse to run against a pre-existing server on the target port.
#    The health check only proves *something* is serving; an older Streamlit
#    started with REQUIRE_GOOGLE_AUTH=true would show the OAuth gate instead of
#    the Dev Simulator and produce misleading test failures.
if (Test-PortOpen $Port) {
    $ownerPid = Get-PortOwnerPid $Port
    if ($StopExisting -and $ownerPid) {
        & taskkill /PID $ownerPid /T /F | Out-Null
        Start-Sleep -Seconds 2
        if (Test-PortOpen $Port) {
            throw "Port $Port is still in use after stopping PID $ownerPid."
        }
    } else {
        $ownerLabel = if ($ownerPid) { "by PID $ownerPid" } else { "by an unknown process" }
        throw "Port $Port is already in use $ownerLabel (likely a Streamlit instance with REQUIRE_GOOGLE_AUTH not set to false). Stop it, pass -StopExisting, or rerun with a free -Port."
    }
}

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
        if ($server.HasExited) {
            throw "Streamlit exited early (exit code $($server.ExitCode)). Check that port $Port is free and the app starts cleanly."
        }
        try {
            $resp = Invoke-WebRequest -Uri "http://localhost:$Port/_stcore/health" -UseBasicParsing -TimeoutSec 2
            if ($resp.StatusCode -eq 200) {
                $ready = $true
                break
            }
        } catch {
            # not ready yet
        }
        Start-Sleep -Seconds 1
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
    # 4. Always stop the whole Streamlit process tree (uv -> streamlit -> python).
    #    Killing only $server.Id leaves orphaned streamlit children listening on $Port.
    if ($server) {
        & taskkill /PID $server.Id /T /F 2>$null | Out-Null
    }
}

exit $exitCode
