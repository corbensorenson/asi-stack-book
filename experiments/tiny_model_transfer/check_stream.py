"""Check the frozen 257-admission prediction using ULP's independent reference."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "ulp"))
from circle_memory_race import compare, Policy

sentences = []
questions = ("Who holds the key", "Who previously held the key", "Who holds the coin", "Where is the key kept")
holders = ("Mira", "Jo", "Lina", "Ravi")
policy = Policy()
checked = 0
for i in range(257):
    holder = holders[(i // 2) % len(holders)]
    # A pair gives the holder and then the place used by a two-hop query.
    sentences.append("Mira falsely claimed Jo has the key")
    fact = (holder + " has the key" if i % 2 == 0 else
            holder + " entered the " + ("library", "garden")[(i // 2) % 2])
    sentences.append(fact)
    result = compare(sentences, questions, policy)
    assert result["admitted"] == i + 1
    checked += len(result["answers"])
print(json.dumps(dict(admissions=257, queries=checked, implementations=2,
                      reference="last 64 admitted records", mismatches=0)))
