"""Train on the chronological prefix. Accumulate both output projections in float64."""
import hashlib
import re
import numpy as np
import torch
from torch import nn
from data import archive, index, years, check

SEEDS = (17,29,43)
ALPHABET = b" abcdefghijklmnopqrstuvwxyz"


def positions(raw):
    text = re.sub(b"[^a-z]+",b" ",raw.lower()).strip()
    ids = torch.tensor([ALPHABET.index(v) for v in text],dtype=torch.long)
    return ids.unfold(0,13,1)


def speeches(folder,split):
    with archive(folder) as z:
        check(years(z)==list(range(1789,2026,4)),"year list")
        group = {"train":slice(0,30),"dev":slice(30,37),"test":slice(37,60)}[split]
        for year,name in zip(years(z)[group],index(z)[group],strict=True):
            raw = z.read(name)
            cases = positions(raw)
            check(cases.shape[0]>=10,"short text")
            yield year,cases,raw


def train(text,seed):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(seed)
    layers = nn.Sequential(nn.Embedding(27,12),nn.Flatten(),nn.Linear(144,96),nn.ReLU(),nn.Linear(96,27))
    opt = torch.optim.AdamW(layers.parameters(),lr=.003)
    losses = []
    for _ in range(1600):
        batch = text[torch.randint(len(text),(256,))]
        pred = layers(batch[:,:12])
        loss = nn.functional.cross_entropy(pred,batch[:,12])
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    check(np.isfinite(losses).all() and sum(losses[-100:])<sum(losses[:100]),"training")
    identity = hashlib.sha256(b"".join(p.detach().numpy().tobytes() for p in layers.parameters()))
    record = dict(weights=identity.hexdigest(),first100=sum(losses[:100])/100,
                  last100=sum(losses[-100:])/100,
                  loss_digest=hashlib.sha256(np.asarray(losses,dtype="<f8").tobytes()).hexdigest())
    return layers.eval(),record


def grid(w):
    scales = np.max(np.abs(w),axis=1,keepdims=True)/3
    return np.clip(np.rint(w/np.where(scales==0,1,scales)),-3,3)*scales


@torch.no_grad()
def project(net,cases):
    w = net[-1].weight.double().numpy()
    b = net[-1].bias.double().numpy()
    hidden = net[:-1](cases[:,:12]).double().numpy()
    q = grid(w)
    high,low = [hidden @ a.T+b for a in (w,q)]
    return hidden,w,b,high,low

