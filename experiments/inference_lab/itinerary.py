"""Tiny Transformer for the railway. Run with Python and PyTorch on CPU."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import platform
import sys
from time import perf_counter_ns as now

import torch
from torch import nn
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"training_journeys"))
from journeys import ID, VOCAB, examples, partition
from verify import saved, verify

PLAN = json.loads((HERE/"cpu_protocol.json").read_bytes())
NAMES = ("full", "cached", "batch", "batch_cached", "draft", "speculative", "grid4", "rule")


class Block(nn.Module):
    def __init__(self, width, heads):
        super().__init__()
        self.norm1 = nn.LayerNorm(width)
        self.qkv = nn.Linear(width, 3*width)
        self.heads = heads
        self.out = nn.Linear(width, width)
        self.feed = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, 2*width),
                                  nn.GELU(), nn.Linear(2*width, width))

    def forward(self, x, old):
        b, length, width = x.shape
        q, k, v = [a.reshape(b, length, self.heads, width//self.heads).transpose(1,2)
                   for a in self.qkv(self.norm1(x)).chunk(3, dim=-1)]
        if old is not None:
            k, v = (torch.cat((past, cur), dim=2) for past, cur in zip(old, (k,v)))
        # Query i can use all cached positions plus new positions through i.
        prefix = k.size(2)-length
        future = torch.arange(k.size(2))[None,:] > prefix+torch.arange(length)[:,None]
        scores = (q @ k.transpose(-1,-2)) / q.size(-1)**.5
        mixed = scores.masked_fill(future, -torch.inf).softmax(-1) @ v
        x = x + self.out(mixed.transpose(1,2).reshape(b,length,width))
        return x + self.feed(x), (k,v)


class Machine(nn.Module):
    def __init__(self, width, heads, layers):
        super().__init__()
        self.token = nn.Embedding(len(VOCAB), width)
        self.pos = nn.Embedding(9, width)
        self.blocks = nn.ModuleList(Block(width, heads) for _ in range(layers))
        self.output = nn.Sequential(nn.LayerNorm(width), nn.Linear(width,len(VOCAB)))

    def forward(self, ids, cache=None, shift=0):
        start = cache[0][0].size(2) if cache else 0
        x = self.token(ids) + self.pos(torch.arange(ids.size(1))+start+shift)
        state = []
        for i, block in enumerate(self.blocks):
            x, pair = block(x, cache[i] if cache else None)
            state.append(pair)
        return self.output(x), tuple(state)


def rule(ids):
    tickets = []
    stop = ids[1]-ID["0"]
    for move in ids[2:]:
        stop = (stop + ID["stay"]-move) % 7  # ordered east, stay, west
        tickets.append(ID["@0"]+stop)
    return tickets + [ID["<end>"]]


def inputs(split):
    return [next(examples(j, "ask"))[0] for j in partition()[split]]


def learn(role):
    cfg = PLAN[role]
    torch.manual_seed(cfg["seed"])
    machine = Machine(cfg["width"], cfg["heads"], cfg["layers"])
    opt = torch.optim.AdamW(machine.parameters(),lr=PLAN["lr"],weight_decay=0)
    train = torch.tensor([x+rule(x) for x in inputs("train")])
    losses = []
    for step in range(cfg["steps"]):
        scores, _ = machine(train[:,:-1])
        loss = F.cross_entropy(scores[:,4:].flatten(0,1), train[:,5:].flatten())
        if not torch.isfinite(loss):
            raise ValueError("Nonfinite loss")
        if step in (0, cfg["steps"]-1):
            losses.append(loss.item())
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    return machine.eval(), losses


@torch.no_grad()
def round_weights(machine):
    other = deepcopy(machine)
    for layer in other.modules():
        if isinstance(layer,nn.Linear):
            w = layer.weight
            scale = w.abs().amax(dim=1,keepdim=True).clamp_min(1e-12)/7
            codes = (w.sign() * (w.abs()/scale+.5).floor()).clamp(-7,7)
            w.copy_(codes*scale)
    return other


def greedy(model, ids, incremental):
    state = None
    for _ in range(4):
        x = ids[:,-1:] if state and incremental else ids
        logits, state = model(x, state if incremental else None)
        ids = torch.cat((ids, logits[:,-1].argmax(-1,keepdim=True)),1)
    return ids[:,-4:].tolist()


def speculate(target, draft, ids):
    """Verify all guesses together. Never reuse scores past a rejection."""
    output, trace = [], []
    while len(output)<4:
        count = min(PLAN["draft_length"], 4-len(output))
        probe = ids
        for _ in range(count):
            logits,_ = draft(probe)
            probe = torch.cat((probe, logits[:,-1].argmax(-1,keepdim=True)),1)
        guesses = probe[0,-count:].tolist()
        check,_ = target(probe)
        choices = check[0,-count-1:].argmax(-1).tolist()
        keep = next((i for i,x in enumerate(guesses) if x!=choices[i]), count)
        commit = (guesses[:keep]+[choices[keep]])[:4-len(output)]
        trace.append({"proposed":guesses, "target":choices, "committed":commit})
        output.extend(commit)
        ids = torch.cat((ids, ids.new_tensor([commit])),1)
    return output, trace


def compare(model, prompt, answer):
    """Hold the known input history fixed when comparing two cache paths."""
    history = prompt
    cache, broken = None, None
    errors = []
    for step, gold in enumerate(answer):
        current = history if step==0 else history[:,-1:]
        ref,_ = model(history)
        actual,cache = model(current,cache)
        wrong,broken = model(current,broken,shift=-1 if step else 0)
        row = [float((ref[:,-1]-x[:,-1]).abs().max()) for x in (actual,wrong)]
        if not (row[0]<=PLAN["atol"] and 0<=row[1]<float("inf")):
            raise ValueError("Logit check failed")
        errors.append(row)
        history = torch.cat((history,history.new_tensor([[gold]])),1)
    if max(x[1] for x in errors)<=PLAN["atol"]:
        raise ValueError("Missed shifted position")
    return errors


def measure(target, draft, records):
    grid = round_weights(target)
    data = inputs("test")
    batch = torch.tensor(data)
    prompts = list(batch.split(1))
    former = records["runs"]["13"]["sft"]["metrics"]["answers"]
    traces = [speculate(target,draft,x) for x in prompts]
    rows = [dict(prompt=ids, prior_sft=prior, errors=compare(target,prompt,rule(ids)),
                 cycles=trace, outputs={})
            for ids,prior,prompt,(_,trace) in zip(data,former,prompts,traces)]

    def run(name):
        if name=="rule":
            return [rule(x) for x in data]
        if name=="speculative":
            return [speculate(target,draft,p)[0] for p in prompts]
        if name in ("batch","batch_cached"):
            return greedy(target,batch,name=="batch_cached")
        machine = {"grid4":grid,"draft":draft}.get(name,target)
        return [greedy(machine,p,name=="cached")[0] for p in prompts]

    answers = {name:run(name) for name in NAMES}
    for name in ("cached","batch","batch_cached","speculative"):
        if answers[name]!=answers["full"]:
            raise ValueError(f"Changed greedy predictions in {name}")
    for i,row in enumerate(rows):
        row["outputs"] = {name:answers[name][i] for name in NAMES}
    sweeps = []
    for i in range(len(NAMES)):
        timing = {}
        for name in NAMES[i:]+NAMES[:i]:
            start = now()
            result = run(name)
            timing[name] = now()-start
            if result!=answers[name]:
                raise ValueError("Repeat mismatch")
        sweeps.append(timing)
    return rows,sweeps


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(path):
    if path.exists():
        raise FileExistsError("Supply a new output path")
    records = saved()
    verify(records)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    target, loss = learn("target")
    draft, small = learn("draft")
    with torch.inference_mode():
        rows, sweeps = measure(target,draft,records)
    data = dict(program=sha(Path(__file__)), protocol=sha(HERE/"cpu_protocol.json"),
                origin=sha(HERE.parent/"training_journeys/results.json"),
                versions=[platform.python_version(),str(torch.__version__),platform.machine()],
                training_loss={"target":loss, "draft":small}, rows=rows, sweeps_ns=sweeps)
    with path.open("x") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Usage: python3 -B itinerary.py NEW_RESULT.json")
    main(Path(sys.argv[1]))

