"""Cross-check the local evidence prior against its unpacked integer table.

These are arithmetic controls, independent of the private training inputs.
Run with Python and Node. No fitting dependencies, model calls or network.
"""
from pathlib import Path
import json
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from lexicon import measurement_weights
from lookup import evidence_prediction


def reference(table,query):
    present=set(re.findall('[a-z]{2,}',query.lower()))
    scores=[(bias+sum(weights.get(word,0) for word in present),label)
            for label,(bias,weights) in table.items()]
    (top,label),(next_best,_)=sorted(scores,reverse=True)[:2]
    if top>=0 and top-next_best>=12:
        return label


def check(table,queries):
    packed=measurement_weights(table)
    expected=[reference(table,q) for q in queries]
    assert expected==[evidence_prediction(q,packed) for q in queries]
    js="""
    const fs=require('fs'),vm=require('vm'),ctx={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),ctx);
    const {packed,queries}=JSON.parse(fs.readFileSync(0,'utf8'));
    process.stdout.write(JSON.stringify(queries.map(q=>ctx.evidencePrediction(q,packed))));
    """
    result=subprocess.check_output(['node','-e',js,str(HERE/'web/resolve.js')],
        input=json.dumps(dict(packed=packed,queries=queries)),text=True)
    assert expected==json.loads(result)
    return expected


if __name__=='__main__':
    # At zero the lead still needs to be twelve points. A repeated token
    # contributes once. Test both signed extremes and every class position.
    table={'reading':[0,{'weak':11,'match':12,'low':-1,'floor':-256}],
           'runtime':[0,{'low':-255,'floor':255}]}
    assert check(table,['','weak WEAK','match','low','floor'])==[None,None,'reading',None,'runtime']
    real=json.loads((HERE/'measurement-weights.json').read_bytes())
    vocab=sorted({w for _,weights in real.values() for w in weights})
    for label,(_,weights) in real.items():
        test={key:[0,{w:255 if key==label else -256 for w in weights}] for key in real}
        assert check(test,list(weights))==[label]*len(weights)
    probes=vocab+[' '.join(vocab[i:i+12]) for i in range(len(vocab))]
    check(real,probes)
    print(len(vocab),'terms and',len(probes),'integer prediction checks in each runtime')
