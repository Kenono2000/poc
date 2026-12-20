"""Embedded FastAPI web dashboard for SkillGuard."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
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
    .tabs { display: flex; flex-wrap: wrap; gap: 6px; }
    .tab { background: var(--card); color: var(--muted); border: 1px solid var(--border); padding: 6px 12px; border-radius: 6px; font-size: 0.82rem; font-weight: 600; cursor: pointer; }
    .tab.active { background: rgba(6,182,212,0.15); color: var(--accent); border-color: var(--accent); }
    .filters { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    input[type="search"] { background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 6px 10px; border-radius: 6px; font-size: 0.82rem; width: 240px; outline: none; }
    input[type="search"]:focus { border-color: var(--accent); }
    select { background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 6px 8px; border-radius: 6px; font-size: 0.82rem; outline: none; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
    .table-wrap { max-height: calc(100vh - 175px); overflow-y: auto; }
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
    .scope-plugin { color: #c084fc; font-weight: 600; }
    .scope-builtin { color: var(--muted); font-weight: 600; }
    .muted { color: var(--muted); }
    .sub { color: var(--muted); font-size: 0.76rem; margin-top: 3px; }
    button.refresh { background: var(--accent); color: #080c14; border: none; padding: 5px 12px; border-radius: 6px; font-weight: 600; cursor: pointer; font-size: 0.8rem; }
    button.refresh:disabled { opacity: 0.6; cursor: default; }
    .link { background: none; border: none; color: var(--text); font: inherit; cursor: pointer; text-align: left; padding: 0; }
    .link:hover { color: var(--accent); text-decoration: underline; }
    .bar { background: #0b111c; border: 1px solid var(--border); border-radius: 4px; height: 8px; width: 100%; overflow: hidden; }
    .bar > span { display: block; height: 100%; background: var(--accent); }
    .bar.critical > span { background: var(--crit); }
    .bar.warning > span { background: var(--warn); }
    .bar.ok > span { background: var(--ok); }
    .auto { display: flex; align-items: center; gap: 5px; font-size: 0.78rem; color: var(--muted); }
    .banner { display: none; margin-bottom: 10px; padding: 8px 12px; border-radius: 6px; font-size: 0.8rem; background: rgba(239,68,68,0.15); border: 1px solid rgba(239,68,68,0.4); color: #fecaca; }
    .banner.show { display: block; }
    .modal { display: none; position: fixed; inset: 0; background: rgba(2,6,12,0.72); z-index: 10; padding: 4vh 4vw; }
    .modal.show { display: block; }
    .modal-card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; max-width: 860px; margin: 0 auto; max-height: 90vh; overflow-y: auto; padding: 16px 18px; }
    .modal-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; }
    .modal-card h2 { font-size: 1rem; color: var(--accent); word-break: break-word; }
    .modal-card pre { white-space: pre-wrap; word-break: break-word; background: #0b111c; border: 1px solid var(--border); border-radius: 6px; padding: 12px; font-size: 0.78rem; line-height: 1.45; margin-top: 10px; }
    .kv { font-size: 0.8rem; margin: 3px 0; word-break: break-word; }
  </style>
</head>
<body>
  <header>
    <h1>SkillGuard — Skill &amp; Conflict Monitor</h1>
    <div class="stats">
      <div class="stat">Skills: <strong id="s-count">-</strong></div>
      <div class="stat">Tokens: <strong id="t-count">-</strong></div>
      <div class="stat">Conflicts: <strong id="c-count">-</strong></div>
      <div class="stat">Predictions: <strong id="p-count">-</strong></div>
      <div class="stat">Updated: <strong id="updated">-</strong></div>
      <label class="auto"><input type="checkbox" id="auto-refresh" /> Auto-refresh (10s)</label>
      <button class="refresh" id="refresh-btn" onclick="loadData()">Refresh</button>
    </div>
  </header>
  <div id="banner" class="banner"></div>
  <div class="toolbar">
    <div class="tabs">
      <button class="tab active" data-tab="conflicts" onclick="setTab('conflicts')">Conflicts (<span id="tab-c">0</span>)</button>
      <button class="tab" data-tab="predictions" onclick="setTab('predictions')">Predictions (<span id="tab-p">0</span>)</button>
      <button class="tab" data-tab="skills" onclick="setTab('skills')">Skills (<span id="tab-s">0</span>)</button>
      <button class="tab" data-tab="matrix" onclick="setTab('matrix')">Matrix (<span id="tab-m">0</span>)</button>
      <button class="tab" data-tab="scorecards" onclick="setTab('scorecards')">Risk Scorecards (<span id="tab-r">0</span>)</button>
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
  <div id="modal" class="modal" onclick="if (event.target === this) closeModal()">
    <div class="modal-card">
      <div class="modal-head">
        <h2 id="modal-title"></h2>
        <button class="refresh" onclick="closeModal()">Close</button>
      </div>
      <div id="modal-meta"></div>
      <pre id="modal-body"></pre>
    </div>
  </div>
  <script>
    let state = { skills: [], conflicts: [], predictions: [], scorecards: [], matrix: [], total_tokens: 0, token_budget: 0, generated_at: '' };
    let activeTab = 'conflicts';
    let refreshTimer = null;

    function esc(s) {
      return String(s ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }

    function fmt(n) {
      return Number(n || 0).toLocaleString();
    }

    function pct(value) {
      return Math.round(Number(value || 0) * 100) + '%';
    }

    function riskClass(score) {
      if (score >= 70) return 'critical';
      if (score >= 40) return 'warning';
      return 'ok';
    }

    function setTab(tab) {
      activeTab = tab;
      document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
      const sel = document.getElementById('filter-select');
      if (tab === 'skills') {
        sel.innerHTML = '<option value="all">All Scopes</option><option value="project">Project</option><option value="global">Global</option><option value="plugin">Plugin</option><option value="builtin">Built-in</option>';
      } else if (tab === 'matrix') {
        sel.innerHTML = '<option value="all">Any similarity</option><option value="0.25">Similarity &ge; 25%</option><option value="0.5">Similarity &ge; 50%</option><option value="0.75">Similarity &ge; 75%</option>';
      } else if (tab === 'scorecards') {
        sel.innerHTML = '<option value="all">All Severities</option><option value="critical">Critical</option><option value="warning">Warning</option><option value="info">Info</option>';
      } else {
        sel.innerHTML = '<option value="all">All Severities</option><option value="critical">Critical</option><option value="warning">Warning</option><option value="info">Info</option>';
      }
      document.getElementById('search-input').placeholder = tab === 'matrix'
        ? 'Filter by skill or shared keyword...'
        : tab === 'scorecards'
          ? 'Filter by skill or issue...'
          : 'Filter by name, target, or message...';
      render();
    }

    function skillName(id) {
      const found = state.skills.find(s => s.id === id);
      return found ? found.name : id;
    }

    function render() {
      const q = document.getElementById('search-input').value.trim().toLowerCase();
      const f = document.getElementById('filter-select').value;
      const head = document.getElementById('tbl-head');
      const body = document.getElementById('tbl-body');

      if (activeTab === 'conflicts') {
        head.innerHTML = '<tr><th style="width:95px">Severity</th><th style="width:155px">Type</th><th style="width:24%">Skills</th><th>Explanation &amp; resolution</th></tr>';
        const rows = state.conflicts.filter(c =>
          (f === 'all' || c.severity === f) &&
          (!q || c.type.toLowerCase().includes(q) || c.involvedSkills.join(', ').toLowerCase().includes(q) || c.explanation.toLowerCase().includes(q) || c.suggestedResolution.toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(c => '<tr><td><span class="badge ' + esc(c.severity) + '">' + esc(c.severity) + '</span></td><td>' + esc(c.type) + '</td><td title="' + esc(c.involvedSkills.join(', ')) + '">' + c.involvedSkills.map(id => '<button class="link" data-id="' + esc(id) + '" onclick="showSkill(this.dataset.id)">' + esc(skillName(id)) + '</button>').join('<br>') + '</td><td>' + esc(c.explanation) + '<div class="sub"><strong>Fix:</strong> ' + esc(c.suggestedResolution) + '</div></td></tr>').join('')
          : '<tr><td colspan="4" style="color:var(--ok)">No matching conflicts.</td></tr>';
      } else if (activeTab === 'predictions') {
        head.innerHTML = '<tr><th style="width:95px">Severity</th><th style="width:70px">Risk</th><th style="width:175px">Type</th><th style="width:22%">Target</th><th>Details</th></tr>';
        const rows = state.predictions.filter(p =>
          (f === 'all' || p.severity === f) &&
          (!q || p.issueType.toLowerCase().includes(q) || p.target.toLowerCase().includes(q) || p.message.toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(p => '<tr><td><span class="badge ' + esc(p.severity) + '">' + esc(p.severity) + '</span></td><td>' + esc(p.riskScore) + '</td><td>' + esc(p.issueType) + '</td><td>' + (state.skills.some(s => s.id === p.target) ? '<button class="link" data-id="' + esc(p.target) + '" onclick="showSkill(this.dataset.id)">' + esc(p.target) + '</button>' : esc(p.target)) + '</td><td>' + esc(p.message) + '<div class="sub"><strong>Fix:</strong> ' + esc(p.suggestion) + '</div></td></tr>').join('')
          : '<tr><td colspan="5" style="color:var(--ok)">No matching predictions.</td></tr>';
      } else if (activeTab === 'skills') {
        head.innerHTML = '<tr><th style="width:90px">Scope</th><th style="width:70px">Priority</th><th style="width:22%">Name</th><th style="width:80px">Tokens</th><th style="width:95px">Guardrail</th><th>Description</th></tr>';
        const rows = state.skills.filter(s =>
          (f === 'all' || s.scope === f) &&
          (!q || s.name.toLowerCase().includes(q) || s.frontmatter.description.toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(s => '<tr><td><span class="scope-' + esc(s.scope) + '">' + esc(s.scope) + '</span></td><td>' + esc(s.priority) + '</td><td><button class="link" data-id="' + esc(s.id) + '" onclick="showSkill(this.dataset.id)"><strong>' + esc(s.name) + '</strong></button></td><td>' + fmt(s.metrics.token_count) + '</td><td><span class="badge ' + (s.has_negative_guardrail ? 'ok' : 'info') + '">' + (s.has_negative_guardrail ? 'yes' : 'no') + '</span></td><td title="' + esc(s.frontmatter.description) + '">' + esc(s.frontmatter.description) + '</td></tr>').join('')
          : '<tr><td colspan="6" style="color:var(--muted)">No matching skills.</td></tr>';
      } else if (activeTab === 'matrix') {
        head.innerHTML = '<tr><th style="width:28%">Skill A</th><th style="width:28%">Skill B</th><th style="width:150px">Similarity</th><th>Shared keywords</th></tr>';
        const min = f === 'all' ? 0 : Number(f);
        const rows = state.matrix.filter(m =>
          m.similarity >= min &&
          (!q || m.a.toLowerCase().includes(q) || m.b.toLowerCase().includes(q) || m.sharedKeywords.join(' ').toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(m => '<tr><td>' + esc(m.a) + '</td><td>' + esc(m.b) + '</td><td><div class="bar ' + riskClass(m.similarity * 100) + '"><span style="width:' + Math.round(m.similarity * 100) + '%"></span></div><div class="sub">' + pct(m.similarity) + '</div></td><td>' + esc(m.sharedKeywords.join(', ')) + '</td></tr>').join('')
          : '<tr><td colspan="4" style="color:var(--ok)">No overlapping skill pairs.</td></tr>';
      } else {
        head.innerHTML = '<tr><th style="width:15%">Skill</th><th style="width:95px">Severity</th><th style="width:180px">Risk score</th><th>Issues</th><th style="width:110px">Findings</th></tr>';
        const rows = state.scorecards.filter(c =>
          (f === 'all' || c.severity === f) &&
          (!q || c.skillId.toLowerCase().includes(q) || c.issues.join(' ').toLowerCase().includes(q))
        );
        body.innerHTML = rows.length
          ? rows.map(c => '<tr><td>' + (state.skills.some(s => s.id === c.skillId) ? '<button class="link" data-id="' + esc(c.skillId) + '" onclick="showSkill(this.dataset.id)">' + esc(c.skillId) + '</button>' : esc(c.skillId)) + '</td><td><span class="badge ' + esc(c.severity) + '">' + esc(c.severity) + '</span></td><td><div class="bar ' + riskClass(c.riskScore) + '"><span style="width:' + Math.min(100, c.riskScore) + '%"></span></div><div class="sub">' + esc(c.riskScore) + '/100</div></td><td>' + (c.issues.length ? c.issues.map(i => '<span class="badge info" style="margin:1px">' + esc(i) + '</span>').join(' ') : '<span class="muted">none</span>') + '</td><td class="muted">' + esc(c.conflictCount) + ' conflicts, ' + esc(c.predictionCount) + ' predictions</td></tr>').join('')
          : '<tr><td colspan="5" style="color:var(--muted)">No matching scorecards.</td></tr>';
      }
    }

    function showSkill(id) {
      const s = state.skills.find(skill => skill.id === id);
      if (!s) return;
      document.getElementById('modal-title').textContent = s.name + ' (' + s.scope + ')';
      const deps = [...(s.frontmatter.dependencies || []), ...(s.detected_dependencies || [])];
      document.getElementById('modal-meta').innerHTML =
        '<div class="kv"><strong>ID:</strong> ' + esc(s.id) + '</div>' +
        '<div class="kv"><strong>Path:</strong> ' + esc(s.path) + '</div>' +
        '<div class="kv"><strong>Priority:</strong> ' + esc(s.priority) + ' &middot; <strong>Tokens:</strong> ' + fmt(s.metrics.token_count) + ' &middot; <strong>Imperatives:</strong> ' + fmt(s.metrics.imperative_count) + '</div>' +
        '<div class="kv"><strong>Description:</strong> ' + esc(s.frontmatter.description) + '</div>' +
        '<div class="kv"><strong>Triggers:</strong> ' + esc((s.frontmatter.triggers || []).join(', ') || 'none') + '</div>' +
        '<div class="kv"><strong>Dependencies:</strong> ' + esc(deps.length ? [...new Set(deps)].join(', ') : 'none') + '</div>';
      document.getElementById('modal-body').textContent = s.body || '';
      document.getElementById('modal').classList.add('show');
    }

    function closeModal() {
      document.getElementById('modal').classList.remove('show');
    }

    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') closeModal();
    });

    function setupAutoRefresh() {
      const checkbox = document.getElementById('auto-refresh');
      checkbox.addEventListener('change', () => {
        if (refreshTimer) { clearInterval(refreshTimer); refreshTimer = null; }
        if (checkbox.checked) refreshTimer = setInterval(loadData, 10000);
      });
    }

    async function loadData() {
      const btn = document.getElementById('refresh-btn');
      const banner = document.getElementById('banner');
      if (btn) { btn.disabled = true; btn.textContent = 'Refreshing...'; }
      try {
        const res = await fetch('/api/scan?t=' + Date.now(), { cache: 'no-store' });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        state = await res.json();
        state.scorecards = state.scorecards || [];
        state.matrix = state.matrix || [];
        banner.classList.remove('show');
        document.getElementById('s-count').textContent = state.skills.length;
        document.getElementById('t-count').textContent = fmt(state.total_tokens) + (state.token_budget ? ' / ' + fmt(state.token_budget) : '');
        document.getElementById('c-count').textContent = state.conflicts.length;
        document.getElementById('p-count').textContent = state.predictions.length;
        document.getElementById('tab-c').textContent = state.conflicts.length;
        document.getElementById('tab-p').textContent = state.predictions.length;
        document.getElementById('tab-s').textContent = state.skills.length;
        document.getElementById('tab-m').textContent = state.matrix.length;
        document.getElementById('tab-r').textContent = state.scorecards.length;
        document.getElementById('updated').textContent = state.generated_at ? state.generated_at.replace('T', ' ').replace('+00:00', ' UTC') : '-';
        setTab(activeTab);
      } catch (err) {
        console.error('SkillGuard refresh failed:', err);
        banner.textContent = 'Refresh failed: ' + err.message;
        banner.classList.add('show');
      } finally {
        if (btn) { btn.disabled = false; btn.textContent = 'Refresh'; }
      }
    }

    setupAutoRefresh();
    loadData();
  </script>
</body>
</html>"""


def create_app(
    project_dir: Path | None = None,
    project_dirs: list[Path] | None = None,
    token_budget: int = 15000,
    include_defaults: bool = True,
) -> FastAPI:
    """Create the embedded FastAPI application."""

    web_app = FastAPI(title="SkillGuard")

    def _scan() -> dict:
        skills = scan_skills(
            project_dir=project_dir,
            project_dirs=project_dirs,
            include_defaults=include_defaults,
        )
        return analyze(
            skills,
            token_budget=token_budget,
            project_dirs=project_dirs,
        ).to_dict()

    @web_app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return DASHBOARD_HTML

    @web_app.get("/api/scan")
    def api_scan() -> dict:
        return _scan()

    @web_app.get("/api/skill/{skill_id}")
    def api_skill(skill_id: str) -> dict:
        for skill in scan_skills(
            project_dir=project_dir,
            project_dirs=project_dirs,
            include_defaults=include_defaults,
        ):
            if skill.id == skill_id:
                return skill.to_dict()
        raise HTTPException(status_code=404, detail="Skill not found")

    @web_app.get("/healthz")
    def healthz() -> dict:
        return {"status": "ok"}

    return web_app
