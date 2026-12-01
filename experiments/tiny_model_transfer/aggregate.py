"""Recompute English58 corpus losses from paired document totals."""
import csv
import json
import math
from pathlib import Path

rows = list(csv.DictReader(Path(__file__).with_name("english58-documents.csv").open()))
assert len({(r["corpus"], r["normalized_document_sha256"]) for r in rows}) == len(rows) == 96
for corpus in sorted({r["corpus"] for r in rows}):
    group = [r for r in rows if r["corpus"] == corpus]
    count = sum(int(r["scored_characters"]) for r in group)
    print(json.dumps(dict(corpus=corpus, documents=len(group), characters=count,
                          ngram_wins=sum(float(r["ngram_nats"]) < float(r["mixer_nats"]) for r in group),
                          nats_per_character={m: math.fsum(float(r[m+"_nats"]) for r in group) / count
                                              for m in ("ngram", "mixer")})))
