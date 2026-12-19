"""Generated lookup fixtures. No weights, network or private data required."""
from hashlib import sha256
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
REVISION = "50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b"
WEIGHTS = "2a73c6c248601ab904e035548abd8e6abb65ea27dcb5f342fb0a8910eb44173f"


def digest(data):
    return sha256(data).hexdigest()


def identities(*names):
    return {name: digest((HERE / name).read_bytes()) for name in names}


def fixtures(board):
    # A distinct, reset codebook per station. Unique services, eight separate queries.
    r = random.Random(700300 + board)
    services = r.sample(range(1000+400*board, 1400+400*board), 32)
    gates = list("ABCDEFGH"*4)
    r.shuffle(gates)
    rows = list(zip(services, gates))
    sheet = ("Station " + str(board) + ". Use only this departure board. "
             "Find the requested service by its four-digit number. "
             "Return exactly its one capital gate letter with no other text.\n"
             + "".join(f"Service {number} | gate {gate}\n" for number,gate in rows))
    questions = r.sample(sorted(services), 8)
    return [(sheet, f"Requested service {num}. Gate letter?", dict(rows)[num]) for num in questions]


def order(board, repeat):
    return ("fresh", "reuse") if (board+repeat)%2 == 0 else ("reuse", "fresh")


def decision(rows):
    """A descriptive teaching rule, set before the first board is served."""
    fresh = [r for r in rows if r["arm"]=="fresh"]
    reuse = [r for r in rows if r["arm"]=="reuse"]
    same = all(a["tokens"]==b["tokens"] for a,b in zip(fresh,reuse))
    clean = all(not r["late"] and r["stop"]=="end" for r in rows)
    faster = sum(r["total_ns"] for r in reuse) < .9*sum(r["total_ns"] for r in fresh)
    return "reuse" if same and clean and faster else "fresh"


def config():
    return json.loads((HERE/"board_protocol.json").read_bytes())

