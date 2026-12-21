"""Derive a small input ledger from retained public configurations, without importing model code."""
from pathlib import Path
import json,hashlib,re,sys
path=Path(sys.argv[1]);ledger=json.loads(Path('assets/architecture/sources.json').read_bytes())
def raw(f,key):
    b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==ledger[key]['sha256'],key
    return b.decode()
def num(text,name):return int(re.search(r'\b'+name+r'\s*=\s*(\d+)',text)[1])
gemma=raw(path/'public-_gemma.py','_gemma.py')
mini=raw(path/'public-gemma3n-_gemma3n.py','gemma3n/_gemma3n.py')
out={}
for r in json.loads(Path('assets/architecture/layers.json').read_bytes())['models']:
    name=r['id'].split('/')[1]
    if r['config']:
        key=name+':config'
        full=json.loads(raw(path/'refs'/(name+'.json'),key))
        d=full.get('text_config',full)
        keys='num_hidden_layers n_layers n_layers_in_coda n_layers_in_prelude n_layers_in_recurrent_block mean_recurrence total_ut_steps num_key_value_heads head_dim kv_channels hidden_size num_attention_heads max_position_embeddings sliding_window global_head_dim num_global_key_value_heads num_kv_shared_layers attention_k_eq_v num_experts num_experts_per_tok moe_intermediate_size shared_expert_intermediate_size intermediate_size'.split()
        row={k:d[k] for k in keys if k in d}
        if 'layer_types' in d:row['schedule']=d['layer_types']
    elif name=='gemma-3n-E4B':
        key='gemma3n/_gemma3n.py'
        row=dict(num_hidden_layers=num(mini,'_NUM_LAYERS_GEMMA3N_MODEL_E4B'),num_key_value_heads=num(mini,'num_kv_heads'),head_dim=num(mini,'head_dim'),num_kv_shared_layers=35-int(re.search('num_unshared_kv_layers: int = (.*?),',mini)[1]))
    elif name.startswith(('gemma-2-','gemma-3-')):
        key='_gemma.py'
        cls='Gemma'+name[6]+'_'+name.split('-')[2].upper()
        part=gemma.split('class '+cls+'(')[1].split('class ')[0]
        row=dict(num_hidden_layers=num(gemma,'_NUM_LAYERS_'+cls.upper()),head_dim=num(part,'head_dim'),
                 num_key_value_heads=num(part,'num_kv_heads'),sliding_window=num(part,'sliding_window_size'))
    else:
        # Explicit transcription of geometry. The source is a paper, not a machine config.
        key='2403.08295'
        layers,heads={'gemma-2b':(18,1),'gemma-7b':(28,16)}[name]
        row=dict(num_hidden_layers=layers,num_key_value_heads=heads,head_dim=256)
    out[name]=dict(source=key,sha=ledger[key]['sha256'],dimensions=row)
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print('Dimensions',len(out))
