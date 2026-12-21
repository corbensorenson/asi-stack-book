"""Independent arithmetic over a separately extracted, digest-checked input ledger."""
from pathlib import Path
from itertools import combinations
import json,sys,runpy,subprocess,collections
site=Path(sys.argv[1])
raw=json.loads(Path(sys.argv[2]).read_bytes())
ledger=json.loads((site/'architecture/sources.json').read_bytes())
data=json.loads((site/'architecture/layers.json').read_bytes())
names=[r['id'] for r in data['models']]
assert len(raw)==len(set(names))==53
def expected(name,bounded):
    k=name.split('/')[1];x=raw[k];assert ledger[x['source']]['sha256']==x['sha']
    d=x['dimensions']
    n=d.get('num_hidden_layers',d.get('n_layers'))
    execution=n
    if 'mean_recurrence' in d:execution=d['n_layers_in_coda']+d['n_layers_in_prelude']+d['n_layers_in_recurrent_block']*d['mean_recurrence']
    if 'total_ut_steps' in d:execution*=d['total_ut_steps']
    kv=stored=active=None
    if k in ['Qwen2-7B','Qwen2-57B-A14B']:
        # The three gated matrices have the same number of elements.
        unit=d['hidden_size']*n
        if 'num_experts' in d:
            always=unit*d['shared_expert_intermediate_size']
            experts=unit*d['moe_intermediate_size']
            stored=3*(always+d['num_experts']*experts)
            active=3*(always+d['num_experts_per_tok']*experts)
        else:stored=active=3*unit*d['intermediate_size']
    # The simple payload applies only to these dense or routed GQA stacks.
    if k.startswith(('Qwen-','Qwen1.','Qwen2','Qwen3-','gemma-','Mixtral-')) and not k.startswith(('Qwen3-Next','gemma-4-','gemma-3n-')):
        global_layers=n//2 if k.startswith('gemma-2-') else n//6 if k.startswith('gemma-3-') else n
        local=(n-global_layers)*(d.get('sliding_window') if bounded and n!=global_layers else 8192)
        heads=d.get('num_key_value_heads',d.get('num_attention_heads'))
        dim=d.get('head_dim') or d.get('kv_channels') or d['hidden_size']//d['num_attention_heads']
        kv=(8192*global_layers+local)*heads*dim*2*2
    return [n,execution,kv,stored,active]
truth={(k,policy):expected(k,policy=='bounded') for k in names for policy in ['bounded','full']}
# Independent answers above are complete before reading the two implementations.
api=runpy.run_path(str(site/'architecture/compare.py'))
js=json.loads(subprocess.check_output(['node','atlas/tests/pairs.cjs',str(site)]))
counts=collections.Counter()
for a,b in combinations(names,2):
    for policy in ('bounded','full'):
        entry=api['compare'](data,[a,b],8192,policy)
        other=js.pop('|'.join([a,b,policy]))
        for r,actual in zip(entry['rows'],other,strict=True):
            target=truth[r['id'],policy]
            got=[r[k] for k in ('blocks','applications','kv_bytes','ffn_stored','ffn_selected')]
            assert target==got==actual,(r['id'],target,got,actual)
            assert (r['kv_bytes'] is None)==bool(r['kv_reasons']),r['id']
            if r['depth']['mean_passes']:assert r['depth']['expected_applications']==target[1]
            counts['kv excluded' if target[2] is None else 'kv defined']+=1
            counts['matrices excluded' if target[3] is None else 'matrices defined']+=1
        counts['pairs by policy']+=1
assert not js and counts['pairs by policy']==2756
h=api['compare'](data,[names[47],names[48]],4097,'bounded',{names[48]:8})['rows'][1]
assert (h['depth']['selected_applications'],h['depth']['expected_applications'])==(36,132)
for mode,vals in [('bounded',[2208,1056]),('full',[2944,3968])]:
    assert [truth[k,mode][2]//1048576 for k in [names[25],names[28]]]==vals
g=raw['gemma-4-12B-it']['dimensions'];gg=raw['gemma-3-12b-pt']['dimensions']
for mode,vals in [('bounded',[832,448]),('full',[3072,2688])]:
    common=truth[names[27],mode][2]
    separate=sum((g['num_global_key_value_heads']*g['global_head_dim']*8192 if kind=='full_attention' else
              g['num_key_value_heads']*g['head_dim']*(g['sliding_window'] if mode=='bounded' else 8192)) for kind in g['schedule'])*4
    assert [x/1048576 for x in [common,separate]]==vals
    if (site/'explore/paths.json').exists():
        assert json.loads((site/'explore/paths.json').read_text())['payload'][mode]==vals
print(json.dumps(dict(counts=counts,stored_profiles=len(names),huginn=[36,132],gemma=[[832,448],[3072,2688]],dimensions='45 configuration files, six reference-class profiles and two transcribed paper rows')))
