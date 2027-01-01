<#
.SYNOPSIS
    Central Workspace Orchestrator for c:\src
.DESCRIPTION
    Unified management, service orchestration, testing, cleanup, and status reporting
    across workspace projects:
      - Enterprise RAG Stack (FastAPI, Streamlit UI, FastMCP, Pytest, Docker DB/Jaeger)
      - Abyssium Studio (Vite React dev, build, lint)
      - Ollama Local AI (deepseek-r1:8b)
      - Workspace Health & Port Monitor
      - Safe Multi-Project Clean & Environment Setup
.EXAMPLE
    .\poc\run.ps1                 # Interactive menu mode (enter option number)
    .\poc\run.ps1 status          # Overview of git, venv, docker, and active ports
    .\poc\run.ps1 api             # Run FastAPI backend (:8000)
    .\poc\run.ps1 ui              # Run Streamlit UI (:8501)
    .\poc\run.ps1 mcp             # Run FastMCP Gateway
    .\poc\run.ps1 mcp-ui          # Run FastMCP Inspector / Evaluate UI (Local Testing)
    .\poc\run.ps1 mcp-eval-ui     # Run FastMCP Evaluate UI (interactive tool evaluation)
    .\poc\run.ps1 ingest          # Run document ingestion pipeline
    .\poc\run.ps1 studio          # Launch Abyssium Studio Vite dev server (:5173)
    .\poc\run.ps1 build           # Build Abyssium Studio production bundle
    .\poc\run.ps1 lint            # Run Abyssium Studio ESLint validation
    .\poc\run.ps1 ollama          # Run local Ollama AI session (deepseek-r1:8b)
    .\poc\run.ps1 clean           # Safely prune node_modules & pycache to clean c:\src and d:\src (excludes .venv)
    .\poc\run.ps1 ports           # Find and list all active listening ports and processes
    .\poc\run.ps1 start-all       # Auto-start API, Web App, MCP UI & Abyssium Studio
    .\poc\run.ps1 stop-all        # Stop all background jobs & shut down active ports
    .\poc\run.ps1 open-urls       # Open all active web dashboards in browser
    .\poc\run.ps1 healthz         # Run end-to-end automated health checks across services
    .\poc\run.ps1 status          # Overview of git, venv, docker, and active ports
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Position = 0)]
    [string]$Action = "",

    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$ExtraArgs
)

# Self-relaunch on file change: if run.ps1 was modified after this session started,
# start a fresh copy and exit so you always run the latest version. Tracks the last
# write time acted upon so a relaunch does not loop on an already-relaunched version.
# Opt-in: set $env:DSH_RunPs1_AutoRelaunch = 'true' to enable. Disabled by default to
# prevent infinite relaunch loops when editors or build tools re-save the file.
$scriptFile = $PSCommandPath
if (-not $scriptFile) { $scriptFile = Join-Path $PSScriptRoot "run.ps1" }
if (-not $global:DSH_RunPs1_StartTime) { $global:DSH_RunPs1_StartTime = [DateTime]::Now }
$relaunchEnabled = [string]::IsNullOrWhiteSpace($env:DSH_RunPs1_AutoRelaunch) -ne $true -and $env:DSH_RunPs1_AutoRelaunch -eq 'true'
if ($relaunchEnabled -and (Test-Path $scriptFile -PathType Leaf)) {
    try {
        $lastWrite = (Get-Item $scriptFile).LastWriteTime
    } catch {
        $lastWrite = [DateTime]::MinValue
    }
    $lastActedWrite = if ($global:DSH_RunPs1_LastActedWrite) { $global:DSH_RunPs1_LastActedWrite } else { [DateTime]::MinValue }
    if ($lastWrite -gt $global:DSH_RunPs1_StartTime -and $lastWrite -gt $lastActedWrite) {
        $global:DSH_RunPs1_LastActedWrite = $lastWrite
        Write-Host "run.ps1 was updated. Relaunching with latest version..." -ForegroundColor Yellow
        $psExe = if ($PSVersionTable.PSEdition -eq 'Core') { 'pwsh' } else { 'powershell' }
        Start-Process $psExe -WindowStyle Hidden -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", $scriptFile -WorkingDirectory $PSScriptRoot
        exit
    }
}

# Workspace resolution (run.ps1 is located in <WorkspaceRoot>\poc)
$ScriptDir = $PSScriptRoot
if (-not $ScriptDir) { $ScriptDir = Get-Location }
$WorkspaceRoot = Split-Path -Parent $ScriptDir

# Fallback: if executed from within another subfolder or directly
if (-not (Test-Path (Join-Path $WorkspaceRoot "enterprise-rag-pgvector-rbac"))) {
    if (Test-Path (Join-Path $ScriptDir "enterprise-rag-pgvector-rbac")) {
        $WorkspaceRoot = $ScriptDir
    } elseif (Test-Path "c:\src\enterprise-rag-pgvector-rbac") {
        $WorkspaceRoot = "c:\src"
    }
}

# Python venv detection - prefer the enterprise-rag project venv, then workspace root .venv, then poc\.venv fallback
$ProjectVenvPython = Join-Path $WorkspaceRoot "enterprise-rag-pgvector-rbac\.venv\Scripts\python.exe"
$WorkspaceVenvPython = Join-Path $WorkspaceRoot ".venv\Scripts\python.exe"
$LocalVenvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (Test-Path $ProjectVenvPython) {
    $VenvPython = $ProjectVenvPython
} elseif (Test-Path $WorkspaceVenvPython) {
    $VenvPython = $WorkspaceVenvPython
} elseif (Test-Path $LocalVenvPython) {
    $VenvPython = $LocalVenvPython
}

# Derive venv-relative paths from the resolved venv directory
$VenvDir = Split-Path -Parent $VenvPython
$VenvFastMcp = Join-Path $VenvDir "fastmcp.exe"
$VenvMcp = Join-Path $VenvDir "mcp.exe"
$VenvActivate = Join-Path $VenvDir "Activate.ps1"

# Verify the venv python is executable; fall back to system python if not.
if (Test-Path $VenvPython) {
    $pyCheck = & $VenvPython --version 2>$null
    if (-not $pyCheck) {
        Write-Host "[WARN] Venv python at $VenvPython is not executable; falling back to system python." -ForegroundColor Yellow
        $VenvPython = ""
        $VenvDir = ""
        $VenvFastMcp = ""
        $VenvMcp = ""
        $VenvActivate = ""
    }
}
$PythonCmd = if ($VenvPython -and (Test-Path $VenvPython)) { $VenvPython } else { "python" }

# Explicitly activate the enterprise-rag venv so any auto-activated venv (e.g. poc\.venv)
# is overridden. This ensures streamlit, fastapi, langgraph etc. resolve from the
# correct .venv regardless of the current working directory.
if (Test-Path $VenvActivate) {
    & $VenvActivate | Out-Null
    $env:VIRTUAL_ENV = $VenvDir
}

# Recognized services dictionary with descriptive labels
$GlobalKnownServices = @{
    80    = "HTTP Web Server"
    443   = "HTTPS Web Server"
    3000  = "Dev Server / React / Next.js"
    3210  = "LobeChat / AI Web UI"
    4317  = "Jaeger OTLP gRPC"
    4318  = "Jaeger OTLP HTTP"
    5173  = "Abyssium Studio (Vite)"
    5190  = "Suntiq Web Admin (Vite)"
    5432  = "PostgreSQL (pgvector)"
    6274  = "FastMCP Inspector"
    6379  = "Redis Server"
    6790  = "Convex Backend Service"
    8000  = "FastAPI Gateway (enterprise-rag)"
    8001  = "FastMCP Gateway (enterprise-rag)"
    8080  = "HTTP Alternative / Proxy"
    8501  = "Streamlit UI (enterprise-rag)"
    8765  = "SkillGuard Web Dashboard (poc)"
    9090  = "Prometheus Server"
    11434 = "Ollama Local AI Server"
    16686 = "Jaeger Tracing UI"
}

# Processes to always skip from active inspection/shutdown
$GlobalSkipProcesses = @("system", "onedrive", "antigravity", "com.docker.backend", "wslrelay", "vpnkit", "docker", "dockerd", "docker-proxy")

# -----------------------------------------------------------------
# Background service registry: tracks jobs launched by this orchestrator
# so they can be queried, waited on, and stopped reliably.
# -----------------------------------------------------------------
$script:DSH_ServiceRegistry = @{}   # key = service name, value = PSCustomObject with Job, Port, Name, StartTime

function Register-BackgroundService {
    param(
        [string]$Name,
        [System.Management.Automation.Job]$Job = $null,
        [System.Diagnostics.Process]$Process = $null,
        [int]$Port = 0
    )
    $script:DSH_ServiceRegistry[$Name] = [PSCustomObject]@{
        Name      = $Name
        Job       = $Job
        Process   = $Process
        Port      = $Port
        StartTime = [DateTime]::Now
        Status    = "Running"
    }
}

function Start-ServiceConsole {
    param(
        [Parameter(Mandatory = $true)][string]$Title,
        [Parameter(Mandatory = $true)][string]$WorkingDirectory,
        [Parameter(Mandatory = $true)][string]$Command
    )
    $psExe = if ($PSVersionTable.PSEdition -eq 'Core') { 'pwsh' } else { 'powershell' }
    $safeTitle = $Title -replace "'", "''"
    $safeDir = $WorkingDirectory -replace "'", "''"
    $wrappedCmd = "`$Host.UI.RawUI.WindowTitle = '$safeTitle'; Set-Location '$safeDir'; $Command"
    return Start-Process $psExe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $wrappedCmd -WorkingDirectory $WorkingDirectory -PassThru
}

function Stop-ProcessTree {
    param(
        [Parameter(Mandatory = $true)][int]$ProcessId,
        [int]$TimeoutMs = 3000
    )
    if ($ProcessId -le 0) { return $true }
    try {
        cmd /c "taskkill /F /T /PID $ProcessId" 2>$null | Out-Null
    } catch {}
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    while ($sw.ElapsedMilliseconds -lt $TimeoutMs) {
        if (-not (Get-Process -Id $ProcessId -ErrorAction SilentlyContinue)) { return $true }
        Start-Sleep -Milliseconds 150
    }
    try {
        Stop-Process -Id $ProcessId -Force -ErrorAction Stop
    } catch {}
    return (-not (Get-Process -Id $ProcessId -ErrorAction SilentlyContinue))
}

