"""Equal-chance final review. Reuse the archived simulator in a private module."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARCHIVE = "e134d2e76376803523bbee9edaa2fa9e3dbf1bcc7cd9c1371b4ef836e84d2723"


def load_archive():
    path = ROOT / "oversight.py"
    code = path.read_bytes()
    if sha256(code).hexdigest() != ARCHIVE:
        raise ValueError("oversight.py does not match the archived simulator")
    module = module_from_spec(spec_from_file_location("archived_review", path))
    exec(compile(code, str(path), "exec"), vars(module))
    return module


sim = load_archive()
original = sim.review


def review(policy, draws):
    if policy != "mixed":
        return original(policy, draws)
    u = draws[0][1]
    if type(u) not in (float, int) or not 0 <= u < 1:
        raise ValueError("final draw must be in [0, 1)")
    pair = original(policy, draws)[1:3]
    remaining = [i for i in range(1, 10) if i not in pair]
    return [0, *pair, remaining[int(7 * u)]]


sim.review = review
