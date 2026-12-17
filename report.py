"""Standalone decision report. Escape all evidence at the HTML sink."""
from collections import Counter
from html import escape


def decision(status, subject, evidence, action, owner, **metrics):
    if status not in {"hold", "review", "clear"}:
        raise ValueError("Unexpected status")
    return dict(status=status, subject=subject, evidence=evidence, action=action,
                owner=owner, metrics=metrics)


def render(report):
    rows = report["decisions"]
    counts = Counter(r["status"] for r in rows)
    cards = "".join(f'<button data-filter="{k}">{k.title()} <b>{counts[k]}</b></button>'
                    for k in ("hold", "review", "clear"))
    entries = []
    for row in rows:
        status = row["status"]
        subject, evidence, action, owner = (escape(str(row[k])) for k in
                                           ("subject", "evidence", "action", "owner"))
        metrics = "".join(f"<dt>{escape(k.replace('_',' '))}</dt><dd>{escape(str(v))}</dd>"
                          for k, v in row["metrics"].items())
        entries.append(f"""<details data-state="{status}"><summary><span>{status}</span>
            <strong>{subject}</strong><small>{owner}</small></summary>
            <div><h3>Evidence</h3>{evidence}<dl>{metrics}</dl>
            <h3>Next decision</h3>{action}</div></details>""")
    return PAGE.replace("Detection Engineering Platform", escape(report["project"])).replace(
        "@HASH@", escape(report["input_sha256"])).replace("@CARDS@", cards).replace("@ROWS@", "\n".join(entries))


PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Detection Engineering Platform · Decisions</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1090px;padding:4vw;background:#f2f5f7;color:#173049;font:16px/1.55 system-ui}
header{background:#102942;color:white;border-radius:16px;padding:clamp(20px,4vw,44px)}
h1{font-size:clamp(26px,4vw,46px);line-height:1.08;letter-spacing:-.04em;margin:.45em 0}
header small{color:#89e3d8;font-weight:650;letter-spacing:.16em}
nav{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0}
input,button{border:1px solid #bccdd8;padding:11px 16px;border-radius:9px;background:white;color:inherit;font:inherit}
button{cursor:pointer;flex:auto}button[aria-pressed=true]{background:#075b5b;color:white}
input{flex:2;min-width:170px}b{padding-left:8px}details{border-radius:12px;margin:10px 0;background:white;border:1px solid #dde5e9}
summary,details div{padding:18px 24px;overflow-wrap:anywhere}summary{cursor:pointer}summary small{float:right;color:#4c6578}
details div{padding-top:0;border-top:1px solid #e2e9ef}span{display:inline-block;width:85px;text-transform:uppercase;font:bold 13px monospace;color:#975208}
[data-state=hold] span{color:#a33643}[data-state=clear] span{color:#127366}
h3,dt{font-size:12px;color:#3b586b;text-transform:uppercase;letter-spacing:.08em;margin-bottom:4px}
dl{display:grid;grid-template-columns:minmax(120px,1fr) 3fr;gap:5px}dd{font-family:monospace;margin:0}
footer{overflow-wrap:anywhere;font-size:13px;margin-top:30px;color:#4c6578}
@media(max-width:650px){summary small{display:block;float:none}summary strong{display:block}}
section{overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;background:white}
th,td{padding:12px;text-align:left;border-bottom:1px solid #d1dce3}
thead{background:#105854;color:white}tbody th{font-weight:550}
li{margin-bottom:12px}section small{color:#4c6578}h2{margin:24px 0 8px}
@media(max-width:550px){table{table-layout:fixed;font-size:14px}th,td{padding:8px}
thead th:first-child{width:42%}dl{display:block}dd{overflow-wrap:anywhere}}
@media print{nav,output{display:none}tr,li,details{break-inside:avoid}}
</style>
<header><small>JOÃO MELO &nbsp; / &nbsp; SECURITY ENGINEERING</small><h1>Detection Engineering Platform</h1>
Offline report · Select a row to inspect evidence and next steps.</header>
<nav aria-label="Filter"><button data-filter="all">All</button>@CARDS@
<input type="search" aria-label="Search evidence" placeholder="Search evidence or team"></nav>
<output aria-live="polite"></output><main>@ROWS@</main>
<footer>Input SHA-256 · @HASH@<p>Hold = stop or escalate · Review = needs judgment · Clear = meets this check only.</p></footer>
<script>
const buttons=document.querySelectorAll('button'), entries=[...document.querySelectorAll('details')];
const search=document.querySelector('input');
let active='all';
function refresh() {
  for(const b of buttons) b.setAttribute('aria-pressed',String(b.dataset.filter===active));
  for(const row of entries) row.hidden=(active!=='all' && row.dataset.state!==active) ||
    !row.textContent.toLowerCase().includes(search.value.trim().toLowerCase());
  document.querySelector('output').textContent=entries.filter(r=>!r.hidden).length+' of '+entries.length+' decisions';
}
for(const b of buttons) b.onclick=()=>{active=b.dataset.filter;refresh()};
search.oninput=refresh;refresh();
</script></html>"""
