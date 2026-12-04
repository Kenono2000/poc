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
    .\poc\run.ps1 api             # Run FastAPI backend (:8001)
    .\poc\run.ps1 ui              # Run Streamlit UI (:8501)
    .\poc\run.ps1 mcp             # Run FastMCP Gateway
    .\poc\run.ps1 mcp-ui          # Run FastMCP Inspector / Evaluate UI (Local Testing)
    .\poc\run.ps1 mcp-eval-ui     # Run FastMCP Evaluate UI (interactive tool evaluation)
    .\poc\run.ps1 test            # Run offline pytest suite (130 tests)
    .\poc\run.ps1 ingest          # Run document ingestion pipeline
    .\poc\run.ps1 studio          # Launch Abyssium Studio Vite dev server (:5173)
    .\poc\run.ps1 build           # Build Abyssium Studio production bundle
    .\poc\run.ps1 lint            # Run Abyssium Studio ESLint validation
    .\poc\run.ps1 ollama          # Run local Ollama AI session (deepseek-r1:8b)
    .\poc\run.ps1 activate        # Show Python venv activation command
    .\poc\run.ps1 clean           # Safely prune node_modules & pycache to clean c:\src and d:\src (excludes .venv)
    .\poc\run.ps1 ports           # Find and list all active listening ports and processes
    .\poc\run.ps1 stop-ports      # Shut down processes on active labeled 4-digit ports
    .\poc\run.ps1 setup           # Verify & install dependencies for Python and Node
    .\poc\run.ps1 help            # Display reference guide and available commands
    .\poc\run.ps1 start-all       # Auto-start API, Web App, MCP UI & Abyssium Studio
    .\poc\run.ps1 stop-all        # Stop all background jobs & shut down active ports
    .\poc\run.ps1 open-urls       # Open all active web dashboards in browser
    .\poc\run.ps1 healthz         # Run end-to-end automated health checks across services
    .\poc\run.ps1 status          # Overview of git, venv, docker, and active ports
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$Action = "",

    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$ExtraArgs
)

# Self-relaunch on file change: if run.ps1 was modified after this session started,
# start a fresh copy and exit so you always run the latest version.
$scriptFile = $PSCommandPath
if (-not $scriptFile) { $scriptFile = Join-Path $PSScriptRoot "run.ps1" }
if (-not $global:DSH_RunPs1_StartTime) { $global:DSH_RunPs1_StartTime = [DateTime]::Now }
$lastWrite = (Get-Item $scriptFile).LastWriteTime
if ($lastWrite -gt $global:DSH_RunPs1_StartTime) {
    Write-Host "run.ps1 was updated. Relaunching with latest version..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", $scriptFile -WorkingDirectory $PSScriptRoot
    exit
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

# Python venv detection
$VenvPython = Join-Path $WorkspaceRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    $LocalVenvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
    if (Test-Path $LocalVenvPython) { $VenvPython = $LocalVenvPython }
}
$VenvFastMcp = Join-Path $WorkspaceRoot ".venv\Scripts\fastmcp.exe"
$VenvMcp = Join-Path $WorkspaceRoot ".venv\Scripts\mcp.exe"
$VenvActivate = Join-Path $WorkspaceRoot ".venv\Scripts\Activate.ps1"
$PythonCmd = if (Test-Path $VenvPython) { $VenvPython } else { "python" }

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
    6274  = "Dev Service"
    6379  = "Redis Server"
    6790  = "Convex Backend Service"
    8000  = "FastMCP Gateway (enterprise-rag)"
    8001  = "FastAPI Gateway (enterprise-rag)"
    8080  = "HTTP Alternative / Proxy"
    8501  = "Streamlit UI (enterprise-rag)"
    8765  = "SkillGuard Web Dashboard (poc)"
    9090  = "Prometheus Server"
    11434 = "Ollama Local AI Server"
    16686 = "Jaeger Tracing UI"
}

