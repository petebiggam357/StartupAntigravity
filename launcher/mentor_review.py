#!/usr/bin/env python3
"""Self-contained Mentor Review Round-Trip (Export -> Annotate -> Import) for Startup Antigravity.

Zero external dependencies (Python 3.10+ stdlib only).
"""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def build_mentor_review_packet(workspace: Path) -> str:
    """Compile a standalone, offline HTML review packet for FI mentors & advisors."""
    ws = workspace.resolve()
    state = _load_json(ws / ".startup" / "state.json", {})
    assumptions_raw = _load_json(ws / ".startup" / "assumptions.json", [])
    assumptions = assumptions_raw if isinstance(assumptions_raw, list) else assumptions_raw.get("assumptions", []) if isinstance(assumptions_raw, dict) else []
    deck = _load_json(ws / "pitch-deck" / "deck.json", {})
    slides = deck.get("slides", []) if isinstance(deck, dict) else []

    company = str(state.get("companyName") or ws.name)
    stage = str(state.get("stage") or "idea")
    pitch = str(state.get("fiOneSentencePitch") or state.get("oneSentencePitch") or "Not set yet.")
    metrics = state.get("metrics") or {}
    mrr = float(metrics.get("mrrUsd", 0) or 0)
    gm = float(metrics.get("grossMarginPct", 0) or 0)
    cash = float(metrics.get("cashOnHandUsd", 0) or 0)
    burn = float(metrics.get("monthlyBurnUsd", 0) or 0)

    esc_company = html.escape(company)
    esc_stage = html.escape(stage)
    esc_pitch = html.escape(pitch)
    payload_json = json.dumps(
        {
            "companyName": company,
            "stage": stage,
            "slides": [
                {
                    "index": idx + 1,
                    "id": str(s.get("id") or f"slide-{idx + 1}"),
                    "headline": str(s.get("headline") or ""),
                    "bullets": [
                        (f"{b.get('label', '')}: {b.get('text', '')}".strip(": ") if isinstance(b, dict) else str(b))
                        for b in (s.get("bullets") or [])
                    ],
                    "notes": str(s.get("notes") or ""),
                }
                for idx, s in enumerate(slides)
                if isinstance(s, dict)
            ],
            "assumptions": [
                {
                    "id": str(a.get("id") or f"A-{idx + 1}"),
                    "statement": str(a.get("statement") or a.get("assumption") or ""),
                    "status": str(a.get("status") or "HYPOTHESIS"),
                }
                for idx, a in enumerate(assumptions)
                if isinstance(a, dict)
            ],
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{esc_company} — Mentor Review Packet</title>
  <style>
    :root {{ --bg:#020617; --surface:#0f172a; --card:#1e293b; --border:#334155; --text:#f8fafc; --muted:#94a3b8; --accent:#10b981; --amber:#f59e0b; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }}
    .wrap {{ max-width:980px; margin:0 auto; padding:28px 20px 72px; }}
    header {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:22px; margin-bottom:20px; }}
    .pill {{ display:inline-block; padding:3px 10px; border-radius:999px; background:#064e3b; color:#6ee7b7; font-size:11px; font-weight:700; text-transform:uppercase; }}
    h1 {{ margin:10px 0 6px; font-size:28px; }}
    .pitch {{ background:#020617; border-left:3px solid var(--accent); padding:10px 14px; border-radius:8px; color:#e2e8f0; margin:12px 0; }}
    .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; margin-top:12px; }}
    .kpi {{ background:#020617; border:1px solid var(--border); border-radius:10px; padding:10px 12px; }}
    .kpi span {{ display:block; font-size:11px; color:var(--muted); text-transform:uppercase; }}
    .kpi strong {{ font-size:18px; color:var(--accent); }}
    .card {{ background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:18px; margin-bottom:14px; }}
    .grid2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; }}
    label {{ display:grid; gap:4px; font-size:12px; font-weight:700; color:var(--muted); }}
    input, select, textarea {{ width:100%; padding:9px 11px; border-radius:8px; border:1px solid var(--border); background:#020617; color:var(--text); font-size:13px; font-family:inherit; }}
    .btn {{ background:var(--accent); color:#022c22; border:0; padding:11px 18px; border-radius:10px; font-weight:800; font-size:14px; cursor:pointer; }}
    .btn:hover {{ filter:brightness(1.08); }}
    .bullet-list {{ margin:6px 0 10px 18px; color:#cbd5e1; font-size:13px; }}
    .bar {{ position:sticky; bottom:16px; display:flex; justify-content:space-between; align-items:center; gap:12px; background:#0f172a; border:1px solid var(--accent); border-radius:12px; padding:12px 16px; margin-top:24px; box-shadow:0 10px 30px rgba(0,0,0,.5); }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <span class="pill">Startup Antigravity • Mentor Review Packet • {esc_stage}</span>
      <h1>{esc_company}</h1>
      <div class="pitch">{esc_pitch}</div>
      <div class="kpis">
        <div class="kpi"><span>MRR</span><strong>${mrr:,.0f}</strong></div>
        <div class="kpi"><span>Gross Margin</span><strong>{gm:.0f}%</strong></div>
        <div class="kpi"><span>Cash on Hand</span><strong>${cash:,.0f}</strong></div>
        <div class="kpi"><span>Monthly Burn</span><strong>${burn:,.0f}</strong></div>
      </div>
    </header>

    <section class="card">
      <h2 style="margin:0 0 12px;font-size:18px;">1. Reviewer Details &amp; Overall Score</h2>
      <div class="grid2">
        <label>Your Name<input id="rv-name" placeholder="e.g. Jane Doe (FI Mentor)" /></label>
        <label>Role / Affiliation<input id="rv-role" placeholder="e.g. Founder Institute Mentor / Seed Angel" /></label>
        <label>FI Execution Score (1.0 – 5.0)<input id="rv-score" type="number" min="1" max="5" step="0.1" value="3.5" /></label>
      </div>
      <label style="margin-top:12px;">Top 3 Action Items for Next 7 Days (one per line)
        <textarea id="rv-actions" rows="3" placeholder="1. Validate $299/mo pricing with 5 paying pilot PACTs&#10;2. Tighten Slide 3 headline to <= 10 words&#10;3. Cut unverified TAM assumptions"></textarea>
      </label>
    </section>

    <section id="slides-section">
      <h2 style="font-size:18px;margin:20px 0 10px;">2. Pitch Deck Slide Feedback</h2>
      <div id="slides-list"></div>
    </section>

    <section id="assumptions-section">
      <h2 style="font-size:18px;margin:20px 0 10px;">3. Riskiest Assumptions Audit</h2>
      <div id="assumptions-list"></div>
    </section>

    <div class="bar">
      <div style="font-size:13px;color:var(--muted);">When finished, export your review JSON and send it back to the founder to import directly into Startup Antigravity Studio.</div>
      <button class="btn" onclick="exportReviewJson()">Export Mentor Review (.json)</button>
    </div>
  </div>

  <script>
    const PACKET = {payload_json};
    function esc(s) {{
      return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }}
    function renderPacket() {{
      const sl = document.getElementById('slides-list');
      if (!PACKET.slides.length) {{
        sl.innerHTML = '<div class="card" style="color:var(--muted);">No slides found in pitch-deck/deck.json yet.</div>';
      }} else {{
        sl.innerHTML = PACKET.slides.map((s, i) => `
          <div class="card">
            <div style="display:flex;justify-content:space-between;gap:8px;align-items:center;flex-wrap:wrap;">
              <strong>Slide ${{s.index}}: ${{esc(s.headline)}}</strong>
              <select id="sl-status-${{i}}" style="width:auto;">
                <option value="approved">Approved</option>
                <option value="needs_proof" selected>Needs Proof</option>
                <option value="rewrite">Rewrite</option>
              </select>
            </div>
            ${{s.bullets.length ? '<ul class="bullet-list">' + s.bullets.map(b => '<li>' + esc(b) + '</li>').join('') + '</ul>' : ''}}
            ${{s.notes ? '<div style="font-size:12px;color:var(--muted);margin-bottom:8px;"><em>Speaker Notes:</em> ' + esc(s.notes) + '</div>' : ''}}
            <textarea id="sl-comment-${{i}}" rows="2" placeholder="Mentor feedback for Slide ${{s.index}}..."></textarea>
          </div>
        `).join('');
      }}

      const al = document.getElementById('assumptions-list');
      if (!PACKET.assumptions.length) {{
        al.innerHTML = '<div class="card" style="color:var(--muted);">No assumptions logged in .startup/assumptions.json yet.</div>';
      }} else {{
        al.innerHTML = PACKET.assumptions.map((a, i) => `
          <div class="card">
            <div style="display:flex;justify-content:space-between;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px;">
              <strong>[${{esc(a.status)}}] ${{esc(a.statement)}}</strong>
              <select id="as-status-${{i}}" style="width:auto;">
                <option value="validated">Looks Validated</option>
                <option value="test_first" selected>Test Before Building</option>
                <option value="high_risk">High Risk / Kill</option>
              </select>
            </div>
            <textarea id="as-comment-${{i}}" rows="2" placeholder="Suggested 48-hour experiment or critique..."></textarea>
          </div>
        `).join('');
      }}
    }}

    function exportReviewJson() {{
      const slideComments = PACKET.slides.map((s, i) => ({{
        slideIndex: s.index,
        slideId: s.id,
        headline: s.headline,
        status: document.getElementById('sl-status-' + i)?.value || 'needs_proof',
        comment: (document.getElementById('sl-comment-' + i)?.value || '').trim()
      }})).filter(c => c.comment || c.status !== 'needs_proof');

      const assumptionComments = PACKET.assumptions.map((a, i) => ({{
        assumptionId: a.id,
        statement: a.statement,
        status: document.getElementById('as-status-' + i)?.value || 'test_first',
        comment: (document.getElementById('as-comment-' + i)?.value || '').trim()
      }})).filter(c => c.comment || c.status !== 'test_first');

      const topActions = (document.getElementById('rv-actions').value || '')
        .split('\\n').map(x => x.trim()).filter(Boolean).slice(0, 10);

      const out = {{
        schemaVersion: '1.0',
        companyName: PACKET.companyName,
        reviewerName: (document.getElementById('rv-name').value || 'Anonymous Mentor').trim(),
        reviewerRole: (document.getElementById('rv-role').value || 'Advisor / Mentor').trim(),
        reviewedAt: new Date().toISOString(),
        overallScore: Math.max(1, Math.min(5, parseFloat(document.getElementById('rv-score').value) || 3.5)),
        topActions,
        slideComments,
        assumptionComments
      }};

      const blob = new Blob([JSON.stringify(out, null, 2)], {{ type: 'application/json' }});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      const slug = (PACKET.companyName || 'startup').toLowerCase().replace(/[^a-z0-9]+/g, '-');
      a.download = 'mentor-review-' + slug + '.json';
      a.click();
    }}

    renderPacket();
  </script>
</body>
</html>
"""


def validate_mentor_review_payload(payload: Any) -> dict[str, Any]:
    """Validate an imported Mentor Review JSON object strictly."""
    if not isinstance(payload, dict):
        raise ValueError("Mentor review must be a JSON object.")
    reviewer_name = str(payload.get("reviewerName") or "").strip()
    if not reviewer_name:
        raise ValueError("'reviewerName' is required.")
    if len(reviewer_name) > 120:
        raise ValueError("'reviewerName' exceeds 120 characters.")

    reviewer_role = str(payload.get("reviewerRole") or "Mentor / Advisor").strip()[:120]
    try:
        score = float(payload.get("overallScore", 3.5))
    except (TypeError, ValueError) as exc:
        raise ValueError("'overallScore' must be numeric (1.0 - 5.0).") from exc
    if not (1.0 <= score <= 5.0):
        raise ValueError("'overallScore' must be between 1.0 and 5.0.")

    raw_actions = payload.get("topActions") or []
    if not isinstance(raw_actions, list):
        raise ValueError("'topActions' must be a list of strings.")
    top_actions = [str(x).strip()[:400] for x in raw_actions if str(x).strip()][:15]

    raw_slides = payload.get("slideComments") or []
    if not isinstance(raw_slides, list):
        raise ValueError("'slideComments' must be a list.")
    slide_comments: list[dict[str, Any]] = []
    for item in raw_slides[:50]:
        if not isinstance(item, dict):
            continue
        slide_comments.append(
            {
                "slideIndex": int(item.get("slideIndex", 0) or 0),
                "slideId": str(item.get("slideId") or "")[:64],
                "headline": str(item.get("headline") or "")[:200],
                "status": str(item.get("status") or "needs_proof")[:32],
                "comment": str(item.get("comment") or "").strip()[:1000],
            }
        )

    raw_assumptions = payload.get("assumptionComments") or []
    if not isinstance(raw_assumptions, list):
        raise ValueError("'assumptionComments' must be a list.")
    assumption_comments: list[dict[str, Any]] = []
    for item in raw_assumptions[:50]:
        if not isinstance(item, dict):
            continue
        assumption_comments.append(
            {
                "assumptionId": str(item.get("assumptionId") or "")[:64],
                "statement": str(item.get("statement") or "")[:300],
                "status": str(item.get("status") or "test_first")[:32],
                "comment": str(item.get("comment") or "").strip()[:1000],
            }
        )

    return {
        "schemaVersion": "1.0",
        "companyName": str(payload.get("companyName") or "")[:120],
        "reviewerName": reviewer_name,
        "reviewerRole": reviewer_role,
        "reviewedAt": str(payload.get("reviewedAt") or datetime.now(timezone.utc).isoformat())[:64],
        "overallScore": round(score, 2),
        "topActions": top_actions,
        "slideComments": slide_comments,
        "assumptionComments": assumption_comments,
    }


def load_mentor_reviews(workspace: Path) -> list[dict[str, Any]]:
    data = _load_json(workspace / ".startup" / "mentor_reviews.json", {"reviews": []})
    if isinstance(data, list):
        return data
    return list(data.get("reviews", [])) if isinstance(data, dict) else []


def import_mentor_review(workspace: Path, payload: Any) -> dict[str, Any]:
    """Validate and append a mentor review into `.startup/mentor_reviews.json`."""
    cleaned = validate_mentor_review_payload(payload)
    sdir = workspace / ".startup"
    sdir.mkdir(parents=True, exist_ok=True)
    reviews = load_mentor_reviews(workspace)
    cleaned["id"] = f"rev-{len(reviews) + 1:03d}"
    reviews.append(cleaned)
    out_file = sdir / "mentor_reviews.json"
    out_file.write_text(json.dumps({"reviews": reviews}, indent=2), encoding="utf-8")
    return {"ok": True, "review": cleaned, "totalReviews": len(reviews), "path": str(out_file)}
