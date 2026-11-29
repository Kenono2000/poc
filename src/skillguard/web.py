"""Embedded FastAPI web dashboard for SkillGuard."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from skillguard.analyzer import analyze
from skillguard.scanner import scan_skills

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SkillGuard Dashboard</title>
  <style>
    :root { --bg: #080c14; --card: #0f1623; --hover: #162032; --border: #1e293b; --text: #e2e8f0; --muted: #94a3b8; --accent: #06b6d4; --warn: #f59e0b; --crit: #ef4444; --ok: #10b981; }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); padding: 14px 18px; line-height: 1.4; }
    header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; border-bottom: 1px solid var(--border); padding-bottom: 10px; margin-bottom: 12px; }
    h1 { font-size: 1.1rem; color: var(--accent); letter-spacing: 0.02em; }
    .stats { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-size: 0.82rem; }
    .stat { background: var(--card); border: 1px solid var(--border); padding: 4px 10px; border-radius: 6px; }
    .toolbar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; }
    .tabs { display: flex; gap: 6px; }
    .tab { background: var(--card); color: var(--muted); border: 1px solid var(--border); padding: 6px 12px; border-radius: 6px; font-size: 0.82rem; font-weight: 600; cursor: pointer; }
    .tab.active { background: rgba(6,182,212,0.15); color: var(--accent); border-color: var(--accent); }
    .filters { display: flex; gap: 8px; align-items: center; }
    input[type="search"] { background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 6px 10px; border-radius: 6px; font-size: 0.82rem; width: 240px; outline: none; }
    input[type="search"]:focus { border-color: var(--accent); }
    select { background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 6px 8px; border-radius: 6px; font-size: 0.82rem; outline: none; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
    .table-wrap { max-height: calc(100vh - 150px); overflow-y: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.82rem; table-layout: fixed; }
    th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }
    td { white-space: normal; word-break: break-word; }
    th { position: sticky; top: 0; background: #0b111c; color: var(--muted); font-weight: 600; z-index: 1; white-space: nowrap; }
    tr:hover td { background: var(--hover); }
    .badge { display: inline-block; padding: 2px 7px; border-radius: 4px; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; }
    .critical { background: rgba(239,68,68,0.18); color: var(--crit); }
    .warning { background: rgba(245,158,11,0.18); color: var(--warn); }
    .info { background: rgba(6,182,212,0.18); color: var(--accent); }
    .ok { background: rgba(16,185,129,0.18); color: var(--ok); }
    .scope-global { color: var(--accent); font-weight: 600; }
    .scope-project { color: var(--ok); font-weight: 600; }
    button.refresh { background: var(--accent); color: #080c14; border: none; padding: 5px 12px; border-radius: 6px; font-weight: 600; cursor: pointer; font-size: 0.8rem; }
  </style>
</head>
<body>
  <header>
    <h1>SkillGuard — Skill & Conflict Monitor</h1>
    <div class="stats">
      <div class="stat">Skills: <strong id="s-count">-</strong></div>
      <div class="stat">Tokens: <strong id="t-count">-</strong></div>
      <div class="stat">Conflicts: <strong id="c-count">-</strong></div>
      <div class="stat">Predictions: <strong id="p-count">-</strong></div>
      <button class="refresh" id="refresh-btn" onclick="loadData()">Refresh</button>
    </div>
  </header>
  <div class="toolbar">
    <div class="tabs">
      <button class="tab active" data-tab="conflicts" onclick="setTab('conflicts')">Conflicts (<span id="tab-c">0</span>)</button>
      <button class="tab" data-tab="predictions" onclick="setTab('predictions')">Predictions (<span id="tab-p">0</span>)</button>
      <button class="tab" data-tab="skills" onclick="setTab('skills')">Skills (<span id="tab-s">0</span>)</button>
    </div>
    <div class="filters">
      <select id="filter-select" onchange="render()">
        <option value="all">All</option>
      </select>
      <input type="search" id="search-input" placeholder="Filter by name, target, or message..." oninput="render()" />
    </div>
  </div>
  <div class="card">
    <div class="table-wrap">
      <table><thead id="tbl-head"></thead><tbody id="tbl-body"></tbody></table>
    </div>
  </div>
  <script>
    let state = { skills: [], conflicts: [], predictions: [], total_tokens: 0 };
    let activeTab = 'conflicts';

    function esc(s) {
      return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }

    function setTab(tab) {
      activeTab = tab;
      document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
      const sel = document.getElementById('filter-select');
      if (tab === 'skills') {
        sel.innerHTML = '<option value="all">All Scopes</option><option value="global">Global</option><option value="project">Project</option>';
      } else {
        sel.innerHTML = '<option value="all">All Severities</option><option value="critical">Critical</option><option value="warning">Warning</option><option value="info">Info</option>';
      }
      render();
    }

    function render() {
      const q = document.getElementById('search-input').value.trim().toLowerCase();
      const f = document.getElementById('filter-select').value;
      const head = document.getElementById('tbl-head');
      const body = document.getElementById('tbl-body');

      if (activeTab === 'conflicts') {
        head.innerHTML = '<tr><th style="width:95px">Severity</th><th style="width:150px">Type</th><th style="width:28%">Skills</th><th>Details</th></tr>';
        const rows = state.conflicts.filter(c =>
          (f === 'all' || c.severity === f) &&
          (!q || c.conflict_type.toLowerCase().includes(q) || c.skills.join(', ').toLowerCase().includes(q) || c.message.toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(c => `<tr><td><span class="badge ${esc(c.severity)}">${esc(c.severity)}</span></td><td>${esc(c.conflict_type)}</td><td title="${esc(c.skills.join(', '))}">${esc(c.skills.join(', '))}</td><td title="${esc(c.message)}">${esc(c.message)}</td></tr>`).join('')
          : '<tr><td colspan="4" style="color:var(--ok)">No matching conflicts.</td></tr>';
      } else if (activeTab === 'predictions') {
        head.innerHTML = '<tr><th style="width:95px">Severity</th><th style="width:70px">Risk</th><th style="width:28%">Target</th><th>Details</th></tr>';
        const rows = state.predictions.filter(p =>
          (f === 'all' || p.severity === f) &&
          (!q || p.target.toLowerCase().includes(q) || p.message.toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(p => `<tr><td><span class="badge ${esc(p.severity)}">${esc(p.severity)}</span></td><td>${esc(p.risk_score)}</td><td title="${esc(p.target)}">${esc(p.target)}</td><td title="${esc(p.message)}">${esc(p.message)}</td></tr>`).join('')
          : '<tr><td colspan="4" style="color:var(--ok)">No matching predictions.</td></tr>';
      } else {
        head.innerHTML = '<tr><th style="width:90px">Scope</th><th style="width:24%">Name</th><th style="width:85px">Tokens</th><th style="width:95px">Guardrail</th><th>Description</th></tr>';
        const rows = state.skills.filter(s =>
          (f === 'all' || s.scope === f) &&
          (!q || s.name.toLowerCase().includes(q) || s.description.toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(s => `<tr><td><span class="scope-${esc(s.scope)}">${esc(s.scope)}</span></td><td title="${esc(s.name)}"><strong>${esc(s.name)}</strong></td><td>${Number(s.token_count).toLocaleString()}</td><td><span class="badge ${s.has_negative_guardrail ? 'ok' : 'info'}">${s.has_negative_guardrail ? 'yes' : 'no'}</span></td><td title="${esc(s.description)}">${esc(s.description)}</td></tr>`).join('')
          : '<tr><td colspan="5" style="color:var(--muted)">No matching skills.</td></tr>';
      }
    }

    async function loadData() {
      const btn = document.getElementById('refresh-btn');
      if (btn) { btn.disabled = true; btn.textContent = 'Refreshing...'; }
      try {
        const res = await fetch('/api/scan?t=' + Date.now(), { cache: 'no-store' });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        state = await res.json();
        document.getElementById('s-count').textContent = state.skills.length;
        document.getElementById('t-count').textContent = Number(state.total_tokens).toLocaleString();
        document.getElementById('c-count').textContent = state.conflicts.length;
        document.getElementById('p-count').textContent = state.predictions.length;
        document.getElementById('tab-c').textContent = state.conflicts.length;
        document.getElementById('tab-p').textContent = state.predictions.length;
        document.getElementById('tab-s').textContent = state.skills.length;
        setTab(activeTab);
      } catch (err) {
        console.error('SkillGuard refresh failed:', err);
      } finally {
        if (btn) { btn.disabled = false; btn.textContent = 'Refresh'; }
      }
    }
    loadData();
  </script>
</body>
</html>"""


def create_app(project_dir: Path | None = None, project_dirs: list[Path] | None = None) -> FastAPI:
    """Create the embedded FastAPI application."""
    web_app = FastAPI(title="SkillGuard")

    @web_app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return DASHBOARD_HTML

    @web_app.get("/api/scan")
    def api_scan() -> dict:
        skills = scan_skills(project_dir=project_dir, project_dirs=project_dirs)
        return analyze(skills).to_dict()

    return web_app
