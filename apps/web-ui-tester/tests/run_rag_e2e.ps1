param(
    [string]$RagDir = "d:\src\enterprise-rag-pgvector-rbac",
    [string]$TesterDir = (Split-Path -Parent $PSScriptRoot),
    [int]$Port = 8501,
    [int]$Workers = 1,
    [int]$HealthTimeoutSeconds = 30,
    [switch]$StopExisting
)

$ErrorActionPreference = "Stop"
if ($Workers -lt 1) { $Workers = 1 }
$ports = @($Port..($Port + $Workers - 1))

function Test-PortOpen([int]$CheckPort) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $client.BeginConnect("localhost", $CheckPort, $null, $null)
        if (-not $iar.AsyncWaitHandle.WaitOne(1000)) { return $false }
        $client.EndConnect($iar)
        return $true
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

function Get-PortOwnerPid([int]$CheckPort) {
    foreach ($line in (netstat -ano | Select-String ":$CheckPort\s")) {
        $tokens = -split $line.Line.Trim()
        if ($tokens.Count -ge 5 -and $tokens[1] -match ":$CheckPort$" -and $tokens[4] -match '^\d+$' -and $tokens[4] -ne '0') {
            return [int]$tokens[4]
        }
    }
    return $null
}

# 0. Refuse to run against pre-existing servers on any target port.
foreach ($p in $ports) {
    if (Test-PortOpen $p) {
        $ownerPid = Get-PortOwnerPid $p
        if ($StopExisting -and $ownerPid) {
            & taskkill /PID $ownerPid /T /F | Out-Null
            Start-Sleep -Seconds 2
            if (Test-PortOpen $p) {
                throw "Port $p is still in use after stopping PID $ownerPid."
            }
        } else {
            $ownerLabel = if ($ownerPid) { "by PID $ownerPid" } else { "by an unknown process" }
            throw "Port $p is already in use $ownerLabel (likely a Streamlit instance with REQUIRE_GOOGLE_AUTH not set to false). Stop it, pass -StopExisting, or rerun with a free -Port."
        }
    }
}

# 1. Start one Streamlit server per worker (Dev Simulator mode) to avoid single-process contention.
$env:REQUIRE_GOOGLE_AUTH = "false"
$servers = @()
$exitCode = 1
try {
    $streamlitExe = Join-Path $RagDir ".venv\Scripts\streamlit.exe"
    foreach ($p in $ports) {
        if (Test-Path $streamlitExe) {
            $proc = Start-Process -FilePath $streamlitExe `
                -ArgumentList "run", "streamlit_app.py", "--server.port", "$p", "--server.headless", "true" `
                -WorkingDirectory $RagDir -PassThru -WindowStyle Hidden
        } else {
            $proc = Start-Process -FilePath "uv" `
                -ArgumentList "run", "streamlit", "run", "streamlit_app.py", "--server.port", "$p", "--server.headless", "true" `
                -WorkingDirectory $RagDir -PassThru -WindowStyle Hidden
        }
        $servers += [pscustomobject]@{ Port = $p; Proc = $proc }
    }

    # 2. Wait until every Streamlit health endpoint returns 200
    $deadline = (Get-Date).AddSeconds($HealthTimeoutSeconds)
    $readyPorts = [System.Collections.Generic.HashSet[int]]::new()
    while ($readyPorts.Count -lt $ports.Count -and (Get-Date) -lt $deadline) {
        foreach ($s in $servers) {
            if ($readyPorts.Contains($s.Port)) { continue }
            if ($s.Proc.HasExited) {
                throw "Streamlit on port $($s.Port) exited early (exit code $($s.Proc.ExitCode))."
            }
            try {
                $resp = Invoke-WebRequest -Uri "http://localhost:$($s.Port)/_stcore/health" -UseBasicParsing -TimeoutSec 2
                if ($resp.StatusCode -eq 200) {
                    [void]$readyPorts.Add($s.Port)
                }
            } catch {
                # not ready yet
            }
        }
        if ($readyPorts.Count -lt $ports.Count) {
            Start-Sleep -Seconds 1
        }
    }
    if ($readyPorts.Count -lt $ports.Count) {
        $pending = ($ports | Where-Object { -not $readyPorts.Contains($_) }) -join ", "
        throw "Streamlit did not become healthy on port(s) $pending within ${HealthTimeoutSeconds}s."
    }

    # 3. Run unattended headless RAG UI specs and emit HTML + summary.json
    Set-Location $TesterDir
    $urls = @($ports | ForEach-Object { "http://localhost:$_" })
    $env:RAG_UI_URL = $urls[0]
    $env:RAG_UI_URLS = ($urls -join ",")
    $env:UITEST_HEADLESS = "true"
    $env:UITEST_SLOW_MO_MS = "0"
    $env:UITEST_PAUSE_SECONDS = "0"
    $uitestExe = Join-Path $TesterDir ".venv\Scripts\uitest.exe"
    $uitestArgs = @("run", "tests/specs", "-m", "rag and dev-auth", "--html", "artifacts/report.html")
    if ($Workers -gt 1) {
        $uitestArgs += @("--workers", "$Workers")
    }
    if (Test-Path $uitestExe) {
        & $uitestExe @uitestArgs
    } else {
        uv run uitest @uitestArgs
    }
    $exitCode = $LASTEXITCODE
} finally {
    # 4. Always stop every Streamlit process tree (uv -> streamlit -> python).
    foreach ($s in $servers) {
        if ($s.Proc) {
            & taskkill /PID $s.Proc.Id /T /F 2>$null | Out-Null
        }
    }
}

exit $exitCode
