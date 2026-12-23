"""Three short investigations. Run the installed paths.py offline with paths.json alongside it."""
from pathlib import Path
import json

def payload(models,branches,tokens=8192):
    # Separate BF16 K and V arrays are an explicit additional assumption.
    profiles={r['id']:r for r in models['models']}
    def cost(b,policy):
        r=profiles[b['id']]
        assert not r['kv_shared_layers'] and set(r['pattern'])=={'L','G'}
        heads,width=r['global_kv_override'] or r['kv_heads'],r['global_dim_override'] or r['head_dim']
        assert [heads,width]==b['global_key']
        local=min(tokens,r['window']) if policy=='bounded' else tokens
        return (r['counts']['G']*heads*width*tokens+r['counts']['L']*r['kv_heads']*r['head_dim']*local)*4/2**20
    return {policy:[int(cost(b,policy)) if cost(b,policy).is_integer() else cost(b,policy) for b in branches] for policy in ('bounded','full')}

def lesson(book,models,branches,records):
    budgets=payload(models,branches)
    def fit(mode):return [n<=600 for n in budgets[mode]]
    result=dict(ticket=[17,8],bounded=fit('bounded'),full=fit('full'),framing=[12+(n-1).bit_length() for n in (32,1024)],screen=[0.052142>=.04,0.035299>=.04])
    a,b=records[:2]
    assert '0.052142' in a['finding'] and '0.035299' in b['finding']
    return dict(schema='field-exercise/1',book=book,payload=budgets,receipt=result,paths=[
        dict(id='newcomer',title='Which ticket should the clerk change?',
        predict='Thursday’s 17 was canceled. The 42 ran. Both clerks rebook the passenger on 17. Have they learned the same rule?',
        worked='One checks the ticket number and date. The other checks the lowest number that day. In this timetable both look up 17.',
        change='Rename only 42 to 8. The second clerk now keeps the ticket. The passenger still needs rebooking.',
        transfer='On Friday, 17 runs and 8 is canceled. A passenger holds Friday’s 17. Which error does the shortcut make now?',
        answer='It rebooks a valid ticket. Changing a label can cause both kinds of error. A test with only one ordering hides the difference.',
        scope='An invented counterexample isolates a shortcut. It tells us nothing about how often travelers encounter it.',
        links={'Replay the opening puzzle':'/reader/first-lesson.html#train-puzzle','Inspect the saved rule':'/chapters/procedural-memory-and-cognitive-loop-closure.html#booking-evidence'}),
        dict(id='builder',title='Can a second conversation fit?',
        predict='Reserve 600 MiB for the cache. Two 12B models, Gemma 3 and Gemma 4, each see 8,192 tokens. Will the same number of layers imply the same payload?',
        worked='With separate BF16 key and value arrays, immediate local eviction and no sharing between conversations, the payloads are %s and %s MiB. Only the second fits.'%tuple(budgets['bounded']),
        change='Keep all local tokens. The payloads rise to {:,} and {:,} MiB. Neither fits.'.format(*budgets['full']),
        transfer='Return to immediate eviction. Two independent Gemma 4 conversations now share a 900 MiB allowance. Does fitting the arrays guarantee the service can admit both?',
        answer='Two payloads need %s MiB. The remaining %s MiB may be too little for allocation overhead. Measure peak resident bytes before admitting either.'%(2*budgets['bounded'][1],900-2*budgets['bounded'][1]),
        scope='These figures describe arrays under stated assumptions. Total parameters, active weights, execution depth, measured latency and answer quality are separate quantities.',
        links={'Inspect the two configurations':'/explore/gemma/','Change a setting':'/architecture/#compare','Try the inference lab':'/inference/guide.html'}),
        dict(id='researcher',title='Does a promising gain survive a better comparison?',
        predict='You require mean headroom of at least 0.04 at budget 128. Would you continue after seeing 0.052142 against six policies?',
        worked=a['finding'],
        change=b['finding']+' Only the comparator menu changed. The same observations were rescored.',
        transfer='A 12-bit program costs 17 bits with 32 possible lengths. Keep the program fixed and allow 1,024 lengths. Under a uniform length code what must the sender pay? Would that prove training discovered the shorter rule?',
        answer='Ten bits for length plus twelve for the program gives 22. Charge the decoder and any further framing separately. For parity, compare random and hand-supplied starts under both objectives. The manually initialized maximum-likelihood cell is still unobserved here.',
        scope='Changing the accounting can change the conclusion without changing any outputs. The reported parity results come from Shaw and colleagues. The missing control is a proposal.',
        links={'Trace the correction':'/explore/frontier/#atlas-corrected-decision','Inspect the parity table':'/chapters/learning-theory-generalization-and-scaling-science.html#parity-start','Check the framing assumption':'/chapters/rankfold-neuralfold-and-artifact-compression.html#prefix-length-cost','Try the training lab':'/training/guide.html'})
    ])

