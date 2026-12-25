# DevOps Runbook
Local AI services, container deployment, PostgreSQL upgrades, Windows diagnostics, Python/Git/Flutter tooling, and scraping/ingestion pipelines.
**Table of Contents:**
- [1. Service Ports and Endpoints](#1-service-ports-and-endpoints)
- [2. Local AI Models and Containers](#2-local-ai-models-and-containers)
  - [2.1 Ollama Models](#21-ollama-models)
  - [2.2 Ollama Install, Run and Health Test](#22-ollama-install-run-and-health-test)
  - [2.3 PostgreSQL 17 with pgvector and CLI Connect](#23-postgresql-17-with-pgvector-and-cli-connect)
  - [2.4 Jaeger All-in-One](#24-jaeger-all-in-one)
  - [2.5 Open WebUI Update and Run](#25-open-webui-update-and-run)
  - [2.6 Open WebUI Volume Backup and Restore](#26-open-webui-volume-backup-and-restore)
  - [2.7 Docker WSL Disk Compaction](#27-docker-wsl-disk-compaction)
- [3. PostgreSQL Upgrade Runbook](#3-postgresql-upgrade-runbook)
- [4. Windows File Operations and Lock Diagnostics](#4-windows-file-operations-and-lock-diagnostics)
  - [4.1 Move and Force Delete](#41-move-and-force-delete)
  - [4.2 Isolate Locked Items](#42-isolate-locked-items)
  - [4.3 Find and Kill Locking Process](#43-find-and-kill-locking-process)
- [5. Environment, Python, Diagnostics, Git and Flutter](#5-environment-python-diagnostics-git-and-flutter)
  - [5.1 Environment and Junctions](#51-environment-and-junctions)
  - [5.2 Python with uv](#52-python-with-uv)
  - [5.3 System Diagnostics](#53-system-diagnostics)
  - [5.4 Git](#54-git)
  - [5.5 Flutter](#55-flutter)
- [6. Scraping, Ingestion and Firebase Pipeline](#6-scraping-ingestion-and-firebase-pipeline)
  - [6.1 Category List](#61-category-list)
  - [6.2 Scrape and Combine per Category](#62-scrape-and-combine-per-category)
  - [6.3 Ingest Combined JSON](#63-ingest-combined-json)
  - [6.4 PowerShell Profile Script](#64-powershell-profile-script)
## 1. Service Ports and Endpoints
| Service | Host Port | Key Endpoints / Notes |
| --- | --- | --- |
| Ollama API | `11434` | `/api/chat`, `/api/generate` (native); `/v1/chat/completions` (OpenAI-compatible); `http://localhost:11434` (Anthropic base) |
| PostgreSQL + pgvector | `5432` | Primary DB: `enterprise_rag` |
| Jaeger UI | `16686` | Tracing UI; also binds `4317`/`4318` (OTLP), `9411` (Zipkin), `14268`, `14250`, UDP `5775`/`6831`/`6832`/`5778` |
| Open WebUI | `3000` | Maps host `3000` → container `8080` |
## 2. Local AI Models and Containers
### 2.1 Ollama Models
| Model | Profile |
| --- | --- |
| `llama3.2:1b` | Fastest / ultra-lightweight |
| `phi:2.7b` | Low resource |
| `gemma:2b` | Compact / edge |
| `mistral:7b` | Balanced |
### 2.2 Ollama Install, Run and Health Test
```powershell
# Upgrade host & run Ollama container
winget upgrade Ollama.Ollama
docker run -d -v ollama:/root/.ollama -p 11434:11434 -e OLLAMA_HOST=0.0.0.0 --name ollama ollama/ollama
New-NetFirewallRule -DisplayName "Ollama Docker" -Direction Inbound -Protocol TCP -LocalPort 11434 -Action Allow
# Manage models & test endpoint
docker exec -it ollama ollama list
docker exec -it ollama ollama pull llama3.2:1b
$body = @{ model="llama3.2:1b"; messages=@(@{role="user"; content="Hello!"}); stream=$false } | ConvertTo-Json -Depth 5
(Invoke-RestMethod -Uri "http://localhost:11434/api/chat" -Method Post -Body $body -ContentType "application/json").message.content
```
### 2.3 PostgreSQL 17 with pgvector and CLI Connect
```powershell
docker run -d --name pgvector -e POSTGRES_USER=rag_user -e POSTGRES_PASSWORD=rag_password -e POSTGRES_DB=enterprise_rag -p 5432:5432 -v pgvector_data:/var/lib/postgresql/data pgvector/pgvector:pg17
psql -h localhost -p 5432 -U rag_user -d enterprise_rag
```
### 2.4 Jaeger All-in-One
```powershell
docker run -d --name jaeger -e COLLECTOR_ZIPKIN_HOST_PORT=:9411 -p 5775:5775/udp -p 6831:6831/udp -p 6832:6832/udp -p 5778:5778 -p 16686:16686 -p 4317:4317 -p 4318:4318 -p 14268:14268 -p 14250:14250 -p 9411:9411 jaegertracing/all-in-one:latest
```
### 2.5 Open WebUI Update and Run
```powershell
docker pull ghcr.io/open-webui/open-webui:main && docker stop open-webui && docker rm open-webui
docker run -d -p 3000:8080 -v open-webui:/app/backend/data --name open-webui --restart always ghcr.io/open-webui/open-webui:main
```
### 2.6 Open WebUI Volume Backup and Restore
```powershell
# Backup
docker run --rm -v open-webui:/volume -v "${PWD}:/backup" alpine tar -czf /backup/open-webui-backup.tar.gz -C /volume .
# Restore
docker run --rm -v open-webui:/volume -v "${PWD}:/backup" alpine sh -c "tar -xzf /backup/open-webui-backup.tar.gz -C /volume"
```
### 2.7 Docker WSL Disk Compaction
Requires Hyper-V; Windows Home edition uses `diskpart`.
```powershell
wsl --shutdown
Optimize-VHD -Path "D:\Docker\wsl\DockerDesktopWSL\disk\docker_data.vhdx" -Mode Full
```
## 3. PostgreSQL Upgrade Runbook
Upgrade path: PostgreSQL 17 → 18. Keep the legacy volume until verified.
| Step | Action | Command |
| --- | --- | --- |
| 1 | Start temp PG 17 | `docker run -d --name pg17-temp -e POSTGRES_USER=rag_user -e POSTGRES_PASSWORD=rag_password -p 5433:5432 -v pgvector_data:/var/lib/postgresql/data pgvector/pgvector:pg17` |
| 2 | Dump | `docker exec -t pg17-temp pg_dumpall -U rag_user > d:\src\backup_pg17.sql` |
| 3 | Validate header | `Get-Content d:\src\backup_pg17.sql -TotalCount 5` |
| 4 | Launch PG 18 | `docker run -d --name pgvector -e POSTGRES_USER=rag_user -e POSTGRES_PASSWORD=rag_password -e POSTGRES_DB=enterprise_rag -p 5432:5432 -v pgvector_data_v18:/var/lib/postgresql pgvector/pgvector:pg18` |
| 5 | Restore | `Get-Content d:\src\backup_pg17.sql \| docker exec -i pgvector psql -U rag_user -d enterprise_rag` |
| 6 | Verify | `docker exec -it pgvector psql -U rag_user -d enterprise_rag -c "SELECT version(); SELECT extversion FROM pg_extension WHERE extname = 'vector';"` |
| 7 | Cleanup | `docker rm -f pg17-temp` |
## 4. Windows File Operations and Lock Diagnostics
### 4.1 Move and Force Delete
```powershell
Move-Item -Path "C:\src" -Destination "D:"
Test-Path "D:\src"
Remove-Item -Path "C:\src" -Recurse -Force
```
### 4.2 Isolate Locked Items
Step out of the target path first.
```powershell
cd C:\
Get-ChildItem "C:\src" | ForEach-Object { try { Remove-Item $_.FullName -Recurse -Force -ErrorAction Stop } catch { Write-Host "LOCKED: $($_.FullName)" } }
```
### 4.3 Find and Kill Locking Process
GUI alternative: `resmon`.
```powershell
winget install Microsoft.Sysinternals.Handle
handle.exe -accepteula "C:\src"
Stop-Process -Id <PID> -Force
```
## 5. Environment, Python, Diagnostics, Git and Flutter
### 5.1 Environment and Junctions
```powershell
# NTFS junction
New-Item -ItemType Junction -Path "C:\Users\KenWong" -Target "C:\Users\Ken Wong"
```
- Known ComfyUI paths:
  - `C:\Users\Ken Wong\ComfyUI-Installs\ComfyUI\ComfyUI\custom_nodes`
  - `...\user\default\workflows`
- Cache environment variables:
  - `UV_CACHE_DIR` → `D:\uv-cache` (User)
  - `OLLAMA_MODELS` → `D:\AI_Models\Ollama` (User & Machine)
### 5.2 Python with uv
| Action | Command |
| --- | --- |
| Install dependencies | `uv pip install -r requirements.txt` |
| Locate interpreters | `uv python find` / `uv python find --system` |
| Initialize / import | `uv init --bare` / `uv add -r requirements.txt` |
| Daily management | `uv sync` \| `uv add <pkg>` \| `uv remove <pkg>` \| `uv run <cmd>` |
```powershell
# Test run
uv run --with pytest --with ruff python -m pytest --basetemp=.pytest_tmp -q --tb=short
```
### 5.3 System Diagnostics
```powershell
# Windows
Get-NetTCPConnection | Where-Object { $_.LocalPort -eq 8000 } | Select-Object LocalPort, OwningProcess
Get-Process | Sort-Object CPU -Descending | Select-Object -First 5 Name, Id, CPU
```
```bash
# Linux / macOS
lsof -i :3210
ps -eo pid,comm,%cpu --sort=-%cpu | head -n 6
```
### 5.4 Git
```bash
# Config & authorship
git config --global core.longpaths true
git commit --amend --reset-author --no-edit
# WSL permissions fix
sudo chown -R "$USER:$USER" . && sudo chmod -R u+rwX . && git reset --hard
# Reset / stash / inspect
git reset --hard HEAD
git clean -fd
git stash push -u -m "<msg>"
git stash pop
git status -sb
git log --oneline --graph -20
git remote -v
git branch -vv
```
### 5.5 Flutter
```bash
flutter pub get | flutter run -d chrome | flutter run -d web-server | flutter devices | flutter clean | flutter doctor
```
## 6. Scraping, Ingestion and Firebase Pipeline
### 6.1 Category List
```powershell
.\.venv\Scripts\Activate.ps1
$categories = @(
  # Leadership
  "leadership", "integrity-and-character", "servant-leadership", "compassion", "management/delegation", "team-building", "setting-organizational-goals", "leading-and-developing-people",
  # Marriage
  "marriage", "understanding-your-mate", "developing-a-healthy-sex-life", "recovering-after-an-affair", "dealing-with-in-laws", "developing-emotional-intimacy", "communication-and-conflict", "creating-boundaries",
  # Parenting
  "parenting", "orphans-/-foster-care", "cultural-influences-on-kids", "parenting-toddlers", "building-a-child-of-faith-and-character", "parenting-teens", "encouraging-your-child", "sibling-rivalry", "loving-your-stepchildren",
  # Women
  "women", "being-a-great-mom", "developing-friendships", "developing-self-esteem-and-body-image", "building-better-relationships", "dealing-with-conflict-(1)", "health-and-fitness-(1)", "overcoming-time-management-problems", "strengthening-your-marriage", "becoming-a-godly-woman",
  # Purpose
  "purpose", "recognizing-your-gifts-and-talents", "identifying-skills-and-passions", "success-to-significance", "overcoming-obstacles", "developing-a-vision", "why-your-purpose-is-important", "what-is-your-purpose",
  # Bible
  "bible", "old-testament", "the-life-and-letters-of-paul", "apologetics", "the-life-and-teachings-of-jesus", "new-testament", "theological-issues", "topical-bible-study",
  # Life Challenges
  "life-challenges", "anger", "depression", "emotional-self-control", "grief", "self-image", "addiction", "anxiety-and-worry",
  # Career
  "career", "finding-a-career", "balancing-work-and-life", "making-career-transitions", "understanding-your-career-personality-type", "dealing-with-difficult-people",
  # Adoption & Foster Care
  "adoption-&-foster-care", "health", "identity", "correcting", "advocating", "preparation", "connecting", "empowering",
  # Emerging Generation
  "emerging-generation", "managing-your-money", "fighting-social-injustice/missions", "developing-self-esteem-and-body-image-(1)", "overcoming-addictions", "dating-and-courtship-(1)", "college", "choosing-a-career", "developing-healthy-relationships", "sex-and-marriage",
  # Spiritual Growth
  "spiritual-growth", "growing-in-holiness", "faith-during-difficult-times", "spiritual-disciplines", "worship", "testimonies", "spiritual-gifts", "how-to-study-the-bible",
  # Money
  "money", "generosity", "investing", "budgeting", "saving", "tithing", "debt",
  # Prayer
  "prayer", "hindrances-to-effective-prayer", "learning-about-prayer", "strengthening-your-prayer-life", "dealing-with-unanswered-prayers", "praying-through-difficult-situations",
  # Personal Productivity
  "personal-productivity", "goal-setting", "maximizing-your-strengths", "time-management", "prioritization",
  # Men
  "men", "health-and-fitness", "leadership-at-home", "balancing-work-and-life-(1)", "loving-your-wife", "being-a-man-of-integrity", "leadership-in-the-workplace", "being-a-great-dad", "career/unemployment",
  # World View
  "world-view", "asia", "stewardship", "latin-america---caribbean", "africa", "fight-poverty", "advocacy", "middle-east---eastern-europe", "justice",
  # Evangelism and Outreach
  "evangelism-and-outreach", "service-projects", "evangelism", "missions",
  # Relationships
  "relationships", "loving-others", "understanding-personality-types", "divorce", "dating-and-courtship", "dealing-with-conflict", "singleness",
  # Children / Teens
  "children-/-teens", "children", "preschool", "teens"
)
```
### 6.2 Scrape and Combine per Category
```powershell
foreach ($cat in $categories) {
  $safeName = $cat -replace '[\/:*?"<>|]', '_'
  $urlFile = "C:/Users/Ken Wong/Downloads/temp/${safeName}_urls.txt"
  python D:\src\poc\script\py\idisciple_category_articles.py "https://www.idisciple.org/categories/$cat" -o $urlFile
  if (Test-Path $urlFile) {
    python D:\src\poc\script\py\url_scraper.py --urls-file $urlFile --history "C:/Users/Ken Wong/Downloads/temp/scrapped_urls.json" --out "C:/Users/Ken Wong/Downloads/output/${safeName}_combined.json"
  }
}
```
### 6.3 Ingest Combined JSON
```powershell
.\.venv\Scripts\Activate.ps1
Get-ChildItem "C:\Users\Ken Wong\Downloads\output\*.json" | ForEach-Object {
  python D:\src\enterprise-rag-pgvector-rbac\scripts\ingest.py $_.FullName --roles disciple
}
```
### 6.4 PowerShell Profile Script
Auto-activates `.venv` for selected folders and shows `(.venv) <full path>` in the prompt.
Installed at: `C:\Users\<user>\Documents\PowerShell\Microsoft.PowerShell_profile.ps1` (PowerShell 7)
and/or   `C:\Users\<user>\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1` (Windows PowerShell 5.1)

```powershell
# --- Auto-activate .venv for selected folders ---
$targetFolders = @('poc', 'enterprise-rag-pgvector-rbac', 'quality-gate')

# Remove previous handler if profile is reloaded
if ($global:__VenvLocationHandler) {
    $ExecutionContext.SessionState.InvokeCommand.LocationChangedAction =
        [Delegate]::Remove($ExecutionContext.SessionState.InvokeCommand.LocationChangedAction,
                            $global:__VenvLocationHandler)
}

$global:__VenvLocationHandler = [EventHandler[System.Management.Automation.LocationChangedEventArgs]] {
    $leaf    = Split-Path -Leaf $PWD.Path
    $wanted  = $targetFolders -contains $leaf
    $activate = Join-Path $PWD.Path '.venv\Scripts\Activate.ps1'
    $hasVenv = Test-Path -LiteralPath $activate

    if ($wanted -and $hasVenv) {
        $venvRoot = (Resolve-Path (Join-Path $PWD.Path '.venv')).Path
        if ($env:VIRTUAL_ENV -ne $venvRoot) {
            if (Get-Command deactivate -ErrorAction Ignore) { deactivate }
            Write-Host "Activating $venvRoot"
            & $activate
            # venv Activate.ps1 files wrap/override prompt; reassert ours
            if (Get-Command Set-VenvPrompt -ErrorAction Ignore) { Set-VenvPrompt }
        }
    }
    elseif ($env:VIRTUAL_ENV) {
        if (Get-Command deactivate -ErrorAction Ignore) {
            Write-Host "Deactivating $env:VIRTUAL_ENV"
            deactivate
        }
    }
}

$ExecutionContext.SessionState.InvokeCommand.LocationChangedAction = [Delegate]::Combine(
    $ExecutionContext.SessionState.InvokeCommand.LocationChangedAction,
    $global:__VenvLocationHandler
)

# --- Prompt helper: "(.venv) <FULL PATH>" (replaces the default prompt!) ---
# NOTE: defining a `prompt` function REPLACES PowerShell's built-in prompt,
#       so it must render the full path itself. It is re-applied after every
#       auto-activation because each venv's Activate.ps1 wraps/overrides the
#       prompt on its own (uv writes "(poc)", stdlib writes its own label).
function global:Set-VenvPrompt {
    function global:prompt {
        # (.venv) marker whenever a virtualenv is active
        $venvLabel = if ($env:VIRTUAL_ENV) { "`e[36m(.venv)`e[0m " } else { '' }

        # Full current path, coloured like the default PowerShell prompt
        $cwd = $ExecutionContext.SessionState.Path.CurrentLocation.ProviderPath

        # Result example:   (.venv) D:\src\poc>
        "$venvLabel`e[36m$cwd`e[0m$('>' * ($nestedPromptLevel + 1)) "
    }
}

# Apply immediately at startup
Set-VenvPrompt
```
