"""Independent input alignment, predictions, rankings and paired transition counts."""
import random
from collections import Counter
import numpy as np
import torch


def clean(raw):
    words = "".join(chr(x).lower() if (65<=x<=90 or 97<=x<=122) else " " for x in raw).split()
    return [0 if c==" " else ord(c)-96 for c in " ".join(words)]


def recount(low,high,gold,masks):
    result = {}
    n = len(low)
    for name,m in {"rounded":[False]*n,"original":[True]*n,**masks}.items():
        c = Counter()
        for a,b,y,t in zip(low,high,gold,m,strict=True):
            answer = b if t else a
            if t: c["switched"]+=1
            if answer==y: c["correct"]+=1
            if answer==b: c["agreement"]+=1
            if t and a!=b:
                if b==y: c["repairs"]+=1
                if a==y: c["harm"]+=1
        result[name] = {k:c[k] for k in ("switched","correct","agreement","repairs","harm")}
    return result


def reference(raw,hidden,w,b,seed,year):
    text = clean(raw)
    gold = text[12:]
    h = torch.from_numpy(hidden)
    weights = torch.from_numpy(w)
    row = weights.abs().amax(dim=1)/3
    codes = torch.round(weights/torch.where(row>0,row,1)[:,None])
    quant = codes*row[:,None]
    low = h.mm(quant.T)+torch.from_numpy(b)
    high = h.mm(weights.T)+torch.from_numpy(b)
    a = low.argmax(1)
    low_ids,high_ids = a.tolist(),high.argmax(1).tolist()
    second = low.clone()
    second[torch.arange(len(gold)),a] = -torch.inf
    runner = second.argmax(1)
    gap = low.max(dim=1).values-second.max(dim=1).values
    err = weights-quant
    divisor = (err[a]-err[runner]).norm(dim=1)*h.norm(dim=1)+1e-12
    prob = low.softmax(dim=1)
    metrics = {
        "gap":gap.tolist(), "confidence":prob.amax(1).tolist(),
        "entropy":(prob*low.log_softmax(dim=1)).sum(dim=1).tolist(),
        "half":(gap/divisor.sqrt()).tolist(),"one":(gap/divisor).tolist(),
        "two":(gap/divisor.square()).tolist(),
        "oracle":[int(x==y)-int(z==y) for x,y,z in zip(low_ids,gold,high_ids,strict=True)],
        "random":np.random.Generator(np.random.PCG64(10000*seed+year)).permutation(len(gold)).tolist()}
    masks = {}
    for name,values in metrics.items():
        chosen = set(sorted(range(len(gold)),key=values.__getitem__)[:len(gold)//10])
        masks[name] = [i in chosen for i in range(len(gold))]
    return gold,low_ids,high_ids,masks,recount(low_ids,high_ids,gold,masks)

