"""Present the pinned architecture guide without copying any weights."""
from collections import defaultdict,Counter
from html import escape as e
import csv,json
from urllib.parse import urlencode

import front


def install(out,book,ui):
    arch=out.parent/'architecture'
    data=json.loads((out/'calculator.json').read_bytes())
    rows=data['models']
    old=json.loads((out/'v1-models.json').read_bytes())['models']
    csvrows=list(csv.DictReader((arch/'layers.csv').open()))
    ids=[r['id'] for r in rows]
    if len(ids)!=len(set(ids)) or set(ids)!={r['id'] for r in old} or ids!=[r['id'] for r in csvrows]:
        raise ValueError('Unreconciled checkpoint set')
    groups=defaultdict(list)
    for r in rows:
        if len(r['pattern'])!=r['blocks'] or dict(Counter(r['pattern']))!=r['counts']:
            raise ValueError('Schedule mismatch '+r['id'])
        groups[r['family']].append(r)
    def link(a,b):
        return '/architecture/?'+e(urlencode(dict(v=2,a=a,b=b,tokens=8192,retention='bounded')))+'#compare'
    body=f'''<div class="trip u-verdict"><p class="u-kicker">Architecture · {data['as_of']}</p>
<h1>What changed between generations?</h1>
<p>Follow a family or choose a contrast. These {len(rows)} book records cover selected checkpoints. Publication gaps and missing measurements remain open. The revision pins a file. The date refers to release. Neither proves that weights are accessible or freely licensed.</p>'''
    for title,ask,a,b in [
        ('Gemma · Same depth','Both have 48 blocks. Which stores narrower global keys? Check the global KV head count as well as width.','google/gemma-3-12b-pt','google/gemma-4-12B-it'),
        ('Qwen · Same attention geometry','What changed in the feed-forward layers? Distinguish stored experts from those routed for one token.','Qwen/Qwen2-7B','Qwen/Qwen2-57B-A14B'),
        ('Recurrence · Reuse a block','Change the passes. Which count stays fixed? Compare a configured loop with an expected depth.','ByteDance/Ouro-2.6B','tomg-group-umd/huginn-0125')]:
        body+=f'<h2><a href="{link(a,b)}">{title}</a></h2><p>{ask}</p>'
    body+='''<h2>Family timelines</h2><p>PT means pretrained. IT indicates instruction tuning. A base checkpoint and its tuned variant can share a layout while behaving differently. Text-stack counts exclude vision and audio components unless the source explicitly includes them. Check the exact variant before comparing.</p>'''
    for family,entries in groups.items():
        body+=f'<details><summary>{e(family)} · {len(entries)}</summary>'
        prior=None
        for r in sorted(entries,key=lambda r:(str(r['release_date'] or r['year']),r['id'])):
            url=r['config'] or r['card'] or r['references'][0]
            date=r['release_date'] or f"{r['year']} · day unknown"
            body+=f'''<p id="model-{ids.index(r['id'])}">{date} · <strong>{e(r['id'])}</strong><br>
{r['blocks']} unique blocks · {r['applications']} applications ({r['execution']}) · {e(str(r['attention'] or 'attention unspecified'))}
<br><a href="{e(url)}">Source</a> · revision <code>{r['revision'][:10]}</code>'''
            if prior:body+=f' · <a href="{link(prior,r["id"])}">Compare with {e(prior.split("/")[-1])}</a>'
            body+='</p>'
            prior=r['id']
        body+='</details>'
    body+='''<p><a href="/explore/forecasts/">Test the forecasts</a> · <a href="/architecture/layers.csv">Download all rows</a> · <a href="/architecture/sources.json">Source digests</a></p></div>'''
    forecast='<div class="trip"><p class="u-kicker">Research questions</p><h1>What might come next?</h1><p>Keep these forecasts separate from measured outcomes. Check the dated rule before scoring a release.</p>'
    for item in json.loads((out/'frontier.json').read_bytes())['records']:
        if item['id'].startswith('forecast-'):
            forecast+=f'''<section id="{item['id']}"><h2>{e(item['claim'])}</h2>
<p>Issued {item['issued']} · {e(item['state'])} · reviewed {item['reviewed']}</p>
<p>{e(item['limit'])}</p><p>Alternative · {e(item['rival'])}</p>
<p>{e(item['next'])}</p><p><a href="{item['source']}">Original forecast and scoring rule</a></p></section>'''
    forecast+='<p><a href="/explore/evolution/">Return to recorded checkpoints</a></p></div>'
    for slug,title,doc in [('evolution','Model evolution',body),('forecasts','Architecture forecasts',forecast)]:
        (out/slug).mkdir()
        (out/slug/'index.html').write_text(front.shell(title+' · The ASI Stack','explore/'+slug+'/',doc,book,ui))