def controls(data):
    return {
        'newcomer':dict(fields=[['ticket','Booked train','17',['17','42']],['cancel','Canceled train','17',['17','42']],['number','Rename 42 in the timetable and on every matching ticket','42',['42','8','63']]],
            why='The other train ran. The ticket rule follows the passenger. The shortcut always inspects the smaller printed number. A match on one timetable cannot distinguish the rules.'),
        'builder':dict(fields=[['budget','Payload budget in MiB',600,[0,16384]],['retention','Retention','bounded',['bounded','full','unspecified geometry']]],
            why='For each local layer multiply positions by 8 heads, 256 values and 4 bytes for separate BF16 K and V. The 40 local layers retain 1,024 or 8,192 positions. Each of eight global layers holds 8,192 positions with 2,048 or 512 values per array. This extra geometry explains why the plain calculator abstains. An unknown width leaves the bill open.'),
        'researcher':dict(fields=[['menu','Available policies','6',['6','8']],['lengths','Possible program lengths','32',['32','1024']]],
            why='The two additional options include buying everything and expanding at random. A stronger best alternative leaves less headroom. For Shaw, a description that fits establishes existence. A supplied start changes the search. Predict what happens if the same compiled start is paired with maximum likelihood. The fourth condition is unobserved. Compare unseen lengths under both starting conditions, with training effort fixed.')}

def evaluate(data,key,v):
    settings=data['controls'][key]
    if set(v)!={k for k,*_ in settings['fields']}:raise ValueError('Missing assumption')
    for k,label,default,domain in settings['fields']:
        if isinstance(default,int):
            if type(v[k])!=int or not domain[0]<=v[k]<=domain[1]:raise ValueError(label)
        elif v[k] not in domain:raise ValueError(label)
    if key=='newcomer':
        first='42' if int(v['number'])<17 else '17'
        return ['Rebook' if x==v['cancel'] else 'Keep' for x in (v['ticket'],first)]
    if key=='builder':
        return [[cost,cost<=v['budget']] for cost in data['payload'].get(v['retention'],[])]
    if key=='researcher':
        margin=data['screen'][v['menu']]
        return [margin,margin>=40000,12+(int(v['lengths'])-1).bit_length()]
    return settings['outcomes'][v[settings['fields'][0][0]]]

def render_lab(key,settings,e):
    inputs=''
    for k,label,default,domain in settings['fields']:
        if isinstance(default,int):
            widget=f'<input name="{k}" type="number" min="{domain[0]}" max="{domain[1]}" value="{default}" required>'
        else:
            options=''.join(f'<option{" selected" if val==default else ""}>{e(val)}</option>' for val in domain)
            widget=f'<select name="{k}">{options}</select>'
        inputs+=f'<label>{e(label)}{widget}</label>'
    return f"""<form class="lab-step" data-lab="{key}" id="{key}-try" hidden>
    <label>My prediction · private<textarea rows="2" maxlength="1800" name="prediction"></textarea></label>
    {inputs}<button class="btn primary">Reveal this case</button>
    <output aria-live="polite"></output><p class="because" hidden>{e(settings['why'])}</p>
    <label>What changed my mind? Try the transfer below.<textarea rows="2" maxlength="1800" name="transfer"></textarea></label>
    <button type="button" class="btn save">Save on this device</button>
    <button type="button" class="btn export" disabled>Export public calculation</button>
    <p role="status"></p><a href="#{key}">Back to the question</a> · <a href="#{key}-transfer">Try transfer</a></form>"""

