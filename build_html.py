"""Build index.html with application data embedded (works without a server)."""

import json
from pathlib import Path

DIR = Path(__file__).parent
DATA_FILE = DIR / "Resume Data.txt"
OUTPUT = DIR / "index.html"

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Job Application Tracker</title>
  <style>
    :root {
      --bg: #0f1419;
      --surface: #1a2332;
      --border: #2d3a4d;
      --text: #e7ecf3;
      --muted: #8b9cb3;
      --accent: #3b82f6;
      --green: #22c55e;
      --yellow: #eab308;
      --red: #ef4444;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: "Segoe UI", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 2rem;
      max-width: 1100px;
      margin: 0 auto;
    }

    header { margin-bottom: 2rem; }

    h1 { font-size: 1.75rem; font-weight: 600; margin-bottom: 0.25rem; }

    .subtitle { color: var(--muted); font-size: 0.95rem; }

    .stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 1rem;
      margin-bottom: 2rem;
    }

    .stat {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1rem;
    }

    .stat-value { font-size: 1.75rem; font-weight: 700; color: var(--accent); }
    .stat-label {
      font-size: 0.8rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    .toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
      margin-bottom: 1.5rem;
      align-items: center;
    }

    input, select {
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 0.5rem 0.75rem;
      border-radius: 6px;
      font-size: 0.9rem;
    }

    input { flex: 1; min-width: 200px; }

    table {
      width: 100%;
      border-collapse: collapse;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
    }

    th, td {
      text-align: left;
      padding: 0.75rem 1rem;
      border-bottom: 1px solid var(--border);
    }

    th {
      background: rgba(0, 0, 0, 0.2);
      font-size: 0.75rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
    }

    tr:last-child td { border-bottom: none; }
    tr:hover td { background: rgba(59, 130, 246, 0.05); }

    .badge {
      display: inline-block;
      padding: 0.2rem 0.6rem;
      border-radius: 999px;
      font-size: 0.75rem;
      font-weight: 600;
    }

    .status-Active { background: rgba(59, 130, 246, 0.2); color: var(--accent); }
    .status-Under\\ Review { background: rgba(234, 179, 8, 0.2); color: var(--yellow); }
    .status-Rejected { background: rgba(239, 68, 68, 0.2); color: var(--red); }

    .fit-high { color: var(--green); font-weight: 600; }
    .fit-mid { color: var(--yellow); }

    .empty { text-align: center; padding: 3rem; color: var(--muted); }

    .footer {
      margin-top: 2rem;
      padding: 1rem;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.85rem;
      color: var(--muted);
    }
  </style>
</head>
<body>
  <header>
    <h1>Job Application Tracker</h1>
    <p class="subtitle">Sorted by date · newest first</p>
  </header>

  <div class="stats" id="stats"></div>

  <div class="toolbar">
    <input type="search" id="search" placeholder="Search company, role, notes…">
    <select id="statusFilter">
      <option value="">All statuses</option>
      <option value="Active">Active</option>
      <option value="Under Review">Under Review</option>
      <option value="Rejected">Rejected</option>
    </select>
  </div>

  <table>
    <thead>
      <tr>
        <th>Company</th>
        <th>Role</th>
        <th>Applied</th>
        <th>Status</th>
        <th>Fit</th>
        <th>Odds</th>
        <th>Notes</th>
      </tr>
    </thead>
    <tbody id="tbody"></tbody>
  </table>

  <div class="footer">
    Data from <code>Resume Data.txt</code>. After editing, run
    <code>python serve.py</code> to refresh this page.
  </div>

  <script>
    const applications = __DATA__;

    function fitClass(score) {
      if (score == null) return "";
      if (score >= 8) return "fit-high";
      if (score >= 6.5) return "fit-mid";
      return "";
    }

    function render() {
      const search = document.getElementById("search").value.toLowerCase();
      const statusFilter = document.getElementById("statusFilter").value;

      const filtered = applications
        .filter((a) => !statusFilter || a.status === statusFilter)
        .filter((a) => {
          if (!search) return true;
          return [a.company, a.role, a.notes].join(" ").toLowerCase().includes(search);
        })
        .sort((a, b) => (b.dateApplied || "").localeCompare(a.dateApplied || ""));

      const counts = {};
      applications.forEach((a) => { counts[a.status] = (counts[a.status] || 0) + 1; });

      document.getElementById("stats").innerHTML = [
        { label: "Total", value: applications.length },
        { label: "Active", value: counts["Active"] || 0 },
        { label: "Under Review", value: counts["Under Review"] || 0 },
        { label: "Rejected", value: counts["Rejected"] || 0 },
        { label: "High Fit (8+)", value: applications.filter((a) => (a.fitScore || 0) >= 8).length },
      ].map((s) => `
        <div class="stat">
          <div class="stat-value">${s.value}</div>
          <div class="stat-label">${s.label}</div>
        </div>
      `).join("");

      const tbody = document.getElementById("tbody");
      if (filtered.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="empty">No applications match.</td></tr>';
        return;
      }

      tbody.innerHTML = filtered.map((a) => {
        const statusClass = "status-" + (a.status || "").replace(/ /g, "\\ ");
        return `
          <tr>
            <td><strong>${esc(a.company)}</strong></td>
            <td>${esc(a.role)}</td>
            <td>${esc(a.dateApplied || "—")}</td>
            <td><span class="badge ${statusClass}">${esc(a.status)}</span></td>
            <td class="${fitClass(a.fitScore)}">${a.fitScore != null ? a.fitScore.toFixed(1) : "—"}</td>
            <td>${a.interviewOdds != null ? a.interviewOdds.toFixed(1) : "—"}</td>
            <td>${esc(a.notes || "")}</td>
          </tr>
        `;
      }).join("");
    }

    function esc(str) {
      const d = document.createElement("div");
      d.textContent = str || "";
      return d.innerHTML;
    }

    document.getElementById("search").addEventListener("input", render);
    document.getElementById("statusFilter").addEventListener("change", render);
    render();
  </script>
</body>
</html>
"""


def build() -> Path:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    apps = data["applications"] if isinstance(data, dict) else data
    html = TEMPLATE.replace("__DATA__", json.dumps(apps))
    OUTPUT.write_text(html, encoding="utf-8")
    return OUTPUT


if __name__ == "__main__":
    path = build()
    print(f"Built {path} ({len(json.loads(DATA_FILE.read_text(encoding='utf-8'))['applications'])} applications)")
