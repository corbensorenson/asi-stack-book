"""Pure prompt construction and response grammar. No ML or external data for recount."""
from pathlib import Path
import hashlib
import json
import random
import re

ROOT = Path(__file__).resolve().parent
MODELS = {
    "q4": ("Qwen3-4B-Instruct-2507-4bit", "50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b"),
    "g12": ("gemma-4-12B-it-4bit", "73bcf09092aa277861d5a191b989b666f7f32e8f"),
    "e2": ("gemma-4-e2b-it-4bit", "238767527555cb75a05732a84dff5d6ba0dd6809"),
    "e4": ("gemma-4-e4b-it-4bit", "475b9088d29754a3379866cf5aeb6b41acd313c2"),
}
EVIDENCE = json.loads((ROOT/"evidence.json").read_text())
RECORDS = EVIDENCE["records"]
EXTERNAL = json.loads((ROOT/"external.json").read_text())
BRIEFS = {}
SIZES = [256, 512, 1024, 2048, 4096, 1024, 512, 2048, 1024, 4096, 1024]
for idx, block in enumerate((ROOT/"checks.txt").read_text().strip().split("\n\n")):
    pair, *checks = block.splitlines()
    random.Random(500+idx).shuffle(checks)
    BRIEFS[idx-1] = (pair.split(), [q.split(" ", 3) for q in checks])
RATIOS = [2, 4, 8, 16]
WRITES = [0, 2, 3, 6]
GRID = ["prefix", "keyword", "extract"]
FROZEN = ("study.py", "external.py", "external.json", "checks.txt", "evidence.json",
          "run.py", "protocol.md", "packets.json", "pack.py")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fields(i, records=RECORDS):
    r = records[i]
    return {i+"s": r["summary"], i+"l": r["limit"]}


def render(lines):
    return "\n".join("[R"+k+"] "+v for k,v in lines.items())


def local(i, n):
    plan = json.loads((ROOT/"packets.json").read_text())[f"{i}-{n}"]
    out = {}
    for k in plan["ids"]:
        out.update(fields(k))
        if k in plan["extra"]:
            out[k+"x"] = plan["extra"][k]
    return out


def parse(text, n=10):
    raw = re.sub(r"[\s,|.;:/\-]+", "", text.upper())
    if re.fullmatch(r"[YN?]{"+str(n)+"}", raw):
        return raw
    matches = re.findall(r"(\d+)[.):]\s*([YN?])", text.upper())
    if ([int(k) for k,_ in matches] == list(range(1,n+1)) and
        not re.sub(r"\d+[.):]\s*[YN?]|[\s,;]+", "", text.upper())):
        return "".join(v for _,v in matches)
    return "!"*n


def terms(s):
    return set(re.findall(r"[a-z0-9]+", s.lower())) - set(
        "a the is an that of on and or in was at a to by were with for from did".split())


def shrink(source, queries, mode, ratio):
    """Whole-field under a word budget. Keep original order after selection."""
    budget = len(render(source).split())//ratio
    qs = list(map(terms, queries))
    groups = {}
    for k,v in source.items():
        groups.setdefault(k[:-1] if mode=="keyword" else k, {})[k] = v
    def score(g):
        words = terms(" ".join(g.values()))
        return sum(len(q & words)/max(1,len(q)) for q in qs)
    options = list(groups.values())
    if mode != "prefix":
        options.sort(key=score, reverse=True)
    keep = set()
    for group in options:
        size = len(render(group).split())
        if size <= budget:
            keep.update(group)
            budget -= size
        elif mode == "prefix":
            break
    return {k:v for k,v in source.items() if k in keep}


def brief(i, n, arm, ext=None, handoff=None):
    if i >= 10:
        qs, passages = zip(*ext[10*(i-10):10*(i-9)])
        source = {str(k)+"p":v for k,v in enumerate(passages)}
        if arm == "extract":
            cut = {}
            for k,(q,p) in enumerate(zip(qs,passages)):
                parts = re.split(r"(?<=[.?!])\s+",p)
                cut[str(k)+"p"] = max(parts,key=lambda s:len(terms(q)&terms(s)))
            source = cut
        elif arm == "bare":
            source = {}
        task = "Answer each question from its matching passage when present. Use Y for yes and N for no. Give your best answer."
        questions = ["R"+str(k)+"p: "+q+"?" for k,q in enumerate(qs)]
    else:
        ids, checks = BRIEFS[i]
        questions = [q[3] for q in checks]
        which = " and ".join("R"+k for k in ids)
        task = ("Audit claims about "+which+". Use only supplied records. R numbers identify sources, s means summary and l means limitation. "
                "Use Y if supported, N if contradicted, ? if information is missing (request more evidence). Calculate differences as needed.")
        if arm in ("links","short","old","read") or arm.startswith("one"):
            records = {**RECORDS, **EVIDENCE["earlier"]} if arm=="old" else RECORDS
            source = {k:v for j in ids for k,v in fields(j,records).items()
                      if arm != "short" or k.endswith("s")}
            if arm.startswith("one"):
                questions = [questions[int(arm[3:])]]
        elif arm=="bare":
            source = {}
        elif arm.startswith("via"):
            source = {"digest":handoff}
        else:
            source = local(i,n)
            if arm=="write":
                return ("Produce an evidence note about "+which+" for another researcher. Keep the two R numbers, results, figures, conflicts and limitations. "
                        "Use only these records. At most 90 words.\n"+render(source),source)
            if "-" in arm:
                mode, ratio = arm.split("-")
                source = shrink(source,questions,mode,int(ratio))
    prompt = (task+(" Output only one answer symbol." if len(questions)==1 else
              " Give all ten answers. Write ten numbered lines, one symbol per item, from 1. through 10. No explanations. Example format for one line: 1. Y")+"\n"
              +render(source)+"\n"+"\n".join(f"{j+1}. {q}" for j,q in enumerate(questions))+"\nAnswers:")
    return prompt,source


def schedule(model, split):
    if split=="dev":
        return [(-1,256,"full"),(-1,256,"short")]
    if split=="repeat":
        return [(10,0,k) for k in ("full","extract","bare")]
    for_local = []
    rng = random.Random(471+list(MODELS).index(model))
    for i,n in enumerate(SIZES[1:]):
        arms = ["full","short","links","bare"]
        if i in WRITES:
            arms += ["write"]
            if model=="g12":
                arms += ["via"+m for m in MODELS]
        if model=="e2":
            arms += [f"{k}-{r}" for k in GRID for r in RATIOS]
            if i in (0,3):
                arms += ["old"]
        elif model=="q4":
            arms += ["extract-4"]
        rng.shuffle(arms)
        for_local.extend((i,n,k) for k in arms)
    # A writer must run before its own consumer.
    if model=="g12":
        for i in WRITES:
            t = (i,SIZES[i+1],"write")
            for_local.remove(t)
            for_local.insert(next(j for j,v in enumerate(for_local) if v[0]==i),t)
    if model=="e2":
        for n in (512,1024,2048,4096,8192,16384):
            for i in (0,3):
                if n!=SIZES[i+1]:
                    for_local += [(i,n,k) for k in ("full","extract-4")]
        for j in range(10):
            for i,n in enumerate(SIZES[1:]):
                for_local.append((i,n,"one"+str(j)))
    for i in range(10,14):
        arms = ["full","bare","extract"]
        rng.shuffle(arms)
        for_local.extend((i,0,k) for k in arms)
    return for_local
