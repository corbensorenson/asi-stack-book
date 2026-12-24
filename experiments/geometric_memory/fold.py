"""Post hoc check. Does vector refinement require a loop at inference?"""

import json
import torch
from corpus import ROOT
from panels import panels, VALUE
from study import train, STEPS


@torch.no_grad()
def compare(m):
    # q3 = c*z + (1-c)*(W*z+b). Compose with the readout.
    c = 0.55**3
    affine = c * torch.eye(m.field.in_features) + (1 - c) * m.field.weight
    w = m.read.weight @ affine
    b = m.read.bias + (1 - c) * (m.read.weight @ m.field.bias)
    err = 0.0
    flips = 0
    count = 0
    for name, (xs, _, _) in panels():
        if name not in ("recall128", "reverse128", "overwrite128", "preserve128"):
            continue
        for ids in torch.tensor(xs).split(16):
            x = m.embed(ids)
            x = x + torch.nn.functional.pad(m.prev(x[:, :-1]), (0, 0, 1, 0))
            for block in m.blocks:
                x = block(x)
            folded = torch.nn.functional.linear(m.norm(x[:, -1]), w, b)
            original = m(ids)[:, -1]
            err = max(err, float((original - folded).abs().max()))

            def answer(logits):
                return logits[:, VALUE : VALUE + 5].argmax(-1)

            flips += int((answer(original) != answer(folded)).sum())
            count += len(ids)
    return dict(count=count, max_logit_error=err, flips=flips)


if __name__ == "__main__":
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    model, row = train("vector", 17, STEPS)
    expected = json.loads((ROOT / "runs/vector-17.json").read_bytes())
    if row["weights"] != expected["weights"]:
        raise ValueError("Different trained vector weights")
    print(json.dumps(dict(weights=row["weights"], **compare(model)), sort_keys=True))
