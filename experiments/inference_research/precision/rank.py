"""The selector sees only rounded predictions, hidden norms and a pair table."""
import numpy as np
from fit import grid

BASE = ("gap","confidence","entropy")
TRIAL = ("half","one","two")
NAMES = ("random",*BASE,*TRIAL,"oracle")


def norms(w):
    errors = w-grid(w)
    return np.linalg.norm(errors[:,None]-errors[None,:],axis=-1)


def features(hidden,logits,table):
    top = np.argsort(-logits,kind="stable",axis=1)[:,:2]
    a,b = top.T
    s = np.take_along_axis(logits,top,axis=1)
    gap = s[:,0]-s[:,1]
    exp = np.exp(logits-s[:,:1])
    prob = exp/exp.sum(axis=1,keepdims=True)
    scale = np.linalg.norm(hidden,axis=1)*table[a,b]+1e-12
    return dict(gap=gap,confidence=prob.max(axis=1),entropy=(prob*np.log(prob)).sum(axis=1),
                half=gap/np.sqrt(scale),one=gap/scale,two=gap/scale**2)


def choices(signals,low,high,y,seed,year):
    count = len(y)//10
    draw = np.random.default_rng(seed*10000+year).permutation(len(y))
    gain = (high==y).astype(int)-(low==y).astype(int)
    priority = dict(random=draw,**signals,oracle=-gain)
    masks = {}
    for name in NAMES:
        selected = np.argsort(priority[name],kind="stable")[:count]
        mask = np.zeros(len(y),dtype=bool)
        mask[selected] = True
        masks[name] = mask
    return masks


def measure(low,high,labels,masks):
    out = {}
    for name,mask in dict(rounded=np.zeros(len(low),bool),original=np.ones(len(low),bool),**masks).items():
        final = np.where(mask,high,low)
        good = final==labels
        out[name] = dict(switched=int(mask.sum()),correct=int(good.sum()),
                         repairs=int((good&(low!=labels)).sum()),harm=int((~good&(low==labels)).sum()),
                         agreement=int((final==high).sum()))
    return out