def install(src,out,page,save,book,models,branches):
    from collections_site import box,link,load,e
    import shutil
    data=lesson(book,models,branches,load(out/'frontier.json')['records'])
    data.update(controls=controls(data),screen={'6':52142,'8':35299},
                roles=dict(personal=['prediction','transfer'],reported=['screen'],calculated=['payload'],proposed=['fourth parity condition']))
    save(out/'paths.json',data)
    shutil.copy(Path(__file__),out/'paths.py')
    body='<script defer src="/explore/labs.js"></script><p>Pick a problem. Write down a prediction before opening each comparison. All three work on paper.</p>'
    body+=' · '.join(link('#'+p['id'],p['id'].title()) for p in data['paths'])
    exits={'newcomer':('/explore/train/','/training/guide.html#ticket-bridge'),
           'builder':('/inference/attention-and-state.html#kv-bytes','/architecture/#compare'),
           'researcher':('/explore/decisions/','/explore/frontier/#atlas-corrected-decision')}
    for p in data['paths']:
        intro,build=exits[p['id']]
        body+=f'''<article id="{p['id']}"><small>{p['id'].title()}</small><h2>{e(p['title'])}</h2><p>{e(p['predict'])}</p>
{render_lab(p['id'],data['controls'][p['id']],e)}
<details id="{p['id']}-transfer"><summary>Check the rule and change one assumption</summary><p>{e(p['worked'])}</p><p>{e(p['change'])}</p>
<h3>Try a different case</h3><p>{e(p['transfer'])}</p><details><summary>Compare your reasoning</summary><p>{e(p['answer'])}</p></details></details>
<p>{e(p['scope'])}</p><p>{' · '.join(link(v,k) for k,v in p['links'].items())}</p>
<p><a href="{intro}">Learn the idea</a> · <a href="{build}">Inspect the mechanism</a> · <a href="#offline-lab">Replay or hand off the calculation</a></p></article>'''
    body+='<h2 id="offline-lab">Work offline</h2><p>Share the exported JSON with the checker or an agent. Your prediction and notes stay private. The terminal steps require Python 3.12.</p><p>Save <a href="/explore/paths.py" download>paths.py</a> and <a href="/explore/paths.json" download>paths.json</a> in one folder. Run <code>python3 -ISB paths.py</code> with Python 3.12. Use <code>--verify builder.json</code> to verify an exported calculation. Change the filename for another exercise. Use <code>--check</code> to check the arithmetic against the receipt below.</p><details><summary>Expected check</summary><pre>'+e(json.dumps(data['receipt'],indent=2))+'</pre></details>'
    courses={}
    for key,lab,script,why in [('training','training_journeys','verify.py','Compare 27 correctly formatted responses with five correct destinations for seed 13 after supervised fine-tuning.'),('inference','inference_lab','audit.py','Separate repeatability of the recorded answer from latency on your own device.')]:
        files=sorted('/'+f.relative_to(src).as_posix() for f in (src/key).glob('*.html'))
        courses[key]=dict(pages=files,guide='/'+key+'/guide.html',command='python3 -B '+script,folder=lab,question=why)
        body+=f'<p>{link("/"+key+"/guide.html",key.title())} · {len(files)} course pages including the guide. In <code>experiments/{lab}</code> run <code>python3 -B {script}</code>. {why}</p>'
    save(out/'courses.json',dict(book=book,courses=courses))
    body+='<p>Unpack the <a href="/experiments/course_lab/course-lab-v1.zip" download>course kit</a>. Keep the neighboring folders together. Both checks use retained observations and require no model or network. A successful check confirms consistency of the saved records. Read each guide before attempting new measurements.</p>'
    page('paths/index.html','Three investigations',box('Three investigations',body))
    return data

if __name__=='__main__':
    import sys
    data=json.loads(Path(__file__).with_suffix('.json').read_bytes())
    if '--verify' in sys.argv or '--check' in sys.argv:
        assert data['schema']=='field-exercise/1'
        # Recount from the two schedules under the exercise assumptions.
        values={mode:[4*(40*local*8*256+8*8192*w)//1048576 for w in (8*256,512)] for mode,local in [('bounded',1024),('full',8192)]}
        assert values==data['payload']
        measured={k:[cost<=600 for cost in v] for k,v in values.items()}
        measured.update(ticket=[min(17,42),min(17,8)],framing=[12+5,12+10],screen=[x>=40000 for x in (52142,35299)])
        if data['receipt']!=measured:sys.exit('Changed exercise receipt')
        if data['screen']!={'6':52142,'8':35299}:sys.exit('Changed comparator record')
        if '--verify' in sys.argv:
            row=json.loads(Path(sys.argv[-1]).read_bytes())
            result=evaluate(data,row['id'],row['inputs'])
            expected=dict(schema='lab/1',id=row['id'],book=data['book'],inputs=row['inputs'],result=result)
            if json.dumps(expected,sort_keys=True)!=json.dumps(row,sort_keys=True):sys.exit('Invalid receipt')
            print(json.dumps(expected))
        else:print(json.dumps(measured,sort_keys=True))
    else:
        for p in data['paths']:
            print(p['title'],p['predict'],sep='\n')
            input('Predict, then press Enter. ')
            print(p['worked'],p['change'],p['transfer'],sep='\n')
            input('Try the transfer, then press Enter. ')
            print(p['answer'],p['scope'],sep='\n')
