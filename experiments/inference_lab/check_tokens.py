"""Optional check of archived prompt IDs and decoded answers, without model loading."""
import argparse
import json
from pathlib import Path

from audit import HERE, board, read, require, sha
from board import digest, fixtures


def check(data, snapshot):
    from tokenizers import Tokenizer
    board(data, verbose=False)
    for f,checksum in data["inputs"].items():
        require(Path(f).name==f and sha(snapshot/f)==checksum,"Different snapshot file "+f)
    tok = Tokenizer.from_file(str(snapshot/"tokenizer.json"))
    for arm in data["arms"]:
        previous = []
        for i,r in enumerate(arm["rows"]):
            sheet,query,expected = fixtures(arm["board"])[i]
            text = "<|im_start|>user\n"+sheet+query+"<|im_end|>\n<|im_start|>assistant\n"
            require(text==r["prompt"] and expected==r["expected"],"Template changed")
            ids = tok.encode(text,add_special_tokens=False).ids
            require(len(ids)==r["prompt_tokens"] and digest(json.dumps(ids).encode())==r["ids_sha256"],
                    "Tokenization changed")
            shared = 0
            if arm["arm"]=="reuse":
                for a,b in zip(previous,ids[:-1]):
                    if a!=b:
                        break
                    shared+=1
            require(shared==r["reused"],"Invalid prefix reuse length")
            previous = ids
            output = r["tokens"][:-1] if r["stop"]=="end" else r["tokens"]
            require(tok.decode(output,skip_special_tokens=False)==r["answer"],"Unexpected output IDs")
    print("Verified snapshot hashes, prompt bytes, token IDs, reuse lengths and decoded answers.")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot",type=Path)
    parser.add_argument("result",type=Path,nargs="?",default=HERE/"board_run.json")
    args = parser.parse_args()
    check(read(args.result),args.snapshot)
