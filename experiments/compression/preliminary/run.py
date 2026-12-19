"""Run offline, one process per checkpoint. Keep incomplete files for inspection."""
import argparse
import datetime as dt
from importlib.metadata import version
import os
import platform
import sys
from time import perf_counter_ns as tick
from study import *

for key in ("HF_HUB_OFFLINE","TRANSFORMERS_OFFLINE","HF_HUB_DISABLE_TELEMETRY"):
    os.environ[key]="1"
os.environ["TOKENIZERS_PARALLELISM"]="false"


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def file_hashes():
    return {k:digest((ROOT/k).read_bytes()) for k in FROZEN}


def writer(directory,model,i):
    return next(r["text"] for r in map(json.loads,(directory/f"{model}-test.jsonl").read_text().splitlines())
                if r.get("i")==i and r["arm"]=="write")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model",choices=MODELS)
    p.add_argument("split",choices=("dev","test","repeat"))
    p.add_argument("directory",type=Path)
    p.add_argument("external",type=Path)
    a = p.parse_args()
    assert __debug__ and a.split!="repeat" or (__debug__ and a.model=="e2")
    raw = a.external.read_bytes()
    assert digest(raw)==EXTERNAL["sha256"]
    ext = json.loads(raw)
    seal = (ROOT/"freeze.json").read_bytes()
    assert json.loads(seal)["files"]==file_hashes()
    name,rev = MODELS[a.model]
    snapshot = Path.home()/".cache/huggingface/hub"/("models--mlx-community--"+name)/"snapshots"/rev
    assert (snapshot/"config.json").is_file()
    a.directory.mkdir(exist_ok=True,parents=True)
    path = a.directory/f"{a.model}-{a.split}.jsonl"
    if path.exists():
        raise FileExistsError(path)
    import mlx.core as mx
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler
    print(now(), name, a.split, flush=True)
    files = {}
    for f in sorted(snapshot.iterdir()):
        if f.suffix in (".json",".safetensors",".jinja",".txt"):
            with f.open("rb") as stream:
                files[f.name]=hashlib.file_digest(stream,"sha256").hexdigest()
    meta = dict(model=a.model, split=a.split, snapshot=rev, freeze=digest(seal),
                packages={k:version(k) for k in ("mlx","mlx-lm","transformers","tokenizers")},
                python=sys.version.split()[0], platform=platform.platform(), files=files)
    mx.set_cache_limit(256*1024**2)
    start = tick()
    model,tok = mlx_lm.load(str(snapshot))
    sampler = make_sampler(temp=0.0)

    def infer(text,cap):
        rendered = tok.apply_chat_template([{"role":"user","content":text}],tokenize=False,
                    add_generation_prompt=True,enable_thinking=False)
        seq = list(mlx_lm.stream_generate(model,tok,rendered,max_tokens=cap,sampler=sampler,prefill_step_size=512))
        mx.synchronize()
        last = seq[-1]
        return dict(text="".join(r.text for r in seq),prompt=digest(text.encode()),
                    rendered=digest(rendered.encode()),inputs=last.prompt_tokens,
                    outputs=last.generation_tokens,stop=last.finish_reason)

    infer("Reply with A.",4)
    meta.update(started=now(), load_warm_ns=tick()-start)
    work = schedule(a.model,a.split)
    high = 0
    with path.open("x",encoding="utf-8") as out:
        def emit(row):
            print(json.dumps(row,separators=(",",":"),ensure_ascii=False),file=out,flush=True)
        emit(meta)
        for j,(i,n,arm) in enumerate(work):
            if n>4096 and high>9*1024**3:
                raise MemoryError("long input safety stop")
            mx.reset_peak_memory()
            start = tick()
            note = writer(a.directory,arm[3:],i) if arm.startswith("via") else None
            prompt,source = brief(i,n,arm,ext,note)
            build = tick()-start
            record = infer(prompt,152 if arm=="write" else 6 if arm.startswith("one") else 36)
            ns = tick()-start
            peak = mx.get_peak_memory()
            high = max(high,peak)
            src = len(tok.encode(render(source), add_special_tokens=False)) if source else 0
            emit(dict(i=i,n=n,arm=arm,**record,fields=list(source),src=src,build_ns=build,ns=ns,peak=peak))
            if (j+1)%10==0 or a.split=="dev" or n>4096:
                print(now(),a.model,j+1,len(work),i,n,arm,src,peak,record["text"][:36],flush=True)
        emit(dict(finished=now()))
    print(now(),a.model,a.split,"complete",len(work),flush=True)


if __name__=="__main__":
    main()
