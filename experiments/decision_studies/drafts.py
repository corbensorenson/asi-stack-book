"""Chapter 64. Eight public arithmetic examples, four fresh calls apiece."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from score import sealed

EXAMPLES = [(17,13,3),(43,9,12),(29,24,7),(35,31,9),(79,11,6),(23,14,8),(5,7,1),(9,4,2)]


def stream():
    for i,(a,b,c) in enumerate(EXAMPLES):
        for wording in ("Calculate","Work out","Estimate exactly","Give"):
            yield i,dict(prompt=f"{wording} the last digit of {a} times {b} plus {c}. "
                                "Answer with a single digit.",grammar=["0123456789"])


def prepare(directory):
    directory.mkdir()
    raw="".join(json.dumps(r)+"\n" for _,r in stream()).encode()
    (directory/"worker.in").write_bytes(raw)
    print(sha256(raw).hexdigest())


def curve(folder):
    header,*rows=sealed(folder/"worker.out")
    if header!=json.loads(Path(__file__).with_name("qwen.json").read_bytes()):
        raise ValueError("wrong snapshot")
    grouped=[[] for _ in EXAMPLES]
    for offset,((i,r),answer) in enumerate(zip(stream(),rows,strict=True)):
        if (answer["seed"]!=67700+offset or answer["prompt_sha256"]!=sha256(r["prompt"].encode()).hexdigest()):
            raise ValueError("changed stream")
        a,b,c=EXAMPLES[i]
        digit=answer["text"]
        ok=len(digit)==1 and digit in r["grammar"][0] and answer["seconds"]<=30
        # Cheap parity screen ignores carries above the units digit.
        grouped[i].append((digit if ok else None, ok and int(digit)%2==((a%2)*(b%2)+c)%2,
                           answer["input"]+answer["output"],answer["seconds"]))
    results=[]
    for n in (1,2,3,4):
        correct=available=total=stopped=selected=examined=0
        for (a,b,c),group in zip(EXAMPLES,grouped):
            target=str((a*b+c)%10)
            total+=sum(r[2] for r in group[:n])
            correct+=group[0][0]==target
            available+=any(r[0]==target for r in group[:n])
            for digit,passed,tokens,_ in group[:n]:
                stopped+=tokens
                examined+=1
                if passed:
                    selected+=digit==target
                    break
        results.append(dict(n=n,first=correct,any_correct=available,all_tokens=total,parity_correct=selected,
                            parity_checks=examined,parity_tokens=stopped))
    print(json.dumps(dict(curve=results,seconds=sum(r["seconds"] for r in rows),
                          outputs=sum(r["output"] for r in rows)),indent=2))


if __name__=="__main__":
    {"prepare":prepare,"curve":curve}[sys.argv[1]](Path(sys.argv[2]))
