"""Project the maintained Chapter 55 companion into both editions' shared site."""
import csv
from html import escape
from io import StringIO
import json
from pathlib import Path
import re
import shutil
import subprocess

SOURCE = Path(__file__).resolve().parents[1]/"assets/architecture"

PANELS = {
'EXPLORER':"""<section class="compare" id="compare">
<div class="cap">01 &nbsp; / &nbsp; Interactive atlas</div><h2>Read the blocks side by side</h2>
<p>Each letter marks a block or, for Nemotron, an operation slot, read left to right in rows of twenty. The letters show how the block mixes information across the sequence. The expert selection happens within the block.</p>
<div id="presets" class="flex"></div>
<div class="grid"><div class="panel"><label for="a" class="cap">A · Checkpoint</label><select id="a"></select><div id="pa"></div></div>
<div class="panel"><label for="b" class="cap">B · Checkpoint</label><select id="b"></select><div id="pb"></div></div></div>
<div class="flex"><label>Exact tokens <input type="number" id="exact" min="1" max="1048576" value="8192" step="1"></label>
<label><input id="bounded" type="checkbox" checked> Evict expired entries</label>
<a href="#loop">Set recurrent passes</a></div>
<p id="insight" aria-live="polite"></p>
<div class="flex"><a id="share" href="#compare">Link to pair</a><button id="export">Export comparison</button>
<label>Verify comparison <input type="file" accept=".json" id="import"></label></div>
<p id="message" role="status"></p><p id="result" aria-live="polite"></p>
<details><summary>Inspect all differences</summary><dl id="deltas"></dl></details>
<noscript>Enable JavaScript for the explorer. All chapter tables and calculations are available below.</noscript>
</section>""",
'CHART':"""<section id="depth"><div class="cap">02 &nbsp; / &nbsp; Size and depth</div><h2>How far does a billion weights go?</h2>
<p>Horizontal position is the reported or nominal size on a log scale. Vertical position is the number of distinct blocks. Hollow circles mark models with expert routing. Select a family to separate overlapping points.</p>
<label><input id="blocksOnly" type="checkbox"> Compare ordinary block counts only</label>
<div id="families" class="flex"></div><div class="scroll" id="chartWrap" role="region" tabindex="0" aria-label="Model size scatter plot"><svg id="plot" viewBox="0 0 920 352" role="img" aria-label="Parameter scale against block count. All coordinates are listed in the model index."></svg></div>
<h3>Stored versus active</h3><p>Both axes are logarithmic. Only explicit per-token activation labels enter this plot. Phase-specific and effective counts remain separate in the index.</p>
<div class="scroll" tabindex="0" role="region" aria-label="Activation plot"><svg id="active" viewBox="0 0 920 300" role="img" aria-label="Stored versus activated billions. Use the checkpoint index for exact values."></svg></div>
<p id="chartNote" aria-live="polite"></p><small>Identical points can overlap. Two entries without assigned sizes are omitted. Size conventions vary. The sample cannot establish a scaling law. See the <a href="#catalog">data table</a>.</small></section>""",
'MEMORY':"""<section id="memory"><div class="cap">03 &nbsp; / &nbsp; Cache lab</div><h2>When does the ranking flip?</h2>
<p>This separate illustration always uses Gemma 2 and 3 at 27B. Its slider can set the pair above. Exact pair inputs outside the slider stay in the comparison. One text sequence, 16 KV heads, 128 elements per head and two bytes per element. The slider stops at the shorter of the two nominal context limits. The payload allowance is 1,280 MiB.</p>
<label for="tokens">Tokens &nbsp;<output id="nTokens"></output></label><input type="range" id="tokens" min="512" max="8192" step="512" value="8192">
<label><input type="checkbox" id="evict" checked> Discard expired local entries</label><div class="grid" id="kvResult" aria-live="polite"></div></section>""",
'LOOP':"""<section id="loop"><div class="cap">04 &nbsp; / &nbsp; Shared weights</div><h2>Choose how many passes to buy</h2><p>Use the sliders for arithmetic scenarios. These counts assume complete passes through each loop. Five times as many blocks need not mean five times the latency.</p><div class="grid" id="loopResult"></div></section>""",
'CATALOG':"""<section id="catalog"><div class="cap">Index &nbsp; / &nbsp; All checkpoints</div><h2>Follow the timeline</h2>
<p>Filter by year. Each named comparison uses a design neighbor, which can be a parallel branch. A date can mark an announcement or service release. Weight availability needs separate evidence. Entries without a known day appear last within that year. Choose A or B to load a row into the comparison above. A dash means no figure is assigned here. The two numbers for DeepSeek-V4.1 refer to prefill and decode. Sizes are in billions.</p>
<div class="flex" id="years" role="group" aria-label="Generation year"></div><div class="flex"><input type="search" id="search" aria-label="Find checkpoints" placeholder="Search names or families"><select id="route" aria-label="Filter architecture"><option value="">All architectures</option><option value="moe">MoE</option><option value="dense">Dense FFN</option><option value="loops">Looped depth</option><option value="mixed">Multiple mixers</option></select><span id="nrows" role="status"></span></div>
<div class="scroll" role="region" aria-label="Checkpoint table" tabindex="0"><table><thead><tr><th>Checkpoint</th><th>Release</th><th>Size</th><th>Basis</th><th>Active</th><th>Blocks</th><th>Width</th><th>Top k / pool</th><th>Compare</th></tr></thead><tbody id="allrows"></tbody></table></div>
</section>"""}