function Get-BackgroundServiceStatus {
    param([string]$Name)
    if (-not $script:DSH_ServiceRegistry.ContainsKey($Name)) { return $null }
    $svc = $script:DSH_ServiceRegistry[$Name]
    if ($svc.Job -and $svc.Job.State -ne 'Running') {
        $svc.Status = $svc.Job.State.ToString()
    }
    return $svc
}

function Wait-PortListening {
    param(
        [int]$Port,
        [int]$TimeoutSec = 15,
        [string]$Hostname = '127.0.0.1'
    )
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    while ($sw.Elapsed.TotalSeconds -lt $TimeoutSec) {
        try {
            $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
            if ($conn) { return $true }
        } catch {}
        try {
            if ((Test-NetConnection -ComputerName $Hostname -Port $Port -WarningAction SilentlyContinue -InformationLevel Quiet).TcpTestSucceeded) { return $true }
        } catch {}
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Mask-Secret {
    param([string]$Secret)
    if ([string]::IsNullOrEmpty($Secret)) { return '' }
    if ($Secret.Length -le 4) { return '*' * $Secret.Length }
    $visible = 2
    return ('*' * ($Secret.Length - $visible)) + $Secret.Substring($Secret.Length - $visible)
}

function Get-ActiveLabeled4DigitPorts {
    $portMap = @{}

    # Strategy 1: PowerShell Get-NetTCPConnection (inspects State 2 [Listen] and State 0 [Bound/Listen])
    try {
        $tcpConns = Get-NetTCPConnection -ErrorAction SilentlyContinue
        if ($tcpConns) {
            foreach ($conn in $tcpConns) {
                $p = [int]$conn.LocalPort
                $stateVal = [int]$conn.State
                $procId = [int]$conn.OwningProcess
                $rPort = [int]$conn.RemotePort
                $rAddr = "$($conn.RemoteAddress)".Trim()

                $isListener = ($stateVal -eq 2) -or ($stateVal -eq 0 -and $rPort -eq 0 -and ($rAddr -in '0.0.0.0', '::', ''))
                if ($isListener -and $p -ge 1000 -and $p -le 9999) {
                    if ($GlobalKnownServices.ContainsKey($p)) {
                        if (-not $portMap.ContainsKey($p)) {
                            $portMap[$p] = [PSCustomObject]@{
                                Port        = $p
                                ServiceDesc = $GlobalKnownServices[$p]
                                Addresses   = [System.Collections.Generic.HashSet[string]]::new()
                                PIDs        = [System.Collections.Generic.HashSet[int]]::new()
                            }
                        }
                        $ip = "$($conn.LocalAddress)".Trim()
                        if ($ip) { $null = $portMap[$p].Addresses.Add($ip) }
                        if ($procId -gt 0) { $null = $portMap[$p].PIDs.Add($procId) }
                    }
                }
            }
        }
    } catch {
        # Fallback handled below
    }

    # Strategy 2: netstat -ano fallback / supplement
    try {
        $netstatLines = cmd /c "netstat -ano" 2>$null
        foreach ($line in $netstatLines) {
            $str = $line.Trim()
            if ($str -match '^\s*TCP\s+(\S+):(\d+)\s+\S+\s+LISTENING\s+(\d+)\s*$') {
                $ip = $matches[1]
                $p = [int]$matches[2]
                $procId = [int]$matches[3]

                if ($p -ge 1000 -and $p -le 9999 -and $GlobalKnownServices.ContainsKey($p)) {
                    if (-not $portMap.ContainsKey($p)) {
                        $portMap[$p] = [PSCustomObject]@{
                            Port        = $p
                            ServiceDesc = $GlobalKnownServices[$p]
                            Addresses   = [System.Collections.Generic.HashSet[string]]::new()
                            PIDs        = [System.Collections.Generic.HashSet[int]]::new()
                        }
                    }
                    if ($ip) { $null = $portMap[$p].Addresses.Add($ip) }
                    if ($procId -gt 0) { $null = $portMap[$p].PIDs.Add($procId) }
                }
            }
        }
    } catch {
        # Ignore netstat errors
    }

    # Filter out entries where all processes match skipped processes ('system', 'onedrive', 'antigravity', 'com.docker.backend')
    $filteredMap = @{}
    $sorted = @($portMap.Keys | Sort-Object)
    foreach ($p in $sorted) {
        $info = $portMap[$p]

        $pidList = @($info.PIDs)
        $procNames = @()
        $allResolved = $true
        foreach ($procId in $pidList) {
            try {
                $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
                if ($proc -and $proc.Name) {
                    if ($procNames -notcontains $proc.Name) { $procNames += $proc.Name }
                } else {
                    $allResolved = $false
                }
            } catch {
                $allResolved = $false
                # Ignore
            }
        }
        # If there are PIDs but none could be resolved, still include the port (mark Unknown)
        # rather than dropping it inconsistently.

        $shouldSkip = $false
        if ($procNames.Count -gt 0) {
            $matchedSkips = @($procNames | Where-Object {
                $name = $_.ToLower()
                $GlobalSkipProcesses | Where-Object { $name -like "*$_*" }
            })
            # Only skip when every resolved process name matches a skip pattern AND we resolved
            # all PIDs. Unresolvable PIDs are kept so we don't hide a listener we can't identify.
            if ($matchedSkips.Count -eq $procNames.Count -and $allResolved) {
                $shouldSkip = $true
            }
        }
        if (-not $shouldSkip) {
            $info | Add-Member -MemberType NoteProperty -Name "ProcessNames" -Value $procNames -Force
            $filteredMap[$p] = $info
        }
    }

    return $filteredMap
}

# Menu definition mapping numbers to actions and descriptions
$MenuItems = [ordered]@{
    "1"  = @{ Action = "start-all";        Category = "Main";        Desc = "Auto-start API, Web App, MCP UI & Abyssium Studio" }
    "2"  = @{ Action = "stop-all";         Category = "Main";        Desc = "Stop Background Jobs & Shut Down Active Ports" }
    "3"  = @{ Action = "studio";           Category = "Main";        Desc = "Start Vite Dev Server (:5173)" }
    "4"  = @{ Action = "ui";               Category = "Main";        Desc = "Start Streamlit UI (streamlit on :8501)" }
    "5"  = @{ Action = "api";              Category = "Main";        Desc = "Start FastAPI Backend (uvicorn on :8000)" }
    "6"  = @{ Action = "mcp-ui";           Category = "Main";        Desc = "Start FastMCP Inspector / Evaluate UI (Local Testing)" }
    "7"  = @{ Action = "mcp";              Category = "Main";        Desc = "Start FastMCP Gateway (python -m app.mcp --transport http --host 127.0.0.1 --port 8001)" }
    "8"  = @{ Action = "ports";            Category = "Main";        Desc = "Find and Display Active Labeled 4-Digit Ports" }
    "9"  = @{ Action = "status";           Category = "Main";        Desc = "Workspace Status, Ports, Git & Container Overview" }
    "10" = @{ Action = "gcp-auth";         Category = "Main";        Desc = "Get GCP OAuth Access & Refresh Token (gcp_auth_token.py)" }
    "11" = @{ Action = "setup-venv";       Category = "Maintenance"; Desc = "Install Python dependencies into enterprise-rag .venv" }

    "12" = @{ Action = "open-urls";        Category = "Maintenance"; Desc = "Open Active Web Dashboards in Browser" }
    "13" = @{ Action = "healthz";          Category = "Maintenance"; Desc = "Run Automated Health Check on Running Services" }
    "14" = @{ Action = "skillguard-scan";  Category = "Maintenance"; Desc = "Scan Discovered Global & Project Skills" }
    "15" = @{ Action = "skillguard-check"; Category = "Maintenance"; Desc = "Check Skill Conflicts & Predict Problems" }
    "16" = @{ Action = "skillguard-ui";    Category = "Maintenance"; Desc = "Launch SkillGuard Web Dashboard (:8765)" }
    "17" = @{ Action = "ingest";           Category = "Maintenance"; Desc = "Run Document Ingestion Pipeline" }
    "18" = @{ Action = "clean";            Category = "Maintenance"; Desc = "Safely Prune node_modules & pycache to clean c:\src and d:\src" }
    "19" = @{ Action = "credits";          Category = "Maintenance"; Desc = "Check API Credit Balances for OpenAI, Gemini & OpenRouter" }
    "20" = @{ Action = "clear";            Category = "Maintenance"; Desc = "Reset / Clear Console Screen" }
}

function Show-Header {
    param([string]$Title, [string]$Color = "Cyan")
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor $Color
    Write-Host "  $Title" -ForegroundColor $Color
    Write-Host "============================================================" -ForegroundColor $Color
}

function Show-InteractiveMenu {
    Show-Header "Workspace Orchestrator - Interactive Menu" "Cyan"
    Write-Host "Select an option by entering its number, or type the command name directly.`n" -ForegroundColor DarkGray

    $lastCat = ""
    foreach ($entry in $MenuItems.GetEnumerator()) {
        $key = $entry.Key
        $item = $entry.Value
        if ($item.Category -ne $lastCat) {
            if ($lastCat -ne "") { Write-Host "" }
            Write-Host "$($item.Category)" -ForegroundColor Yellow
            $lastCat = $item.Category
        }
        $numStr = "[$($key.PadLeft(2))]".PadRight(6)
        $actionStr = "$($item.Action)".PadRight(17)
        Write-Host "  $numStr" -ForegroundColor Cyan -NoNewline
        Write-Host " $actionStr" -ForegroundColor DarkCyan -NoNewline
        Write-Host " : $($item.Desc)" -ForegroundColor White
    }
    Write-Host "`n  [ 0]   quit              : Exit menu`n" -ForegroundColor DarkGray
}

function Show-Help {
    Show-Header "Workspace Orchestrator - Available Commands" "Cyan"
    Write-Host "Usage: .\poc\run.ps1 [command] [extra arguments]" -ForegroundColor Yellow
    Write-Host "       .\poc\run.ps1 (without arguments launches interactive numbered menu)`n" -ForegroundColor DarkGray

    Write-Host "Quick Start:" -ForegroundColor Green
    Write-Host "  start-all, all     Auto-start FastAPI API, FastMCP Gateway, Streamlit Web App, FastMCP Inspector UI & Abyssium Studio (background jobs)"
    Write-Host "  stop-all, kill-all Stop all background jobs and shut down active labeled workspace ports"
    Write-Host "  open-urls, urls    Open all active workspace dashboards in default web browser"

    Write-Host "`nWorkspace Diagnostics & Health:" -ForegroundColor Green
    Write-Host "  status, st         Show git status, active listening ports, venv, and containers"
    Write-Host "  ports, active-ports Find and list active labeled 4-digit ports with process details"
    Write-Host "  healthz, health    Run automated HTTP health checks across running web services"

    Write-Host "`nEnterprise RAG Stack (enterprise-rag-pgvector-rbac):" -ForegroundColor Green
    Write-Host "  api, rag-api       Start FastAPI backend (uvicorn app.main:app on :8000)"
    Write-Host "  ui, streamlit      Start Streamlit UI (streamlit run streamlit_app.py on :8501)"
    Write-Host "  mcp, rag-mcp       Start FastMCP Gateway (python -m app.mcp --transport http --host 127.0.0.1 --port 8001)"
    Write-Host "  mcp-ui, inspector  Start FastMCP Inspector / Evaluate UI (local web testing)"
    Write-Host "  mcp-eval-ui        Start FastMCP Evaluate UI (alias for mcp-ui)"
    Write-Host "  ingest, rag-ingest Run data ingestion pipeline (python scripts/ingest.py)"

    Write-Host "`nAbyssium Studio (abyssium-studio):" -ForegroundColor Green
    Write-Host "  studio, web        Start Vite dev server (npm run dev on :5173)"
    Write-Host "  build              Build production bundle (npm run build)"
    Write-Host "  lint               Run ESLint validation (npm run lint)"

    Write-Host "`nOllama & AI Runtime:" -ForegroundColor Green
    Write-Host "  ollama             Run local DeepSeek model (deepseek-r1:8b --verbose)"

    Write-Host "`nWorkspace Maintenance:" -ForegroundColor Green
    Write-Host "  setup-venv         Install Python dependencies into enterprise-rag .venv"
    Write-Host "  clean              Safely prune node_modules & pycache to clean c:\src and d:\src (excludes .venv)"
    Write-Host "  credits            Check API credit balances for OpenAI, Gemini, and OpenRouter"
    Write-Host "  c, clear, cls, reset Reset / clear the console screen"
}

function Start-MenuLoop {
    $lastAction = $null
    $first = $true
    while ($true) {
        if ($first) { Show-InteractiveMenu }
        $first = $false
        try {
            $selection = Read-Host "Enter option number [0-$($MenuItems.Count), or 'q' to quit]"
        } catch {
            break
        }
        if ($null -eq $selection) { break }
        $selection = $selection.Trim()
        if ([string]::IsNullOrWhiteSpace($selection)) { continue }

        if ($selection -in "0", "q", "quit", "exit") {
            Write-Host "`nExiting Workspace Orchestrator. Goodbye!" -ForegroundColor Cyan
            break
        }

        $chosenAction = $null
        if ($MenuItems.Contains($selection)) {
            $chosenAction = $MenuItems[$selection].Action
        } else {
            # Check if user entered action name or alias directly
            $chosenAction = $selection
        }

        $lastAction = $chosenAction
        Invoke-WorkspaceAction -TargetAction $chosenAction -Arguments @()
        if ($chosenAction -in "c", "clear", "cls", "reset") { continue }

        # Visual separator so the return-to-menu prompt stays clearly visible
        # even after a long report (e.g. status, healthz, credits, ports) that
        # fills the screen. Pressing Enter re-displays the prompt.
        Write-Host "`n------------------------------------------------------------" -ForegroundColor DarkGray
        try {
            $resume = Read-Host "Press [Enter] to continue (or 'q' to quit)"
        } catch {
            break
        }
        $resume = $resume.Trim()
        if ($resume.ToLower() -in "q", "quit", "exit") {
            Write-Host "`nExiting Workspace Orchestrator. Goodbye!" -ForegroundColor Cyan
            break
        }
        # If the user typed a new option/command directly at the resume prompt, run it.
        if (-not [string]::IsNullOrWhiteSpace($resume)) {
            if ($MenuItems.Contains($resume)) {
                $chosenAction = $MenuItems[$resume].Action
            } else {
                $chosenAction = $resume
                if ($chosenAction -eq $lastAction) {
                    Write-Host "Skipping repeat of '$chosenAction' (just ran). Press [Enter] to continue." -ForegroundColor DarkGray
                    continue
                }
            }
            $lastAction = $chosenAction
            Invoke-WorkspaceAction -TargetAction $chosenAction -Arguments @()
        }
    }
}

function Invoke-WorkspaceAction {
    param(
        [Parameter(Mandatory = $true)]
        [string]$TargetAction,

        [string[]]$Arguments = @()
    )

    if ($MenuItems.Contains($TargetAction)) {
        $TargetAction = $MenuItems[$TargetAction].Action
    }

    if ($TargetAction -in "0", "q", "quit", "exit") {
        Write-Host "Exiting Workspace Orchestrator." -ForegroundColor Cyan
        return
    }

    # Normalize composite actions (e.g. 'mcp evaluate ui', 'mcp eval ui', 'mcp ui')
    if ($TargetAction.ToLower() -in "mcp", "rag-mcp" -and $Arguments) {
        $joined = ($Arguments -join " ").ToLower().Trim()
        if ($joined -in "evaluate ui", "eval ui", "evaluate", "eval", "ui", "inspector") {
            $TargetAction = "mcp-ui"
            $Arguments = @()
        }
    }

    $ExtraArgs = $Arguments

    switch ($TargetAction.ToLower()) {
    # -------------------------------------------------------------
    # Workspace Status & Diagnostics
    # -------------------------------------------------------------
    { $_ -in "status", "st" } {
        Show-Header "Workspace Status & Environment Health" "Cyan"
        Write-Host "Workspace Root : $WorkspaceRoot" -ForegroundColor DarkGray
        Write-Host "Timestamp      : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor DarkGray

        # 1. Projects & Git Status
        Write-Host "`n[Projects & Repositories]" -ForegroundColor Yellow
        $Projects = @("enterprise-rag-pgvector-rbac", "abyssium-studio", "suntiq-product", "poc", "quality-gate")
        foreach ($proj in $Projects) {
            $projPath = Join-Path $WorkspaceRoot $proj
            if (Test-Path $projPath) {
                $isGit = Test-Path (Join-Path $projPath ".git")
                if ($isGit) {
                    $branch = (git -C $projPath branch --show-current 2>$null)
                    if (-not $branch) { $branch = "(detached)" }
                    $dirty = (git -C $projPath status --porcelain 2>$null)
                    $statusText = if ($dirty) { "[modified]" } else { "[clean]" }
                    $statusColor = if ($dirty) { "Yellow" } else { "Green" }
                    Write-Host "  * " -NoNewline
                    Write-Host "$($proj.PadRight(32))" -ForegroundColor White -NoNewline
                    Write-Host "git: ($branch) " -ForegroundColor Cyan -NoNewline
                    Write-Host $statusText -ForegroundColor $statusColor
                } else {
                    Write-Host "  * " -NoNewline
                    Write-Host "$($proj.PadRight(32))" -ForegroundColor White -NoNewline
                    Write-Host "(no git)" -ForegroundColor DarkGray
                }
            }
        }

        # 2. Runtimes
        Write-Host "`n[Runtimes]" -ForegroundColor Yellow
        if (Test-Path $VenvPython) {
            $pyVer = & $VenvPython --version 2>&1
            Write-Host "  * Python (.venv)               : " -NoNewline
            Write-Host "$pyVer ($VenvPython)" -ForegroundColor Green
        } else {
            Write-Host "  * Python (.venv)               : " -NoNewline
            Write-Host "NOT FOUND at $VenvPython" -ForegroundColor Red
        }

        $nodeVer = (node --version 2>$null)
        if ($nodeVer) {
            Write-Host "  * Node.js                      : " -NoNewline
            Write-Host "$nodeVer" -ForegroundColor Green
        } else {
            Write-Host "  * Node.js                      : " -NoNewline
            Write-Host "NOT FOUND" -ForegroundColor DarkGray
        }

        # 3. Active Ports
        Write-Host "`n[Services & Port Listeners]" -ForegroundColor Yellow
        $ListeningPorts = @()
        try {
            $rawConns = Get-NetTCPConnection -ErrorAction SilentlyContinue
            if ($rawConns) {
                $ListeningPorts = @($rawConns | Where-Object {
                    $s = [int]$_.State
                    $rp = [int]$_.RemotePort
                    $ra = "$($_.RemoteAddress)".Trim()
                    ($s -eq 2) -or ($s -eq 0 -and $rp -eq 0 -and ($ra -in '0.0.0.0', '::', ''))
                } | Select-Object -ExpandProperty LocalPort -Unique)
            }
        } catch {
            # Fallback
        }
        if ($ListeningPorts.Count -eq 0) {
            try {
                $netLines = cmd /c "netstat -ano" 2>$null
                foreach ($nl in $netLines) {
                    if ($nl -match '^\s*TCP\s+\S+:(\d+)\s+\S+\s+LISTENING\s+\d+\s*$') {
                        $ListeningPorts += [int]$matches[1]
                    }
                }
                $ListeningPorts = @($ListeningPorts | Select-Object -Unique)
            } catch {
                # Ignore
            }
        }
        $ServiceMap = [ordered]@{
            8000  = "FastAPI Gateway (enterprise-rag)"
            8001  = "FastMCP Gateway (enterprise-rag)"
            8501  = "Streamlit UI (enterprise-rag)"
            8765  = "SkillGuard Web Dashboard (poc)"
            6274  = "MCP Inspector UI (enterprise-rag)"
            5173  = "Abyssium Studio (Vite)"
            5432  = "PostgreSQL 16 + pgvector"
            16686 = "Jaeger Tracing UI"
            4317  = "Jaeger OTLP gRPC"
            11434 = "Ollama Local LLM Service"
        }
        foreach ($entry in $ServiceMap.GetEnumerator()) {
            $port = [int]$entry.Key
            $desc = $entry.Value
            $isListening = $ListeningPorts -contains $port
            $label = if ($isListening) { "RUNNING" } else { "STOPPED" }
            $color = if ($isListening) { "Green" } else { "DarkGray" }
            Write-Host "  * Port $($port.ToString().PadRight(6)) " -NoNewline
            Write-Host ("[$label]".PadRight(12)) -ForegroundColor $color -NoNewline
            Write-Host " $desc" -ForegroundColor White
        }
        $mcpStdioProcs = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match "app\.mcp" })
        if ($mcpStdioProcs.Count -gt 0) {
            $mcpPids = ($mcpStdioProcs | ForEach-Object { $_.ProcessId }) -join ", "
            Write-Host "  * MCP stdio   " -NoNewline
            Write-Host ("[RUNNING]".PadRight(12)) -ForegroundColor Green -NoNewline
            Write-Host " MCP Gateway stdio (PIDs: $mcpPids)" -ForegroundColor White
        } else {
            Write-Host "  * MCP stdio   " -NoNewline
            Write-Host ("[STOPPED]".PadRight(12)) -ForegroundColor DarkGray -NoNewline
            Write-Host " MCP Gateway stdio (python -m app.mcp)" -ForegroundColor White
        }

        # 4. Docker Containers
        Write-Host "`n[Docker Containers]" -ForegroundColor Yellow
        try {
            $containers = docker ps --format "{{.Names}}#{{.Status}}#{{.Ports}}" 2>$null
            if ($containers) {
                foreach ($c in $containers) {
                    $parts = $c -split '#'
                    Write-Host "  * $($parts[0].PadRight(24)) : " -NoNewline
                    Write-Host "$($parts[1])" -ForegroundColor Green
                }
            } else {
                Write-Host "  * No active Docker containers running." -ForegroundColor DarkGray
            }
        } catch {
            Write-Host "  * Docker daemon not responding or unavailable." -ForegroundColor DarkGray
        }

        # 5. Background services tracked by this orchestrator
        Write-Host "`n[Background Services]" -ForegroundColor Yellow
        if ($script:DSH_ServiceRegistry.Count -gt 0) {
            foreach ($name in $script:DSH_ServiceRegistry.Keys | Sort-Object) {
                $svc = $script:DSH_ServiceRegistry[$name]
                $jobState = if ($svc.Job) { $svc.Job.State.ToString() } else { "Unknown" }
                $portInfo = if ($svc.Port -gt 0) { ", port $($svc.Port)" } else { "" }
                $color = if ($jobState -eq 'Running') { "Green" } else { "DarkGray" }
                Write-Host "  * $($name.PadRight(22)) : [$jobState]$portInfo" -ForegroundColor $color
            }
        } else {
            Write-Host "  * No background services tracked." -ForegroundColor DarkGray
        }
        Write-Host ""
    }

    # -------------------------------------------------------------
    # Enterprise RAG Stack
    # -------------------------------------------------------------
    { $_ -in "rag-api", "api" } {
        Show-Header "Starting FastAPI Gateway (Port 8000)" "Green"
        Write-Host "Docs: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
        Write-Host "Health: http://127.0.0.1:8000/healthz | http://127.0.0.1:8000/readyz`n" -ForegroundColor DarkGray
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"

        # Pre-flight: verify uvicorn is installed in the target venv
        & $PythonCmd -c "import uvicorn" 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[ERROR] uvicorn is not installed in $PythonCmd" -ForegroundColor Red
            Write-Host "Run: .\poc\run.ps1 setup-venv  (installs dependencies into $VenvDir)" -ForegroundColor Yellow
            return
        }

        $apiArgs = @("--no-use-colors")
        if ($ExtraArgs) { $apiArgs += $ExtraArgs }
        $argStr = ($apiArgs | ForEach-Object { "'$_'" }) -join " "
        $cmd = "& '$VenvPython' -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload $argStr"
        $apiProc = Start-ServiceConsole -Title "FastAPI-8000" -WorkingDirectory $workDir -Command $cmd
        Register-BackgroundService -Name "FastAPI-8000" -Process $apiProc -Port 8000
        if (Wait-PortListening -Port 8000 -TimeoutSec 15) {
            Write-Host "[OK] FastAPI Gateway launched in new console and listening on port 8000." -ForegroundColor Green
        } else {
            Write-Host "[WARN] FastAPI Gateway console started but port 8000 not yet listening. Check the FastAPI-8000 console window." -ForegroundColor Yellow
        }
    }

    { $_ -in "rag-ui", "streamlit", "ui" } {
        Show-Header "Starting Streamlit UI (Port 8501)" "Green"
        Write-Host "URL: http://localhost:8501`n" -ForegroundColor Cyan
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"

        # Pre-flight: verify streamlit is installed in the target venv
        & $PythonCmd -c "import streamlit" 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[ERROR] Streamlit is not installed in $PythonCmd" -ForegroundColor Red
            Write-Host "Run: .\poc\run.ps1 setup-venv  (installs dependencies into $VenvDir)" -ForegroundColor Yellow
            return
        }

        $uiArgs = @("--server.runOnSave", "true")
        if ($ExtraArgs) { $uiArgs += $ExtraArgs }
        $argStr = ($uiArgs | ForEach-Object { "'$_'" }) -join " "
        $cmd = "`$env:PYTHONPATH = '$WorkspaceRoot\quality-gate;' + `$env:PYTHONPATH; & '$PythonCmd' -m streamlit run streamlit_app.py --server.port 8501 --server.headless true $argStr 2>&1 | ForEach-Object { `$_ -replace '\x1b\[[0-9;]*m', '' }"
        $uiProc = Start-ServiceConsole -Title "Streamlit-8501" -WorkingDirectory $workDir -Command $cmd
        Register-BackgroundService -Name "Streamlit-8501" -Process $uiProc -Port 8501
        if (Wait-PortListening -Port 8501 -TimeoutSec 20) {
            Write-Host "[OK] Streamlit UI launched in new console and listening on port 8501." -ForegroundColor Green
        } else {
            Write-Host "[WARN] Streamlit UI console started but port 8501 not yet listening. Check the Streamlit-8501 console window." -ForegroundColor Yellow
        }
    }

    { $_ -in "rag-mcp", "mcp" } {
        Show-Header "Starting FastMCP Gateway (HTTP :8001)" "Green"
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        $extra = ($ExtraArgs | ForEach-Object { "'$_'" }) -join " "
        $cmd = if ($extra) { "& '$PythonCmd' -m app.mcp --transport http --host 127.0.0.1 --port 8001 $extra" } else { "& '$PythonCmd' -m app.mcp --transport http --host 127.0.0.1 --port 8001" }
        $mcpProc = Start-ServiceConsole -Title "FastMCP-8001" -WorkingDirectory $workDir -Command $cmd
        Register-BackgroundService -Name "FastMCP-8001" -Process $mcpProc -Port 8001
        if (Wait-PortListening -Port 8001 -TimeoutSec 15) {
            Write-Host "[OK] FastMCP Gateway launched in new console and listening on port 8001." -ForegroundColor Green
        } else {
            Write-Host "[WARN] FastMCP Gateway console started but port 8001 not yet listening. Check the FastMCP-8001 console window." -ForegroundColor Yellow
        }
    }

    { $_ -in "rag-mcp-ui", "mcp-ui", "mcp-dev", "inspector", "mcp-inspector", "mcp-eval-ui", "mcp-evaluate-ui", "mcp-eval", "mcp-evaluate", "evaluate-ui", "eval-ui", "mcp evaluate ui", "mcp eval ui" } {
        Show-Header "Starting FastMCP Inspector & Evaluate UI (Local Testing)" "Green"
        Write-Host "Interactive UI for testing and evaluating FastMCP tools, schemas, and RBAC policies." -ForegroundColor Cyan
        Write-Host "Server Target: SDLC-Harness-Gateway (app/mcp/gateway.py:mcp)`n" -ForegroundColor DarkGray
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        $extra = ($ExtraArgs | ForEach-Object { "'$_'" }) -join " "
        $mcpPortListening = Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue
        if (-not $mcpPortListening) {
            $mcpCmd = "& '$PythonCmd' -m app.mcp --transport http --host 127.0.0.1 --port 8001"
            $mcpProc = Start-ServiceConsole -Title "FastMCP-8001" -WorkingDirectory $workDir -Command $mcpCmd
            Register-BackgroundService -Name "FastMCP-8001" -Process $mcpProc -Port 8001
            Write-Host "[OK] FastMCP Gateway (HTTP :8001) launched in new console." -ForegroundColor Green
            if (-not (Wait-PortListening -Port 8001 -TimeoutSec 15)) {
                Write-Host "[WARN] FastMCP Gateway on port 8001 is not listening yet; the Inspector may fail to connect." -ForegroundColor Yellow
            }
        }
        # Launch inspector via direct command in a new console
        $npxCheck = Get-Command npx -ErrorAction SilentlyContinue
        if (-not $npxCheck) {
            Write-Host "[WARN] npx/npm not found; FastMCP Inspector cannot launch. Install Node.js to enable it." -ForegroundColor Yellow
        }
        $inspectorArgs = @("http://127.0.0.1:8001/mcp")
        if ($ExtraArgs) { $inspectorArgs += $ExtraArgs }
        $inspArgStr = ($inspectorArgs | ForEach-Object { "'$_'" }) -join " "
        $inspCmd = "`$env:MCP_AUTO_OPEN_ENABLED = 'false'; & npx -y @modelcontextprotocol/inspector@latest $inspArgStr"
        $mcpInspectorProc = Start-ServiceConsole -Title "FastMCP-Inspector" -WorkingDirectory $workDir -Command $inspCmd
        Register-BackgroundService -Name "FastMCP-Inspector" -Process $mcpInspectorProc -Port 6274
        if (Wait-PortListening -Port 6274 -TimeoutSec 30) {
            Write-Host "[OK] FastMCP Inspector & Evaluate UI launched in new console and listening on port 6274." -ForegroundColor Green
        } else {
            Write-Host "[WARN] FastMCP Inspector console started but port 6274 not yet listening. Check the FastMCP-Inspector console window." -ForegroundColor Yellow
        }
    }

    { $_ -in "rag-ingest", "ingest" } {
        Show-Header "Executing Document Ingestion Pipeline" "Green"
        Push-Location "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        try {
            # ingest.py requires at least one path; prompt when none were supplied
            if (-not $ExtraArgs -or $ExtraArgs.Count -eq 0) {
                $defaultPath = if (Test-Path "docs") { "docs" } else { "" }
                $promptText = "Enter file/directory path(s) to ingest (space-separated)"
                if ($defaultPath) { $promptText += " [default: $defaultPath]" }
                $pathInput = Read-Host $promptText
                if ([string]::IsNullOrWhiteSpace($pathInput)) { $pathInput = $defaultPath }
                if ([string]::IsNullOrWhiteSpace($pathInput)) {
                    Write-Host "No path provided. Usage: .\poc\run.ps1 ingest <paths...> [--force] [--roles r1 r2] [--batch-size N]" -ForegroundColor Red
                    return
                }
                $ExtraArgs = @($pathInput.Trim() -split '\s+')
                $roleInput = Read-Host "Allowed roles (space-separated) [default: engineer]"
                if (-not [string]::IsNullOrWhiteSpace($roleInput)) {
                    $ExtraArgs += @("--roles") + @($roleInput.Trim() -split '\s+')
                }
                $forceInput = Read-Host "Force re-ingestion? [y/N]"
                if ($forceInput -match '^(y|yes)$') { $ExtraArgs += "--force" }
            }
            & $PythonCmd scripts/ingest.py @ExtraArgs
        } finally {
            Pop-Location
        }
    }

    # -------------------------------------------------------------
    # Abyssium Studio
    # -------------------------------------------------------------
    { $_ -in "studio-dev", "studio", "web" } {
        Show-Header "Starting Abyssium Studio (Port 5173)" "Magenta"
        Write-Host "URL: http://localhost:5173`n" -ForegroundColor Cyan
        $workDir = "$WorkspaceRoot\abyssium-studio"
        $studioProc = Start-ServiceConsole -Title "AbyssiumStudio-5173" -WorkingDirectory $workDir -Command "npm run dev"
        Register-BackgroundService -Name "AbyssiumStudio-5173" -Process $studioProc -Port 5173
        if (Wait-PortListening -Port 5173 -TimeoutSec 20) {
            Write-Host "[OK] Abyssium Studio launched in new console and listening on port 5173." -ForegroundColor Green
        } else {
            Write-Host "[WARN] Abyssium Studio console started but port 5173 not yet listening. Check the AbyssiumStudio-5173 console window." -ForegroundColor Yellow
        }
    }

    { $_ -in "studio-build", "build" } {
        Show-Header "Building Abyssium Studio Production Bundle" "Magenta"
        Push-Location "$WorkspaceRoot\abyssium-studio"
        try {
            npm run build
        } finally {
            Pop-Location
        }
    }

    { $_ -in "studio-lint", "lint" } {
        Show-Header "Running Abyssium Studio Linter" "Magenta"
        Push-Location "$WorkspaceRoot\abyssium-studio"
        try {
            npm run lint
        } finally {
            Pop-Location
        }
    }

    # -------------------------------------------------------------
    # Quick Start: Auto-Launch All Core Services
    # -------------------------------------------------------------
    { $_ -in "start-all", "all", "launch-all" } {
        Show-Header "Auto-Launching Core Services" "Green"
        Write-Host "Starting: FastAPI API, FastMCP Gateway, Streamlit Web App, FastMCP Inspector UI, Abyssium Studio`n" -ForegroundColor DarkGray

        Invoke-WorkspaceAction -TargetAction "mcp" -Arguments @()
        Invoke-WorkspaceAction -TargetAction "api" -Arguments @()
        Invoke-WorkspaceAction -TargetAction "ui" -Arguments @()
        Invoke-WorkspaceAction -TargetAction "mcp-ui" -Arguments @()
        Invoke-WorkspaceAction -TargetAction "studio" -Arguments @()

        Write-Host "All services launched." -ForegroundColor Green
        Write-Host "  API:        http://localhost:8000" -ForegroundColor Cyan
        Write-Host "  MCP Gateway:  http://localhost:8001" -ForegroundColor Cyan
        Write-Host "  Web App:    http://localhost:8501" -ForegroundColor Cyan
        Write-Host "  MCP UI:     FastMCP Inspector" -ForegroundColor Cyan
        Write-Host "  Studio:     http://localhost:5173" -ForegroundColor Cyan
        Write-Host "`nStop all services: .\run.ps1 stop-all" -ForegroundColor DarkGray
    }

    # -------------------------------------------------------------
    # Quick Start: Stop All Background Jobs & Active Ports
    # -------------------------------------------------------------
    { $_ -in "stop-all", "kill-all", "shutdown-all" } {
        Show-Header "Stopping All Workspace Services & Releasing Ports" "Yellow"

        # 1. Stop tracked background jobs from the service registry first (clean shutdown).
        Write-Host "Stopping tracked background services..." -ForegroundColor Cyan
        foreach ($name in $script:DSH_ServiceRegistry.Keys) {
            $svc = $script:DSH_ServiceRegistry[$name]
            try {
                if ($svc.Job -and $svc.Job.State -eq 'Running') {
                    Write-Host "  * Stopping $name ..." -ForegroundColor Yellow
                    $svc.Job | Stop-Job -ErrorAction SilentlyContinue
                    $svc.Status = "Stopped"
                } elseif ($svc.Process -and -not $svc.Process.HasExited) {
                    Write-Host "  * Stopping $name (PID $($svc.Process.Id)) ..." -ForegroundColor Yellow
                    # Kill the whole process tree: the tracked process is the console
                    # wrapper (pwsh), and the actual service (e.g. python -m streamlit
                    # on :8501) runs as its child. Killing only the wrapper orphans the
                    # child, which keeps holding the port.
                    if (-not (Stop-ProcessTree -ProcessId $svc.Process.Id)) {
                        Write-Host "    [WARNING] Could not terminate $name (PID $($svc.Process.Id))." -ForegroundColor Red
                    }
                    $svc.Status = "Stopped"
                }
            } catch {
                Write-Host "    [WARNING] Failed to stop $name : $($_.Exception.Message)" -ForegroundColor Red
            }
        }

        # 2. Stop all workspace services via stop-ports (port-based shutdown for any
        #    listeners not launched through tracked jobs).
        Write-Host "`nShutting down all active workspace service ports..." -ForegroundColor Cyan
        Invoke-WorkspaceAction -TargetAction "stop-ports" -Arguments @()

        # 3. Sweep orphaned service processes (e.g. a Streamlit UI on :8501 whose
        #    console wrapper exited or was killed while the child python process kept
        #    running, or services not launched through this orchestrator).
        Write-Host "`nSweeping orphaned service processes..." -ForegroundColor Cyan
        $servicePatterns = @(
            'app\.mcp',
            'uvicorn\s+app\.main',
            'streamlit\s+run',
            'npm(\.cmd)?\s+run\s+dev'
        )
        $candidateNames = @("powershell.exe", "pwsh.exe", "python.exe", "pythonw.exe", "node.exe", "cmd.exe")

        # Collect this orchestrator's own PID and ancestor chain so the sweep never
        # terminates the running menu/shell process.
        $selfAndAncestors = [System.Collections.Generic.HashSet[int]]::new()
        $allProcs = @()
        try {
            $allProcs = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue)
            $byPid = @{}
            foreach ($ap in $allProcs) { $byPid[[int]$ap.ProcessId] = $ap }
            $cur = [int]$PID
            while ($cur -gt 0 -and -not $selfAndAncestors.Contains($cur)) {
                $null = $selfAndAncestors.Add($cur)
                $ap = $byPid[$cur]
                if (-not $ap) { break }
                $cur = [int]$ap.ParentProcessId
            }
        } catch {
            # Ignore CIM errors
        }

        $orphaned = @()
        foreach ($p in $allProcs) {
            $candPid = [int]$p.ProcessId
            if ($selfAndAncestors.Contains($candPid)) { continue }
            $nameLower = "$($p.Name)".ToLower()
            if ($candidateNames -notcontains $nameLower) { continue }
            $cmd = $p.CommandLine
            if (-not $cmd) { continue }
            $isService = $false
            foreach ($pat in $servicePatterns) {
                if ($cmd -match $pat) { $isService = $true; break }
            }
            if ($isService) {
                $orphaned += [PSCustomObject]@{ Pid = $candPid; Name = $p.Name; Cmd = $cmd }
            }
        }

        $swept = 0
        foreach ($o in $orphaned) {
            Write-Host "  * Terminating orphaned $($o.Name) (PID $($o.Pid)) ..." -ForegroundColor Yellow
            if (Stop-ProcessTree -ProcessId $o.Pid) {
                Write-Host "    [SUCCESS] terminated." -ForegroundColor Green
                $swept++
            } else {
                Write-Host "    [WARNING] Failed to terminate PID $($o.Pid)." -ForegroundColor Red
            }
        }
        if ($swept -gt 0) {
            Write-Host "[OK] Swept $swept orphaned service process(es)." -ForegroundColor Green
        } else {
            Write-Host "No orphaned service processes found." -ForegroundColor DarkGray
        }

        # Final verification for the core web ports (especially the Streamlit UI on :8501).
        Start-Sleep -Milliseconds 500
        $stillOpen = @()
        foreach ($checkPort in @(5173, 6274, 8000, 8001, 8501, 8765)) {
            if (Get-NetTCPConnection -LocalPort $checkPort -State Listen -ErrorAction SilentlyContinue) {
                $stillOpen += $checkPort
            }
        }
        if ($stillOpen.Count -gt 0) {
            Write-Host "[WARNING] Port(s) still listening after stop-all: $($stillOpen -join ', ')" -ForegroundColor Red
        } else {
            Write-Host "[OK] All workspace service ports are closed." -ForegroundColor Green
        }
    }

    # -------------------------------------------------------------
    # Quick Start: Open Web Dashboards in Browser
    # -------------------------------------------------------------
    { $_ -in "open-urls", "urls", "dashboards", "browser" } {
        Show-Header "Opening Active Web Dashboards in Browser" "Cyan"

        $activeMap = Get-ActiveLabeled4DigitPorts
        $UrlMap = [ordered]@{
            5173  = @{ Name = "Abyssium Studio (Vite)";          Url = "http://localhost:5173" }
            8501  = @{ Name = "Streamlit Zero-Trust UI";         Url = "http://localhost:8501" }
            8000  = @{ Name = "FastAPI Swagger API Docs";        Url = "http://localhost:8000/docs" }
            6274  = @{ Name = "FastMCP Inspector / Eval UI";     Url = "http://localhost:6274" }
            16686 = @{ Name = "Jaeger Distributed Tracing UI";   Url = "http://localhost:16686" }
            3210  = @{ Name = "LobeChat / AI Web UI";            Url = "http://localhost:3210" }
        }

        $opened = 0
        foreach ($entry in $UrlMap.GetEnumerator()) {
            $port = [int]$entry.Key
            $meta = $entry.Value
            if ($activeMap.ContainsKey($port) -or ($port -eq 16686 -and (Test-NetConnection -ComputerName localhost -Port 16686 -WarningAction SilentlyContinue).TcpTestSucceeded)) {
                Write-Host "Launching $($meta.Name): $($meta.Url)..." -ForegroundColor Green
                Start-Process $meta.Url
                $opened++
            } else {
                Write-Host "Skipping $($meta.Name) (Port $port is offline)" -ForegroundColor DarkGray
            }
        }

        if ($opened -eq 0) {
            Write-Host "`nNo web services are currently online. Start services with Option 1 (start-all) first." -ForegroundColor Yellow
        } else {
            Write-Host "`nOpened $opened active dashboard(s) in default web browser." -ForegroundColor Green
        }
    }

    # -------------------------------------------------------------
    # Automated Health Checks (Endpoint Probes)
    # -------------------------------------------------------------
    { $_ -in "healthz", "health", "check-health" } {
        Show-Header "Workspace End-to-End Automated Health Probe" "Cyan"
        Write-Host "Probing core endpoints and services...`n" -ForegroundColor DarkGray

        $Endpoints = @(
            @{ Name = "FastAPI Healthz";        Url = "http://localhost:8000/healthz"; Expected = 200 }
            @{ Name = "FastAPI Readyz";         Url = "http://localhost:8000/readyz";  Expected = 200 }
            @{ Name = "FastAPI Incidents Intake"; Url = "http://localhost:8000/api/v1/incidents"; Expected = 405 }
            @{ Name = "FastAPI OpenAPI Schema"; Url = "http://localhost:8000/docs";    Expected = 200 }
            @{ Name = "Streamlit UI";           Url = "http://localhost:8501";        Expected = 200 }
            @{ Name = "Abyssium Studio (Vite)"; Url = "http://localhost:5173";        Expected = 200 }
        )

        foreach ($ep in $Endpoints) {
            $sw = [System.Diagnostics.Stopwatch]::StartNew()
            try {
                $response = Invoke-WebRequest -Uri $ep.Url -Method Get -TimeoutSec 3 -UseBasicParsing -ErrorAction Stop
                $sw.Stop()
                $code = $response.StatusCode
                $color = if ($code -eq $ep.Expected) { "Green" } else { "Yellow" }
                Write-Host "  * " -NoNewline
                Write-Host ("{0,-28}" -f $ep.Name) -ForegroundColor White -NoNewline
                Write-Host (" [HTTP $code]") -ForegroundColor $color -NoNewline
                Write-Host (" in {0}ms" -f $sw.ElapsedMilliseconds) -ForegroundColor DarkGray
            } catch {
                $sw.Stop()
                Write-Host "  * " -NoNewline
                Write-Host ("{0,-28}" -f $ep.Name) -ForegroundColor White -NoNewline
                Write-Host " [OFFLINE/UNREACHABLE]" -ForegroundColor Red -NoNewline
                Write-Host (" ($($_.Exception.Message))") -ForegroundColor DarkGray
            }
        }

        # PostgreSQL & Docker Health Check
        Write-Host "`n[Database & Container Health]" -ForegroundColor Yellow
        try {
            $pgContainer = docker inspect zero_trust_pgvector --format "{{.State.Health.Status}}" 2>$null
            if ($pgContainer) {
                $pgColor = if ($pgContainer -eq "healthy") { "Green" } else { "Yellow" }
                Write-Host "  * zero_trust_pgvector       : " -NoNewline
                Write-Host "[$pgContainer]" -ForegroundColor $pgColor
            } else {
                Write-Host "  * zero_trust_pgvector       : [NOT RUNNING]" -ForegroundColor DarkGray
            }
        } catch {
            Write-Host "  * Docker status unavailable." -ForegroundColor DarkGray
        }

        try {
            $jaegerContainer = docker inspect zero_trust_jaeger --format "{{.State.Status}}" 2>$null
            if ($jaegerContainer) {
                $jColor = if ($jaegerContainer -eq "running") { "Green" } else { "Yellow" }
                Write-Host "  * zero_trust_jaeger         : " -NoNewline
                Write-Host "[$jaegerContainer]" -ForegroundColor $jColor
            } else {
                Write-Host "  * zero_trust_jaeger         : [NOT RUNNING]" -ForegroundColor DarkGray
            }
        } catch {
            # Ignore
        }

        Write-Host ""
    }

    # -------------------------------------------------------------
    # Ollama Local AI
    # -------------------------------------------------------------
    "ollama" {
        Show-Header "Starting Ollama Session (deepseek-r1:8b)" "Cyan"
        if ($ExtraArgs) {
            ollama run @ExtraArgs
        } else {
            $ollamaScript = Join-Path $ScriptDir "ollama.ps1"
            if (Test-Path $ollamaScript) {
                & $ollamaScript
            } else {
                $ollamaCmd = Get-Command ollama -ErrorAction SilentlyContinue
                if (-not $ollamaCmd) {
                    Write-Host "[ERROR] 'ollama' is not installed or not in PATH. Install Ollama from https://ollama.com" -ForegroundColor Red
                    return
                }
                ollama run deepseek-r1:8b --verbose
            }
        }
    }

    # -------------------------------------------------------------
    # Setup Python Virtual Environment
    # -------------------------------------------------------------
    "setup-venv" {
        Show-Header "Installing Python Dependencies into enterprise-rag .venv" "Green"
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        $reqFile = Join-Path $workDir "requirements.txt"
        if (-not (Test-Path $reqFile)) {
            Write-Host "requirements.txt not found at $reqFile" -ForegroundColor Red
            return
        }
        Write-Host "Target venv: $VenvPython" -ForegroundColor Cyan
        Write-Host "Requirements: $reqFile" -ForegroundColor Cyan
        & $VenvPython -m pip install --upgrade pip 2>$null
        & $VenvPython -m pip install -r $reqFile
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[OK] Dependencies installed into enterprise-rag .venv." -ForegroundColor Green
        } else {
            Write-Host "[WARN] pip install exited with code $LASTEXITCODE." -ForegroundColor Yellow
        }
    }

    # -------------------------------------------------------------
    # Cleanup Routine
    # -------------------------------------------------------------
    "clean" {
        Show-Header "Cleaning Workspace Artifacts" "Yellow"

        $whatIf = [bool]$WhatIf
        if ($whatIf) {
            Write-Host "[DRY-RUN] WhatIf is set — no files will be deleted." -ForegroundColor Yellow
        }

        # Determine cleanup targets: the workspace root and c:\src (if it exists and differs).
        # Only clean c:\src when it is explicitly the same as workspace or confirmed present,
        # to avoid accidentally wiping an unrelated tree.
        $CleanRoots = @($WorkspaceRoot)
        $Csrc = "c:\src"
        if ((Test-Path $Csrc) -and ($Csrc -ne $WorkspaceRoot)) {
            # Only include c:\src when it actually contains workspace projects to avoid
            # wiping an unrelated c:\src tree.
            $hasProjects = Test-Path (Join-Path $Csrc "enterprise-rag-pgvector-rbac")
            if ($hasProjects) {
                $CleanRoots += $Csrc
            } else {
                Write-Host "[SKIP] c:\src does not appear to be a workspace root (no enterprise-rag-pgvector-rbac). Skipping." -ForegroundColor DarkGray
            }
        }

        # 1. node_modules removal via poc script or fallback
        $removeNodeScript = Join-Path $ScriptDir "scripts\powershell\_remove-node-modules.ps1"
        if (-not (Test-Path $removeNodeScript)) {
            $removeNodeScript = Join-Path $WorkspaceRoot "poc\scripts\powershell\_remove-node-modules.ps1"
        }

        foreach ($root in $CleanRoots) {
            Write-Host "`nCleaning node_modules under $root..." -ForegroundColor Yellow
            if (Test-Path $removeNodeScript) {
                $removeArgs = @{ Path = $root; Confirm = $false; Exclude = '\\\.venv\\' }
                if ($whatIf) { Write-Host "[DRY-RUN] Would invoke: & $removeNodeScript -Path $root -Confirm:\$false -Exclude '\\.venv\\'" -ForegroundColor DarkGray }
                else { & $removeNodeScript @removeArgs }
            } else {
                Write-Host "Pruning node_modules directories..." -ForegroundColor Yellow
                Get-ChildItem -Path $root -Recurse -Directory -Filter "node_modules" -ErrorAction SilentlyContinue |
                    Where-Object { $_.FullName -notmatch '\\\.venv\\' } |
                    ForEach-Object {
                        if ($whatIf) {
                            Write-Host "[DRY-RUN] Would remove $($_.FullName)" -ForegroundColor DarkGray
                        } else {
                            Write-Host "Removing $($_.FullName)..." -ForegroundColor DarkGray
                            Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
                        }
                    }
            }
        }

        # 2. Python __pycache__ (strictly preserving .venv)
        foreach ($root in $CleanRoots) {
            Write-Host "`nPurging __pycache__ under $root (excluding .venv)..." -ForegroundColor Yellow
            Get-ChildItem -Path $root -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
                Where-Object { $_.FullName -notmatch '\\\.venv\\' } |
                ForEach-Object {
                    if ($whatIf) {
                        Write-Host "[DRY-RUN] Would remove $($_.FullName)" -ForegroundColor DarkGray
                    } else {
                        Write-Host "Removing $($_.FullName)..." -ForegroundColor DarkGray
                        Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
                    }
                }
        }

        # 3. Pytest cache (strictly preserving .venv)
        foreach ($root in $CleanRoots) {
            Write-Host "`nPurging .pytest_cache under $root (excluding .venv)..." -ForegroundColor Yellow
            Get-ChildItem -Path $root -Recurse -Directory -Filter ".pytest_cache" -ErrorAction SilentlyContinue |
                Where-Object { $_.FullName -notmatch '\\\.venv\\' } |
                ForEach-Object {
                    if ($whatIf) {
                        Write-Host "[DRY-RUN] Would remove $($_.FullName)" -ForegroundColor DarkGray
                    } else {
                        Write-Host "Removing $($_.FullName)..." -ForegroundColor DarkGray
                        Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
                    }
                }
        }

        # 4. Vite dist output
        foreach ($root in $CleanRoots) {
            $studioDist = Join-Path $root "abyssium-studio\dist"
            if (Test-Path $studioDist) {
                if ($whatIf) {
                    Write-Host "[DRY-RUN] Would remove $studioDist..." -ForegroundColor DarkGray
                } else {
                    Write-Host "`nRemoving $studioDist..." -ForegroundColor Yellow
                    Remove-Item -Path $studioDist -Recurse -Force -ErrorAction SilentlyContinue
                }
            }
        }

        if ($whatIf) {
            Write-Host "`n[DRY-RUN] Workspace cleanup dry-run complete — nothing was deleted." -ForegroundColor Yellow
        } else {
            Write-Host "`nWorkspace cleanup complete!" -ForegroundColor Green
        }
    }

    # -------------------------------------------------------------
    # Shut Down Processes on Active Labeled Ports (from Option 8)
    # -------------------------------------------------------------
    { $_ -in "stop-ports", "kill-ports", "killports", "shutdown-ports" } {
        Show-Header "Shutting Down Processes on Active Labeled Ports" "Yellow"

        $activeMap = Get-ActiveLabeled4DigitPorts
        $targetPorts = @($activeMap.Keys | Sort-Object)

        if ($targetPorts.Count -eq 0) {
            Write-Host "No active labeled 4-digit ports detected to shut down." -ForegroundColor Green
            return
        }

        $killedCount = 0

        foreach ($port in $targetPorts) {
            $info = $activeMap[$port]
            $serviceDesc = $info.ServiceDesc
            $pidsToKill = @($info.PIDs)

            Write-Host "Checking port $port ($serviceDesc)..." -ForegroundColor Cyan

            if ($pidsToKill.Count -eq 0) {
                Write-Host "  * Port $port : No active process found." -ForegroundColor DarkGray
            } else {
                foreach ($procId in $pidsToKill) {
                    # Kill only the process actually holding the port (and its tree).
                    # Do NOT walk up to parent processes based on command-line substring
                    # matching — that can kill unrelated IDE/terminal/shell processes.
                    $targetPid = $procId

                    $procName = "PID $targetPid"
                    try {
                        $proc = Get-Process -Id $targetPid -ErrorAction SilentlyContinue
                        if ($proc -and $proc.Name) { $procName = "$($proc.Name) (PID $targetPid)" }
                    } catch {
                        # Ignore
                    }

                    Write-Host "  * Terminating $procName on port $port ($serviceDesc)..." -ForegroundColor Yellow
                    if (Stop-ProcessTree -ProcessId $targetPid) {
                        Write-Host "    [SUCCESS] Process tree $targetPid terminated." -ForegroundColor Green
                        $killedCount++
                    } else {
                        Write-Host "    [WARNING] Failed to terminate PID $targetPid." -ForegroundColor Red
                    }
                }
            }
        }

        # Verify the ports were actually released. If a listener survived (e.g. a
        # child process respawned or the first kill raced with startup), retry once.
        Start-Sleep -Milliseconds 500
        $stillListening = @()
        foreach ($port in $targetPorts) {
            if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
                $stillListening += $port
            }
        }
        if ($stillListening.Count -gt 0) {
            Write-Host "`nRetrying port(s) still listening: $($stillListening -join ', ')..." -ForegroundColor Yellow
            $retryMap = Get-ActiveLabeled4DigitPorts
            foreach ($port in $stillListening) {
                if (-not $retryMap.ContainsKey($port)) { continue }
                foreach ($procId in @($retryMap[$port].PIDs)) {
                    Write-Host "  * Force-terminating PID $procId on port $port..." -ForegroundColor Yellow
                    if (Stop-ProcessTree -ProcessId $procId) { $killedCount++ }
                }
            }
            Start-Sleep -Milliseconds 500
            $stillListening = @($stillListening | Where-Object {
                Get-NetTCPConnection -LocalPort $_ -State Listen -ErrorAction SilentlyContinue
            })
        }
        if ($stillListening.Count -gt 0) {
            Write-Host "[WARNING] Port(s) still listening after shutdown: $($stillListening -join ', ')" -ForegroundColor Red
        } else {
            Write-Host "[OK] Verified all targeted ports are closed." -ForegroundColor Green
        }

        Write-Host ""
        if ($killedCount -gt 0) {
            Write-Host "Port shutdown complete: $killedCount process(es) terminated." -ForegroundColor Green
        } else {
            Write-Host "Port shutdown complete: All active ports were already clear." -ForegroundColor Green
        }
    }

    # -------------------------------------------------------------
    # Find All Active Listening Ports (Option 8)
    # -------------------------------------------------------------
    { $_ -in "ports", "active-ports", "list-ports", "show-ports", "find-ports" } {
        Show-Header "Active Listening Ports & Bound Processes" "Cyan"
        Write-Host "Scanning active TCP listeners across system..." -ForegroundColor DarkGray

        $activeMap = Get-ActiveLabeled4DigitPorts
        $sortedPorts = @($activeMap.Keys | Sort-Object)

        if ($sortedPorts.Count -eq 0) {
            Write-Host "`nNo active listening ports detected or insufficient permissions." -ForegroundColor Yellow
        } else {
            Write-Host ("`n{0,-7} {1,-18} {2,-24} {3}" -f "PORT", "PROCESS", "PID", "SERVICE / BOUND ADDRESS") -ForegroundColor DarkCyan
            Write-Host ("{0,-7} {1,-18} {2,-24} {3}" -f ("-" * 6), ("-" * 17), ("-" * 23), ("-" * 30)) -ForegroundColor DarkGray

            $displayedCount = 0
            foreach ($p in $sortedPorts) {
                $info = $activeMap[$p]
                $pidList = @($info.PIDs)
                $pidStr = if ($pidList.Count -gt 0) { $pidList -join ", " } else { "-" }

                $procNames = $info.ProcessNames
                $procDisplay = if ($procNames -and $procNames.Count -gt 0) { $procNames -join ", " } else { "Unknown" }

                $addrList = @($info.Addresses)
                $addrStr = if ($addrList.Count -gt 0) { $addrList -join ", " } else { "*" }
                $detailStr = "$($info.ServiceDesc) ($addrStr)"

                $portColor = if ($p -in 8000, 8001, 8501, 8765, 5173, 5432, 6274, 11434) { "Green" } else { "White" }

                Write-Host ("{0,-7}" -f $p) -ForegroundColor $portColor -NoNewline
                Write-Host (" {0,-17}" -f $procDisplay) -ForegroundColor Yellow -NoNewline
                Write-Host (" {0,-23}" -f $pidStr) -ForegroundColor Cyan -NoNewline
                Write-Host (" {0}" -f $detailStr) -ForegroundColor DarkGray
                $displayedCount++
            }

            Write-Host "`nTotal active ports listed: $displayedCount (labeled 4-digit ports only; filtered out: 'system', 'onedrive', 'antigravity')" -ForegroundColor Green
        }
        $mcpStdioProcs = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match "app\.mcp" })
        if ($mcpStdioProcs.Count -gt 0) {
            Write-Host "`n[MCP stdio Processes]" -ForegroundColor Cyan
            foreach ($mp in $mcpStdioProcs) {
                Write-Host ("  * PID {0,-7} {1,-12} {2}" -f $mp.ProcessId, $mp.Name, $mp.CommandLine) -ForegroundColor Green
            }
        } else {
            Write-Host "`n[MCP stdio Processes] None running." -ForegroundColor DarkGray
        }
        Write-Host ""
    }

    # -------------------------------------------------------------
    # API Credit Balance Checker
    # -------------------------------------------------------------
    { $_ -in "gcp-auth", "gcp-token" } {
        Show-Header "Getting GCP OAuth Token"
        $gcpScript = Join-Path $PSScriptRoot "scripts\python\gcp_auth_token.py"
        if (-not (Test-Path $gcpScript)) {
            Write-Host "[ERROR] Script not found: $gcpScript" -ForegroundColor Red
            return
        }

        # Run the script and capture output
        $output = & $PythonCmd $gcpScript 2>&1
        Write-Host $output

        # Ensure output is a single string (join lines if it's an array)
        $outputString = $output -join "`n"

        # Extract ID Token from output (format: "ID Token: <token>")
        # Use case-insensitive, multiline regex to handle various output formats
        if ($outputString -match '(?is)ID Token:\s+([^\s]+)') {
            $idToken = $matches[1]
            Write-Host "[OK] ID Token captured: $(Mask-Secret $idToken)" -ForegroundColor Green

            # Update GOLDEN_SET_ID_TOKEN in quality-gate/.env (quoted value)
            $qualityGateEnv = Join-Path $WorkspaceRoot "quality-gate\.env"
            $quotedToken = "`"$idToken`""
            if (Test-Path $qualityGateEnv) {
                $envContent = Get-Content $qualityGateEnv -Raw
                if ($envContent -match '(?m)^GOLDEN_SET_ID_TOKEN\s*=') {
                    # Replace existing line
                    $envContent = $envContent -replace '(?m)^GOLDEN_SET_ID_TOKEN\s*=.*', "GOLDEN_SET_ID_TOKEN=$quotedToken"
                } else {
                    # Append new line
                    $envContent = $envContent.TrimEnd("`r`n") + "`nGOLDEN_SET_ID_TOKEN=$quotedToken"
                }
                Set-Content -Path $qualityGateEnv -Value $envContent -Encoding UTF8
                Write-Host "[OK] Updated GOLDEN_SET_ID_TOKEN in $qualityGateEnv" -ForegroundColor Green
            } else {
                Write-Host "[WARN] quality-gate/.env not found at $qualityGateEnv" -ForegroundColor Yellow
                Write-Host "      Creating new .env with GOLDEN_SET_ID_TOKEN..." -ForegroundColor Yellow
                Set-Content -Path $qualityGateEnv -Value "GOLDEN_SET_ID_TOKEN=$quotedToken" -Encoding UTF8
                Write-Host "[OK] Created $qualityGateEnv with GOLDEN_SET_ID_TOKEN" -ForegroundColor Green
            }
        } else {
            Write-Host "[WARN] ID Token not found in script output. Check GCP OAuth flow." -ForegroundColor Yellow
        }
    }
    { $_ -in "credits", "balance", "billing" } {
        Show-Header "API Credit & Balance Summary (OpenAI, Gemini, OpenRouter)" "Cyan"
        
        # Load .env if present. Only set variables that look like API/config keys; do not
        # blindly overwrite the whole process environment.
        $envPath = Join-Path $WorkspaceRoot ".env"
        if (-not (Test-Path $envPath)) {
            $envPath = Join-Path $ScriptDir ".env"
        }
        if (Test-Path $envPath) {
            Get-Content $envPath | ForEach-Object {
                if ($_ -match '^\s*([^#\s][^=]*?)\s*=\s*(.*)\s*$') {
                    $key = $matches[1].Trim()
                    $val = $matches[2].Trim().Trim('"').Trim("'")
                    # Only import known API/env variables to avoid polluting the process env.
                    if ($key -match '^(OPENROUTER|OPENAI|GOOGLE|API|KEY|TOKEN|SECRET|PASS|PORT|HOST|URL|ENV)_') {
                        [Environment]::SetEnvironmentVariable($key, $val, 'Process')
                    }
                }
            }
        }

        Write-Host "Checking API credit balances and endpoint status...`n" -ForegroundColor DarkGray

        # 1. OpenRouter Credits
        if ($env:OPENROUTER_API_KEY) {
            try {
                $headers = @{ "Authorization" = "Bearer $($env:OPENROUTER_API_KEY)" }
                $resp = Invoke-WebRequest -Uri "https://openrouter.ai/api/v1/credits" -Headers $headers -Method Get -TimeoutSec 10 -ErrorAction Stop
                $res = $resp.Content | ConvertFrom-Json
                $total = $res.data.total_credits
                $usage = $res.data.total_usage
                $balance = $total - $usage
                Write-Host "  * OpenRouter  : " -NoNewline
                Write-Host "SUCCESS" -ForegroundColor Green -NoNewline
                Write-Host " | Remaining: `$$balance (Total: `$$total, Used: `$$usage)" -ForegroundColor White

                # Note: OpenRouter does not expose rate-limit headers on /api/v1/credits or
                # /api/v1/models. Rate limits are enforced per-request on generation
                # (chat/completions) endpoints and returned via headers such as
                # anthropic-ratelimit-unified-status and Retry-After on those responses.

                Write-Host "                  Dashboard: https://openrouter.ai/settings/credits" -ForegroundColor DarkGray
                Write-Host "                  Key: $(Mask-Secret $env:OPENROUTER_API_KEY)" -ForegroundColor DarkGray
            } catch {
                $status = $null
                $body   = $null
                if ($_.Exception.Response) {
                    $status = $_.Exception.Response.StatusCode
                    try { $body = $_.Exception.Response.GetResponseStream(); $reader = New-Object System.IO.StreamReader($body); $body = $reader.ReadToEnd() } catch {}
                }
                Write-Host "  * OpenRouter  : " -NoNewline
                Write-Host "FAILED" -ForegroundColor Red -NoNewline
                Write-Host " (status: $status ; key: $(Mask-Secret $env:OPENROUTER_API_KEY))" -ForegroundColor DarkGray
                if ($body) { Write-Host "    Response: $body" -ForegroundColor DarkGray }
                Write-Host "    Error type: $($_.CategoryInfo.Reason)" -ForegroundColor DarkGray
            }
        } else {
            Write-Host "  * OpenRouter  : [SKIPPED] OPENROUTER_API_KEY not found in environment." -ForegroundColor Yellow
        }

        # 2. OpenAI Key Status & Billing reference
        if ($env:OPENAI_API_KEY) {
            try {
                $headers = @{ "Authorization" = "Bearer $($env:OPENAI_API_KEY)" }
                $res = Invoke-RestMethod -Uri "https://api.openai.com/v1/models" -Headers $headers -TimeoutSec 10 -ErrorAction Stop
                Write-Host "  * OpenAI      : " -NoNewline
                Write-Host "ACTIVE" -ForegroundColor Green -NoNewline
                Write-Host " ($( $res.data.Count ) models available)" -ForegroundColor White
                Write-Host "                  Billing / Credits Overview: https://platform.openai.com/settings/organization/billing/overview" -ForegroundColor DarkGray
                Write-Host "                  Key: $(Mask-Secret $env:OPENAI_API_KEY)" -ForegroundColor DarkGray
            } catch {
                $status = $null
                $body   = $null
                if ($_.Exception.Response) {
                    $status = $_.Exception.Response.StatusCode
                    try { $body = $_.Exception.Response.GetResponseStream(); $reader = New-Object System.IO.StreamReader($body); $body = $reader.ReadToEnd() } catch {}
                }
                Write-Host "  * OpenAI      : " -NoNewline
                Write-Host "FAILED" -ForegroundColor Red -NoNewline
                Write-Host " (status: $status ; key: $(Mask-Secret $env:OPENAI_API_KEY))" -ForegroundColor DarkGray
                if ($body) { Write-Host "    Response: $body" -ForegroundColor DarkGray }
                Write-Host "    Error type: $($_.CategoryInfo.Reason)" -ForegroundColor DarkGray
            }
        } else {
            Write-Host "  * OpenAI      : [SKIPPED] OPENAI_API_KEY not found in environment." -ForegroundColor Yellow
        }

        # 3. Gemini / Google AI Studio Key Status & Billing reference
        if ($env:GOOGLE_API_KEY) {
            try {
                # Do NOT print the key in the URL; use header-based auth style where possible.
                # The generativelanguage API requires the key as a query param for this endpoint.
                $uri = "https://generativelanguage.googleapis.com/v1beta/models?key=$($env:GOOGLE_API_KEY)"
                $res = Invoke-RestMethod -Uri $uri -Method Get -TimeoutSec 10 -ErrorAction Stop
                Write-Host "  * Gemini      : " -NoNewline
                Write-Host "ACTIVE" -ForegroundColor Green -NoNewline
                Write-Host " ($( $res.models.Count ) models available)" -ForegroundColor White
                Write-Host "                  Billing & Pricing: https://aistudio.google.com/billing" -ForegroundColor DarkGray
                Write-Host "                  Key: $(Mask-Secret $env:GOOGLE_API_KEY)" -ForegroundColor DarkGray
            } catch {
                $status = $null
                $body   = $null
                if ($_.Exception.Response) {
                    $status = $_.Exception.Response.StatusCode
                    try { $body = $_.Exception.Response.GetResponseStream(); $reader = New-Object System.IO.StreamReader($body); $body = $reader.ReadToEnd() } catch {}
                }
                Write-Host "  * Gemini      : " -NoNewline
                Write-Host "FAILED" -ForegroundColor Red -NoNewline
                Write-Host " (status: $status ; key: $(Mask-Secret $env:GOOGLE_API_KEY))" -ForegroundColor DarkGray
                if ($body) { Write-Host "    Response: $body" -ForegroundColor DarkGray }
                Write-Host "    Error type: $($_.CategoryInfo.Reason)" -ForegroundColor DarkGray
            }
        } else {
            Write-Host "  * Gemini      : [SKIPPED] GOOGLE_API_KEY not found in environment." -ForegroundColor Yellow
        }

        Write-Host ""
    }

    # -------------------------------------------------------------
    # SkillGuard
    # -------------------------------------------------------------
    { $_ -in "skillguard-scan" } {
        Show-Header "SkillGuard - Scanning Skills" "Cyan"
        Push-Location $PSScriptRoot
        $prevPyPath = $env:PYTHONPATH
        $env:PYTHONPATH = "$PSScriptRoot\src"
        $srcParent = Split-Path $PSScriptRoot -Parent
        $sgPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
        if (-not (Test-Path $sgPython)) { $sgPython = $PythonCmd }
        $projectArgs = Get-ChildItem -Path $srcParent -Directory | ForEach-Object { "-p", $_.FullName }
        try {
            & $sgPython -m skillguard.cli scan @projectArgs @Arguments
        } finally {
            $env:PYTHONPATH = $prevPyPath
            Pop-Location
        }
    }

    { $_ -in "skillguard-check" } {
        Show-Header "SkillGuard - Checking Conflicts & Predictions" "Cyan"
        Push-Location $PSScriptRoot
        $prevPyPath = $env:PYTHONPATH
        $env:PYTHONPATH = "$PSScriptRoot\src"
        $srcParent = Split-Path $PSScriptRoot -Parent
        $sgPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
        if (-not (Test-Path $sgPython)) { $sgPython = $PythonCmd }
        $projectArgs = Get-ChildItem -Path $srcParent -Directory | ForEach-Object { "-p", $_.FullName }
        try {
            & $sgPython -m skillguard.cli check @projectArgs @Arguments
        } finally {
            $env:PYTHONPATH = $prevPyPath
            Pop-Location
        }
    }

    { $_ -in "skillguard-ui" } {
        Show-Header "SkillGuard - Web Dashboard (:8765)" "Cyan"
        $srcParent = Split-Path $PSScriptRoot -Parent
        $pFlags = (Get-ChildItem -Path $srcParent -Directory | ForEach-Object { "-p", $_.FullName })
        $sgPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
        if (-not (Test-Path $sgPython)) { $sgPython = $PythonCmd }
        $extra = $Arguments
        Write-Host "Starting SkillGuard Dashboard in new console..." -ForegroundColor Green
        Write-Host "URL: http://127.0.0.1:8765`n" -ForegroundColor Cyan
        $allArgs = @($pFlags) + @($extra) | Where-Object { $_ }
        $argStr = ($allArgs | ForEach-Object { "'$_'" }) -join " "
        $sgCmd = "`$env:PYTHONPATH = '$PSScriptRoot\apps'; & '$sgPython' -m skillguard.cli ui $argStr"
        $sgProc = Start-ServiceConsole -Title "SkillGuard-UI-8765" -WorkingDirectory $PSScriptRoot -Command $sgCmd
        Register-BackgroundService -Name "SkillGuard-UI-8765" -Process $sgProc -Port 8765
    }

    { $_ -in "docker-logs", "compose-logs", "logs" } {
        Show-Header "Streaming Docker Compose Logs" "Cyan"
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        if ($ExtraArgs -and $ExtraArgs.Count -gt 0) {
            $container = $ExtraArgs[0]
            $cmd = "docker logs -f '$container'"
            $title = "Docker-Logs-$container"
        } else {
            $cmd = "docker compose logs -f"
            $title = "Docker-Compose-Logs"
        }
        $dockerProc = Start-ServiceConsole -Title $title -WorkingDirectory $workDir -Command $cmd
        Register-BackgroundService -Name $title -Process $dockerProc -Port 0
        Write-Host "[OK] Opened new console '$title' running: $cmd" -ForegroundColor Green
    }

    { $_ -in "c", "clear", "cls", "reset" } {
        [Console]::Write("$([char]27)[2J$([char]27)[3J$([char]27)[H")
        Show-InteractiveMenu
    }

    # -------------------------------------------------------------
    # Help / Fallback
    # -------------------------------------------------------------
    { $_ -in "help", "-h", "--help", "?" } {
        Show-Help
    }

    Default {
        Write-Host "Unknown action: '$TargetAction'" -ForegroundColor Red
        Show-Help
    }
}
}

# -----------------------------------------------------------------
# Entrypoint Execution
# -----------------------------------------------------------------
if ([string]::IsNullOrWhiteSpace($Action) -or ($Action -in "menu", "interactive")) {
    Start-MenuLoop
} else {
    Invoke-WorkspaceAction -TargetAction $Action -Arguments $ExtraArgs
}
