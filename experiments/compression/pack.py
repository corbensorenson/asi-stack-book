"""Pack by Qwen tokenizer length before running models."""
from study import *
from tokenizers import Tokenizer

name,rev = MODELS["q4"]
tok = Tokenizer.from_file(str(Path.home()/".cache/huggingface/hub"/("models--mlx-community--"+name)/"snapshots"/rev/"tokenizer.json"))

def count(s):
    return len(tok.encode(s, add_special_tokens=False).ids)

packets = {}
for i,(ids,_) in BRIEFS.items():
    distract = [k for k in RECORDS if k not in ids+["3","4"]]
    random.Random(i+210).shuffle(distract)
    for n in sorted({SIZES[i+1]} | ({512,1024,2048,4096,8192,16384} if i in (0,3) else set())):
        keys = list(ids)
        used = sum(count(render(fields(k)))+1 for k in keys)
        for k in distract if i>=0 else []:
            m = count(render(fields(k)))+1
            if used+m <= n:
                used += m
                keys.append(k)
        keys = keys[2:]
        keys.insert(len(keys)//5, ids[i%2])
        keys.insert((len(keys)*4+4)//5, ids[1-i%2])
        extra = {}
        if n>4096:
            for k in keys:
                if k in ids:
                    continue
                text = " ".join(RECORDS[k]["extra"])
                m = count(render({k+"x":text}))+1
                if used+m <= n:
                    used += m
                    extra[k] = text
        packets[f"{i}-{n}"] = dict(ids=keys, extra=extra)
        print(i,n,len(keys),used)
(ROOT/"packets.json").write_text(json.dumps(packets,ensure_ascii=False,indent=1)+"\n")