def project_facts(text, data):
    """Inline reviewed numbers stay readable in Markdown. Reject drift before rendering."""
    import runpy
    api = runpy.run_path(str(SOURCE/"compare.py"))
    rows = api["catalog"](data)
    by_name = {name.split("/")[-1]:r for name,r in rows.items()}
    values = {}
    for name,r in by_name.items():
        for k,x in r.items():
            if type(x) in (float,int):
                values[name+"."+k] = f"{x:,}"
        for k in ("stored","selected"):
            n = api["matrices"](r,k=="selected")
            if n:
                values[name+"."+k] = f"{n/1e9:.3f}"
    def check(m):
        key,printed = m.groups()
        if values.get(key)!=printed:
            raise ValueError(f"{key} expected {values.get(key)}, read {printed}")
        return printed
    text = re.sub(r"<!--fact:([\w.-]+)-->(\d[\d,]*(?:\.\d+)?)",check,text)
    if "<!--fact:" in text or "Both declare eight local KV heads" in text:
        raise ValueError("Invalid architecture fact or obsolete dense KV comparison")
    table = ["| Text checkpoint | Blocks (local / global) | Local KV | Global KV | Shared KV layers | Other path | Publisher size |",
             "|---|---|---|---|---|---|---|"]
    for suffix in ("E2B","E4B","12B-it","26B-A4B-it","31B-it"):
        r = by_name["gemma-4-"+suffix]
        n = r["kv_heads"]
        g = api["field"](r,"global_kv_heads")
        branch = (f'{r["per_layer_embedding"]} per-layer input' if r["per_layer_embedding"] else
                  f'{r["shared_width"]:,} shared FFN' if r["pool"] else "Dense FFN")
        label = f'{r["headline_b"]}B'
        if r["effective_b"]:
            label += f' with embeddings, {r["effective_b"]}B effective'
        if r["active_b"]:
            label += f', {r["active_b"]}B active'
        table.append(f'| [{r["id"]}]({r["config"]}) | {r["blocks"]} ({r["counts"]["L"]} / {r["counts"]["G"]}) '
                     f'| {n} × {r["head_dim"]} | {g["value"]} × {r["global_dim_override"]}'
                     f'{" inherited count" if g["basis"]=="inherited" else ""} | {r["kv_shared_layers"]} '
                     f'| {branch} | [{label}]({r["card"]}) |')
    diagrams = []
    for key in ("gemma-3-12b-pt","gemma-4-12B-it"):
        r = by_name[key]
        g = api["field"](r,"global_kv_heads")["value"]
        diagrams.append(f'<div><strong>{key}</strong><br>Local · {r["kv_heads"]} × {r["head_dim"]}'
                        f'<br>↓ × 5<br><b>Global · {g} × {r["global_dim_override"] or r["head_dim"]}</b>'
                        f'<br>Repeat × {r["counts"]["G"]}</div>')
    text = text.replace("<!--BRANCHES-->",'<div class="branch-pair">'+"".join(diagrams)+'</div>')
    return text.replace("<!--GEMMA4-->","\n".join(table))


def project(site, files):
    dest = site/"architecture"
    for name in ("layers.json","sources.json","compare.py"):
        files.write(dest/name,(SOURCE/name).read_text(encoding="utf8"))
    data = json.loads(files.text(dest/"layers.json"))
    ledger = json.loads(files.text(dest/"sources.json"))
    rows = data["models"]
    csv_data = StringIO()
    writer = csv.DictWriter(csv_data,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    index = []
    for row in rows:
        writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()})
        ref = row["config"] or row["references"][0]
        index.append(f'<p><a href="{escape(ref)}">{escape(row["id"])}</a> · {row["release_date"] or row["year"]} · '
                     f'{str(row["headline_b"])+"B" if row["headline_b"] else "size unassigned"} · {row["blocks"]} {"operation slots" if "B" in row["pattern"] else "blocks"} · '
                     f'{escape(row["basis"])} · {escape(row["method"])}<br><code>{row["pattern"]}</code><br>'
                     f'{escape(row["note"])}</p>')
    files.write(dest/"layers.csv",csv_data.getvalue())
    text = (SOURCE/"chapter.md").read_text(encoding="utf8")
    text = project_facts(text,data)
    text = re.sub(r'\]\[ref-([^\]]+)\]',lambda m:']('+ledger[m[1]]["url"]+')',text)
    command = ["quarto","pandoc"] if shutil.which("quarto") else ["pandoc"]
    body = subprocess.run(command+["-f","gfm","-t","html5","--wrap=none"],input=text,
                          text=True,capture_output=True,check=True,timeout=60).stdout
    body = re.sub(r'<table[^>]*>', '<div class="scroll" role="region" aria-label="Comparison table" tabindex="0"><table>',
                  body).replace("</table>","</table></div>")
    for name,html in PANELS.items():
        marker = "<!--"+name+"-->"
        if body.count(marker)!=1:
            raise ValueError("Missing architecture panel "+name)
        body = body.replace(marker,html)
    body += '<h2>Reading order and sources</h2><p>'+" · ".join(k+" = "+v for k,v in data["legend"].items())+'</p>'
    body += '<div id="listing">'+"".join(index)+'</div>'
    import runpy
    api = runpy.run_path(str(SOURCE/"compare.py"))
    data["projections"] = {r["id"]:api["profile"](r) for r in rows}
    data["rank"] = api["RANK"]
    page = (SOURCE/"layout.in").read_text(encoding="utf8").replace("@@COUNT@@",str(len(rows)))
    page = page.replace("@@BODY@@",body).replace("@@JS@@",(SOURCE/"explorer.js").read_text(encoding="utf8"))
    files.write(dest/"index.html",page.replace("@@DATA@@",json.dumps(data,ensure_ascii=False).replace("<","\\u003c")))
