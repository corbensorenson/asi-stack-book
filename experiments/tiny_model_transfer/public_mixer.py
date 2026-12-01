"""Compare a byte bigram with the same expert plus a skip-bigram on public text."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys
import urllib.request
import zlib

URL = ("https://raw.githubusercontent.com/karpathy/char-rnn/"
       "370cbcd448eb7daf32f21a6be560b70e0b33c4e3/data/tinyshakespeare/input.txt")
DIGEST = "86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed"


def fit(text, lag):
    pairs = Counter(zip(text, text[lag:]))
    totals = Counter(text[:-lag])
    return pairs, totals


def probabilities(text, model, lag):
    pairs, totals = model
    # Both arms score exactly the same target positions with a 256-byte alphabet.
    return [(pairs[context, target] + 0.01) / (totals[context] + 2.56)
            for context, target in zip(text[2-lag:len(text)-lag], text[2:])]


def evaluate(text, models, weights):
    first, second = [probabilities(text, m, i) for i, m in enumerate(models, 1)]
    return {w: -math.fsum(math.log2((1-w)*p + w*q) for p, q in zip(first, second)) / len(first)
            for w in weights}


def packet(models, weight):
    tables = [[[a, b, count] for (a, b), count in sorted(pairs.items())] for pairs, _ in models]
    return len(zlib.compress(json.dumps([weight, tables], separators=(",", ":")).encode(), 9))


def main():
    data = Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else urllib.request.urlopen(URL, timeout=30).read()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected corpus")
    a, b = 8*len(data)//10, 9*len(data)//10
    models = [fit(data[:a], lag) for lag in (1, 2)]
    dev = evaluate(data[a:b], models, (0, 0.05, 0.1, 0.25, 0.5))
    best = min(dev, key=dev.get)
    print(json.dumps(dict(source_sha256=DIGEST, train_bytes=a, dev_bytes=b-a,
                          test_targets=len(data)-b-2, development_bpb=dev,
                          selected_weight=best, test_bpb=evaluate(data[b:], models, (0, best, 0.5)),
                          packed_count_bytes=dict(base=packet(models[:1], 0), fixed_mix=packet(models, 0.5),
                                                  selected=packet(models if best else models[:1], best))),
                     indent=2))


if __name__ == "__main__":
    main()