# Processes to always skip from active inspection/shutdown
$GlobalSkipProcesses = @("system", "onedrive", "antigravity", "com.docker.backend", "wslrelay", "vpnkit", "docker", "dockerd", "docker-proxy")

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
        foreach ($procId in $pidList) {
            try {
                $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
                if ($proc -and $proc.Name) {
                    if ($procNames -notcontains $proc.Name) { $procNames += $proc.Name }
                }
            } catch {
                # Ignore
            }
        }

        $shouldSkip = $false
        if ($procNames.Count -gt 0) {
            $matchedSkips = @($procNames | Where-Object {
                $name = $_.ToLower()
                $GlobalSkipProcesses | Where-Object { $name -like "*$_*" }
            })
            if ($matchedSkips.Count -eq $procNames.Count) {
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
    "5"  = @{ Action = "api";              Category = "Main";        Desc = "Start FastAPI Backend (uvicorn on :8001)" }
    "6"  = @{ Action = "mcp-ui";           Category = "Main";        Desc = "Start FastMCP Inspector / Evaluate UI (Local Testing)" }
    "7"  = @{ Action = "mcp";              Category = "Main";        Desc = "Start FastMCP Gateway (python -m app.mcp --transport http --host 127.0.0.1 --port 8000)" }
    "8"  = @{ Action = "ports";            Category = "Main";        Desc = "Find and Display Active Labeled 4-Digit Ports" }
    "9"  = @{ Action = "status";           Category = "Main";        Desc = "Workspace Status, Ports, Git & Container Overview" }
    "10" = @{ Action = "skillguard-scan";  Category = "Main";        Desc = "Scan Discovered Global & Project Skills" }
    "11" = @{ Action = "skillguard-check"; Category = "Main";        Desc = "Check Skill Conflicts & Predict Problems" }
    "12" = @{ Action = "skillguard-ui";    Category = "Main";        Desc = "Launch SkillGuard Web Dashboard (:8765)" }

    "13" = @{ Action = "open-urls";        Category = "Maintenance"; Desc = "Open Active Web Dashboards in Browser" }
    "14" = @{ Action = "healthz";          Category = "Maintenance"; Desc = "Run Automated Health Check on Running Services" }
    "15" = @{ Action = "test";             Category = "Maintenance"; Desc = "Run Pytest Suite (130 offline tests)" }
    "16" = @{ Action = "ingest";           Category = "Maintenance"; Desc = "Run Document Ingestion Pipeline" }
    "17" = @{ Action = "stop-ports";       Category = "Maintenance"; Desc = "Shut Down Active Processes from Option 8" }
    "18" = @{ Action = "activate";         Category = "Maintenance"; Desc = "Show Python venv Activation Command" }
    "19" = @{ Action = "clean";            Category = "Maintenance"; Desc = "Safely Prune node_modules & pycache to clean c:\src and d:\src" }
    "20" = @{ Action = "credits";          Category = "Maintenance"; Desc = "Check API Credit Balances for OpenAI, Gemini & OpenRouter" }
    "21" = @{ Action = "setup";            Category = "Maintenance"; Desc = "Verify & Install Python/Node Dependencies" }
    "22" = @{ Action = "help";             Category = "Maintenance"; Desc = "Display Reference Guide & Help" }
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
    Write-Host "  start-all, all     Auto-start FastAPI API, Streamlit Web App, FastMCP Inspector UI & Abyssium Studio (background jobs)"
    Write-Host "  stop-all, kill-all Stop all background jobs and shut down active labeled workspace ports"
    Write-Host "  open-urls, urls    Open all active workspace dashboards in default web browser"

    Write-Host "`nWorkspace Diagnostics & Health:" -ForegroundColor Green
    Write-Host "  status, st         Show git status, active listening ports, venv, and containers"
    Write-Host "  ports, active-ports Find and list active labeled 4-digit ports with process details"
    Write-Host "  healthz, health    Run automated HTTP health checks across running web services"

    Write-Host "`nEnterprise RAG Stack (enterprise-rag-pgvector-rbac):" -ForegroundColor Green
    Write-Host "  api, rag-api       Start FastAPI backend (uvicorn app.main:app on :8001)"
    Write-Host "  ui, streamlit      Start Streamlit UI (streamlit run streamlit_app.py on :8501)"
    Write-Host "  mcp, rag-mcp       Start FastMCP Gateway (python -m app.mcp --transport http --host 127.0.0.1 --port 8000)"
    Write-Host "  mcp-ui, inspector  Start FastMCP Inspector / Evaluate UI (local web testing)"
    Write-Host "  mcp-eval-ui        Start FastMCP Evaluate UI (alias for mcp-ui)"
    Write-Host "  test, rag-test     Run pytest test suite (accepts pytest args, e.g. -k rbac)"
    Write-Host "  ingest, rag-ingest Run data ingestion pipeline (python scripts/ingest.py)"

    Write-Host "`nAbyssium Studio (abyssium-studio):" -ForegroundColor Green
    Write-Host "  studio, web        Start Vite dev server (npm run dev on :5173)"
    Write-Host "  build              Build production bundle (npm run build)"
    Write-Host "  lint               Run ESLint validation (npm run lint)"

    Write-Host "`nOllama & AI Runtime:" -ForegroundColor Green
    Write-Host "  ollama             Run local DeepSeek model (deepseek-r1:8b --verbose)"

    Write-Host "`nWorkspace Maintenance:" -ForegroundColor Green
    Write-Host "  stop-ports, kill-ports Shut down active processes on labeled 4-digit ports (from option 5)"
    Write-Host "  activate           Show Python venv activation command"
    Write-Host "  clean              Safely prune node_modules & pycache to clean c:\src and d:\src (excludes .venv)"
    Write-Host "  setup              Verify & install dependencies for Python and Node projects"
    Write-Host "  credits            Check API credit balances for OpenAI, Gemini, and OpenRouter"
    Write-Host "  help, ?            Display this reference guide`n"
}

function Start-MenuLoop {
    $lastAction = $null
    while ($true) {
        Clear-Host
        Show-InteractiveMenu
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

        Invoke-WorkspaceAction -TargetAction $chosenAction -Arguments @()
        $lastAction = $chosenAction

        # Visual separator so the return-to-menu prompt stays clearly visible
        # even after a long report (e.g. status, healthz, credits, ports) that
        # fills the screen. Pressing Enter re-draws the menu (refreshes it).
        Write-Host "`n------------------------------------------------------------" -ForegroundColor DarkGray
        try {
            $resume = Read-Host "Press [Enter] to return to menu (or 'q' to quit)"
        } catch {
            break
        }
        $resume = $resume.Trim()
        if ([string]::IsNullOrWhiteSpace($resume)) { continue }
        if ($resume.ToLower() -in "q", "quit", "exit") {
            Write-Host "`nExiting Workspace Orchestrator. Goodbye!" -ForegroundColor Cyan
            break
        }
        # A direct command/option typed at the resume prompt runs immediately.
        # Guard against accidentally re-running the same action that just completed.
        if ($MenuItems.Contains($resume)) {
            $chosenAction = $MenuItems[$resume].Action
        } else {
            $chosenAction = $resume
        }
        if ($chosenAction -eq $lastAction) {
            Write-Host "Skipping repeat of '$chosenAction' (just ran). Press [Enter] for menu." -ForegroundColor DarkGray
            continue
        }
        $lastAction = $chosenAction
        Invoke-WorkspaceAction -TargetAction $chosenAction -Arguments @()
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
            8000  = "FastMCP Gateway (enterprise-rag)"
            8001  = "FastAPI Gateway (enterprise-rag)"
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
        Write-Host ""
    }

    # -------------------------------------------------------------
    # Enterprise RAG Stack
    # -------------------------------------------------------------
    { $_ -in "rag-api", "api" } {
        Show-Header "Starting FastAPI Gateway (Port 8001)" "Green"
        Write-Host "Docs: http://localhost:8001/docs" -ForegroundColor Cyan
        Write-Host "Health: http://localhost:8001/healthz | http://localhost:8001/readyz`n" -ForegroundColor DarkGray
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        $extra = ($ExtraArgs | ForEach-Object { "'$_'" }) -join " "
        Start-Process powershell -WorkingDirectory $workDir -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "& '$PythonCmd' -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload $extra"
        Write-Host "[OK] FastAPI Gateway launched in background window." -ForegroundColor Green
    }

    { $_ -in "rag-ui", "streamlit", "ui" } {
        Show-Header "Starting Streamlit UI (Port 8501)" "Green"
        Write-Host "URL: http://localhost:8501`n" -ForegroundColor Cyan
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        $extra = ($ExtraArgs | ForEach-Object { "'$_'" }) -join " "
        Start-Process powershell -WorkingDirectory $workDir -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "& '$PythonCmd' -m streamlit run streamlit_app.py --server.port 8501 --server.headless true --server.runOnSave true $extra"
        Write-Host "[OK] Streamlit UI launched in background window." -ForegroundColor Green
    }

    { $_ -in "rag-mcp", "mcp" } {
        Show-Header "Starting FastMCP Gateway (HTTP :8000)" "Green"
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        $extra = ($ExtraArgs | ForEach-Object { "'$_'" }) -join " "
        Start-Process powershell -WorkingDirectory $workDir -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "& '$PythonCmd' -m app.mcp --transport http --host 127.0.0.1 --port 8000 $extra"
        Write-Host "[OK] FastMCP Gateway launched in background window." -ForegroundColor Green
    }

    { $_ -in "rag-mcp-ui", "mcp-ui", "mcp-dev", "inspector", "mcp-inspector", "mcp-eval-ui", "mcp-evaluate-ui", "mcp-eval", "mcp-evaluate", "evaluate-ui", "eval-ui", "mcp evaluate ui", "mcp eval ui" } {
        Show-Header "Starting FastMCP Inspector & Evaluate UI (Local Testing)" "Green"
        Write-Host "Interactive UI for testing and evaluating FastMCP tools, schemas, and RBAC policies." -ForegroundColor Cyan
        Write-Host "Server Target: SDLC-Harness-Gateway (app/mcp/gateway.py:mcp)`n" -ForegroundColor DarkGray
        $workDir = "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        $extra = ($ExtraArgs | ForEach-Object { "'$_'" }) -join " "
        $mcpPortListening = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
        if (-not $mcpPortListening) {
            Start-Process powershell -WorkingDirectory $workDir -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "& '$PythonCmd' -m app.mcp --transport http --host 127.0.0.1 --port 8000"
            Write-Host "[OK] FastMCP Gateway (HTTP :8000) launched in background window." -ForegroundColor Green
            Start-Sleep -Seconds 2
        }
        $mcpCmd = "`$env:MCP_AUTO_OPEN_ENABLED = 'false'; npx -y @modelcontextprotocol/inspector http://127.0.0.1:8000/mcp $extra"
        Start-Process powershell -WorkingDirectory $workDir -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $mcpCmd
        Write-Host "[OK] FastMCP Inspector & Evaluate UI launched in background window." -ForegroundColor Green
    }

    { $_ -in "rag-test", "test" } {
        Show-Header "Running Pytest Test Suite" "Green"
        Push-Location "$WorkspaceRoot\enterprise-rag-pgvector-rbac"
        try {
            if ($ExtraArgs) {
                & $PythonCmd -m pytest @ExtraArgs
            } else {
                & $PythonCmd -m pytest -v
            }
        } finally {
            Pop-Location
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
        Start-Process powershell -WorkingDirectory $workDir -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "npm run dev"
        Write-Host "[OK] Abyssium Studio launched in background window." -ForegroundColor Green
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
        Write-Host "Starting: FastAPI API, Streamlit Web App, FastMCP Inspector UI, Abyssium Studio`n" -ForegroundColor DarkGray

        Invoke-WorkspaceAction -TargetAction "api" -Arguments @()
        Invoke-WorkspaceAction -TargetAction "ui" -Arguments @()
        Invoke-WorkspaceAction -TargetAction "mcp-ui" -Arguments @()
        Invoke-WorkspaceAction -TargetAction "studio" -Arguments @()

        Write-Host "All four services launched in separate console windows." -ForegroundColor Green
        Write-Host "  API:        http://localhost:8001" -ForegroundColor Cyan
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

        # 1. Stop all workspace services via stop-ports
        #    (services are launched with Start-Process, not registered as named PowerShell jobs,
        #     so port-based shutdown is the reliable path)
        Write-Host "Shutting down all active workspace service ports..." -ForegroundColor Cyan
        Invoke-WorkspaceAction -TargetAction "stop-ports" -Arguments @()

        # 2. Sweep orphaned service parent processes (e.g. powershell.exe parents of killed
        #    python/uvicorn/streamlit children that no longer hold a listening port)
        Write-Host "`nSweeping orphaned service processes..." -ForegroundColor Cyan
        $servicePatterns = @("app\.mcp", "uvicorn", "streamlit", "npm run dev")
        $orphaned = @()
        try {
            $procs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
                $cmd = $_.CommandLine
                if (-not $cmd) { $false }
                else {
                    $isService = $servicePatterns | Where-Object { $cmd -match $_ }
                    $isPowerShellOrPython = $_.Name -in @("powershell.exe", "python.exe")
                    $isPowerShellOrPython -and ($isService.Count -gt 0)
                }
            }
            foreach ($p in $procs) {
                $orphaned += [PSCustomObject]@{ Pid = $p.ProcessId; Name = $p.Name; Cmd = $p.CommandLine }
            }
        } catch {
            # Ignore CIM errors
        }

        $swept = 0
        foreach ($o in $orphaned) {
            try {
                Write-Host "  * Terminating orphaned $($o.Name) (PID $($o.Pid)) ..." -ForegroundColor Yellow
                cmd /c "taskkill /F /T /PID $($o.Pid)" 2>$null | Out-Null
                $rem = Get-Process -Id $o.Pid -ErrorAction SilentlyContinue
                if ($null -eq $rem) {
                    Write-Host "    [SUCCESS] terminated." -ForegroundColor Green
                    $swept++
                } else {
                    Stop-Process -Id $o.Pid -Force -ErrorAction SilentlyContinue
                    Write-Host "    [SUCCESS] terminated." -ForegroundColor Green
                    $swept++
                }
            } catch {
                Write-Host "    [WARNING] Failed to terminate PID $($o.Pid)" -ForegroundColor Red
            }
        }

        if ($swept -gt 0) {
            Write-Host "[OK] Swept $swept orphaned service process(es)." -ForegroundColor Green
        } else {
            Write-Host "No orphaned service processes found." -ForegroundColor DarkGray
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
            8001  = @{ Name = "FastAPI Swagger API Docs";        Url = "http://localhost:8001/docs" }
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
            @{ Name = "FastAPI Healthz";        Url = "http://localhost:8001/healthz"; Expected = 200 }
            @{ Name = "FastAPI Readyz";         Url = "http://localhost:8001/readyz";  Expected = 200 }
            @{ Name = "FastAPI OpenAPI Schema"; Url = "http://localhost:8001/docs";    Expected = 200 }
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
                ollama run deepseek-r1:8b --verbose
            }
        }
    }

    # -------------------------------------------------------------
    # Environment Activation Helper
    # -------------------------------------------------------------
    "activate" {
        $pocActivate = Join-Path $ScriptDir "activate.ps1"
        if (Test-Path $VenvActivate) {
            Write-Host "To activate the virtual environment in your current shell, execute:" -ForegroundColor Green
            Write-Host "  & `"$VenvActivate`"" -ForegroundColor Cyan
            Write-Host "Or invoke: . `"$pocActivate`"" -ForegroundColor Yellow
        } else {
            Write-Host "Virtual environment not found at $VenvActivate" -ForegroundColor Red
        }
    }

    # -------------------------------------------------------------
    # Cleanup Routine
    # -------------------------------------------------------------
    "clean" {
        Show-Header "Cleaning Workspace Artifacts" "Yellow"

        # Determine cleanup targets: the workspace root (d:\src) and c:\src (if it exists and differs).
        $CleanRoots = @($WorkspaceRoot)
        $Csrc = "c:\src"
        if ((Test-Path $Csrc) -and ($Csrc -ne $WorkspaceRoot)) {
            $CleanRoots += $Csrc
        }

        # 1. node_modules removal via poc script or fallback
        $removeNodeScript = Join-Path $ScriptDir "script\ps\_remove-node-modules.ps1"
        if (-not (Test-Path $removeNodeScript)) {
            $removeNodeScript = Join-Path $WorkspaceRoot "poc\script\ps\_remove-node-modules.ps1"
        }

        foreach ($root in $CleanRoots) {
            Write-Host "`nCleaning node_modules under $root..." -ForegroundColor Yellow
            if (Test-Path $removeNodeScript) {
                & $removeNodeScript -Path $root -Confirm:$false -Exclude '\\\.venv\\'
            } else {
                Write-Host "Pruning node_modules directories..." -ForegroundColor Yellow
                Get-ChildItem -Path $root -Recurse -Directory -Filter "node_modules" -ErrorAction SilentlyContinue |
                    Where-Object { $_.FullName -notmatch '\\\.venv\\' } |
                    ForEach-Object {
                        Write-Host "Removing $($_.FullName)..." -ForegroundColor DarkGray
                        Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
                    }
            }
        }

        # 2. Python __pycache__ (strictly preserving .venv)
        foreach ($root in $CleanRoots) {
            Write-Host "`nPurging __pycache__ under $root (excluding .venv)..." -ForegroundColor Yellow
            Get-ChildItem -Path $root -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
                Where-Object { $_.FullName -notmatch '\\\.venv\\' } |
                ForEach-Object {
                    Write-Host "Removing $($_.FullName)..." -ForegroundColor DarkGray
                    Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
                }
        }

        # 3. Pytest cache (strictly preserving .venv)
        foreach ($root in $CleanRoots) {
            Write-Host "`nPurging .pytest_cache under $root (excluding .venv)..." -ForegroundColor Yellow
            Get-ChildItem -Path $root -Recurse -Directory -Filter ".pytest_cache" -ErrorAction SilentlyContinue |
                Where-Object { $_.FullName -notmatch '\\\.venv\\' } |
                ForEach-Object {
                    Write-Host "Removing $($_.FullName)..." -ForegroundColor DarkGray
                    Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
                }
        }

        # 4. Vite dist output
        foreach ($root in $CleanRoots) {
            $studioDist = Join-Path $root "abyssium-studio\dist"
            if (Test-Path $studioDist) {
                Write-Host "`nRemoving $studioDist..." -ForegroundColor Yellow
                Remove-Item -Path $studioDist -Recurse -Force -ErrorAction SilentlyContinue
            }
        }

        Write-Host "`nWorkspace cleanup complete!" -ForegroundColor Green
    }

    # -------------------------------------------------------------
    # Shut Down Processes on Active Labeled Ports (from Option 17)
    # -------------------------------------------------------------
    { $_ -in "stop-ports", "kill-ports", "killports", "shutdown-ports" } {
        Show-Header "Shutting Down Processes from Option 17 (Active Labeled Ports)" "Yellow"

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
                    $targetPid = $procId
                    try {
                        $cimProc = Get-CimInstance Win32_Process -Filter "ProcessId = $procId" -ErrorAction SilentlyContinue
                        if ($cimProc -and $cimProc.ParentProcessId) {
                            $parentProc = Get-CimInstance Win32_Process -Filter "ProcessId = $($cimProc.ParentProcessId)" -ErrorAction SilentlyContinue
                            if ($parentProc -and $parentProc.CommandLine -and $parentProc.CommandLine -match 'uvicorn|watchfiles|fastmcp|streamlit') {
                                $targetPid = $parentProc.ProcessId
                            }
                        }
                    } catch {
                        # Ignore CIM lookup errors
                    }

                    $procName = "PID $targetPid"
                    try {
                        $proc = Get-Process -Id $targetPid -ErrorAction SilentlyContinue
                        if ($proc -and $proc.Name) { $procName = "$($proc.Name) (PID $targetPid)" }
                    } catch {
                        # Ignore
                    }

                    Write-Host "  * Terminating $procName on port $port ($serviceDesc)..." -ForegroundColor Yellow
                    cmd /c "taskkill /F /T /PID $targetPid" 2>$null | Out-Null
                    $rem = Get-Process -Id $targetPid -ErrorAction SilentlyContinue
                    if ($null -eq $rem) {
                        Write-Host "    [SUCCESS] Process tree $targetPid terminated." -ForegroundColor Green
                        $killedCount++
                    } else {
                        try {
                            Stop-Process -Id $targetPid -Force -ErrorAction Stop
                            Write-Host "    [SUCCESS] Process $targetPid terminated." -ForegroundColor Green
                            $killedCount++
                        } catch {
                            Write-Host "    [WARNING] Failed to terminate PID $targetPid : $($_.Exception.Message)" -ForegroundColor Red
                        }
                    }
                }
            }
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
    { $_ -in "credits", "balance", "billing" } {
        Show-Header "API Credit & Balance Summary (OpenAI, Gemini, OpenRouter)" "Cyan"
        
        # Load .env if present
        $envPath = Join-Path $WorkspaceRoot ".env"
        if (-not (Test-Path $envPath)) {
            $envPath = Join-Path $ScriptDir ".env"
        }
        if (Test-Path $envPath) {
            Get-Content $envPath | ForEach-Object {
                if ($_ -match '^\s*([^#\s][^=]*?)\s*=\s*(.*)\s*$') {
                    [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
                }
            }
        }

        Write-Host "Checking API credit balances and endpoint status...`n" -ForegroundColor DarkGray

        # 1. OpenRouter Credits
        if ($env:OPENROUTER_API_KEY) {
            try {
                $headers = @{ "Authorization" = "Bearer $($env:OPENROUTER_API_KEY)" }
                $res = Invoke-RestMethod -Uri "https://openrouter.ai/api/v1/credits" -Headers $headers -TimeoutSec 10 -ErrorAction Stop
                $total = $res.data.total_credits
                $usage = $res.data.total_usage
                $balance = $total - $usage
                Write-Host "  * OpenRouter  : " -NoNewline
                Write-Host "SUCCESS" -ForegroundColor Green -NoNewline
                Write-Host " | Remaining: `$$balance (Total: `$$total, Used: `$$usage)" -ForegroundColor White
                Write-Host "                  Dashboard: https://openrouter.ai/settings/credits" -ForegroundColor DarkGray
            } catch {
                Write-Host "  * OpenRouter  : " -NoNewline
                Write-Host "FAILED" -ForegroundColor Red -NoNewline
                Write-Host " ($($_))" -ForegroundColor DarkGray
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
            } catch {
                Write-Host "  * OpenAI      : " -NoNewline
                Write-Host "FAILED" -ForegroundColor Red -NoNewline
                Write-Host " ($($_))" -ForegroundColor DarkGray
            }
        } else {
            Write-Host "  * OpenAI      : [SKIPPED] OPENAI_API_KEY not found in environment." -ForegroundColor Yellow
        }

        # 3. Gemini / Google AI Studio Key Status & Billing reference
        if ($env:GOOGLE_API_KEY) {
            try {
                $uri = "https://generativelanguage.googleapis.com/v1beta/models?key=$($env:GOOGLE_API_KEY)"
                $res = Invoke-RestMethod -Uri $uri -Method Get -TimeoutSec 10 -ErrorAction Stop
                Write-Host "  * Gemini      : " -NoNewline
                Write-Host "ACTIVE" -ForegroundColor Green -NoNewline
                Write-Host " ($( $res.models.Count ) models available)" -ForegroundColor White
                Write-Host "                  Billing & Pricing: https://aistudio.google.com/billing?billing=01D53A-B8503A-AFFCEC" -ForegroundColor DarkGray
            } catch {
                Write-Host "  * Gemini      : " -NoNewline
                Write-Host "FAILED" -ForegroundColor Red -NoNewline
                Write-Host " ($($_))" -ForegroundColor DarkGray
            }
        } else {
            Write-Host "  * Gemini      : [SKIPPED] GOOGLE_API_KEY not found in environment." -ForegroundColor Yellow
        }

        Write-Host ""
    }

    # -------------------------------------------------------------
    # Environment Setup
    # -------------------------------------------------------------
    "setup" {
        Show-Header "Setting up Workspace Environment" "Green"

        # 1. Python Venv Verification
        if (-not (Test-Path $VenvPython)) {
            Write-Host "Creating Python virtual environment in .venv..." -ForegroundColor Yellow
            python -m venv (Join-Path $WorkspaceRoot ".venv")
        }
        Write-Host "[OK] Python venv ready: $VenvPython" -ForegroundColor Green

        # 2. Enterprise RAG Dependencies
        $reqFile = Join-Path $WorkspaceRoot "enterprise-rag-pgvector-rbac\requirements.txt"
        if (Test-Path $reqFile) {
            Write-Host "Installing/updating Python dependencies from requirements.txt..." -ForegroundColor Cyan
            & $PythonCmd -m pip install --upgrade pip
            & $PythonCmd -m pip install -r $reqFile
            Write-Host "[OK] Python requirements installed." -ForegroundColor Green
        }

        # 3. Abyssium Studio Dependencies
        $studioPkg = Join-Path $WorkspaceRoot "abyssium-studio\package.json"
        $studioModules = Join-Path $WorkspaceRoot "abyssium-studio\node_modules"
        if ((Test-Path $studioPkg) -and (-not (Test-Path $studioModules))) {
            Write-Host "Installing Abyssium Studio npm packages..." -ForegroundColor Cyan
            npm --prefix (Join-Path $WorkspaceRoot "abyssium-studio") install
            Write-Host "[OK] Abyssium Studio packages installed." -ForegroundColor Green
        }

        # 4. Environment (.env) checks
        $ragEnv = Join-Path $WorkspaceRoot "enterprise-rag-pgvector-rbac\.env"
        if (Test-Path $ragEnv) {
            Write-Host "[OK] Enterprise RAG .env is configured." -ForegroundColor Green
        } else {
            Write-Host "[WARN] Enterprise RAG .env is missing: $ragEnv" -ForegroundColor Yellow
        }

        Write-Host "`nWorkspace environment setup finished!" -ForegroundColor Green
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
        $pFlags = (Get-ChildItem -Path $srcParent -Directory | ForEach-Object { "-p '$($_.FullName)'" }) -join " "
        $sgPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
        if (-not (Test-Path $sgPython)) { $sgPython = $PythonCmd }
        $extra = ($Arguments | ForEach-Object { "'$_'" }) -join " "
        $cmd = "`$env:PYTHONPATH = '$PSScriptRoot\src'; & '$sgPython' -m skillguard.cli ui $pFlags $extra"
        Write-Host "Starting SkillGuard Dashboard in background window..." -ForegroundColor Green
        Write-Host "URL: http://127.0.0.1:8765`n" -ForegroundColor Cyan
        Start-Process powershell -WorkingDirectory $PSScriptRoot -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $cmd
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
