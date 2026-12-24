"""Compare trained projections on macOS/arm64. No model download."""

import json
import platform
import subprocess
import sys
import numpy as np
import torch
from core import unit, derivative
from train import ROOT, HERE, load, setup, guard, sha
from measure import panel, digits


def quant(a, lim):
    scale = a.abs().amax(-1, keepdim=True).clamp_min(1e-12) / lim
    raw = a / scale
    return (raw.abs() + 0.5).floor().copysign(raw).clamp(-lim, lim), scale


def reference(m, x, bits):
    def linear(layer, z):
        if bits == 32:
            return layer(z)
        w, ws = quant(layer.weight, 7 if bits == 4 else 127)
        a, s = quant(z, 127)
        # 384 * 127**2 < 2**24, exact integer accumulation in float32.
        return (a @ w.T) * s * ws.T + (layer.bias if layer.bias is not None else 0)

    s = unit(linear(m.start, x))
    d = linear(m.drive, x)
    for _ in range(3):
        h = (linear(m.feedback, s) + d).tanh()
        if m.kind == "llg":
            v = derivative(s.unflatten(-1, (-1, 3)), h.unflatten(-1, (-1, 3)))
            s = unit(s + 0.5 * v.flatten(-2))
        else:
            s = s + 0.25 * (h - s)
    return linear(m.read, s)


def build():
    subprocess.run(
        [
            "clang++",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-O3",
            "-mcpu=apple-m1",
            str(HERE / "head.cpp"),
            "-o",
            str(ROOT / "head"),
        ],
        check=True,
    )


@torch.no_grad()
def run(w, arm, order):
    m, meta = load(w, arm, 19)
    x = m.evidence(*panel(96)[:2], stream=True)[0]
    source = ROOT / "temp.bin"
    out = ROOT / "out.bin"
    try:
        with source.open("wb") as f:
            x.numpy().tofile(f)
            for layer in (m.start, m.drive, m.feedback, m.read):
                for v in layer.parameters():
                    v.numpy().tofile(f)
        result = []
        for bits in order:
            raw = subprocess.check_output(
                [ROOT / "head", source, str(w), str(bits), arm, out], text=True
            )
            reps = [list(map(int, r.split())) for r in raw.splitlines()]
            z = torch.from_numpy(np.fromfile(out, dtype=np.float32).reshape(2048, 16))
            ref = reference(m, x, bits)
            a = ref.argmax(1)
            b = z.argmax(1)
            mismatch = int(a.ne(b).sum())
            error = (z - ref).abs().amax(1)
            if (
                not torch.isfinite(error).all()
                or mismatch > 4
                or (bits == 32 and error.max() > 1e-3)
            ):
                raise ValueError((w, arm, bits, mismatch, float(error.max())))
            result.append(
                dict(
                    width=w,
                    arm=arm,
                    bits=bits,
                    weight=meta["weights"],
                    pred=digits(b),
                    ref=digits(a),
                    max_error=float(error.max()),
                    median_error=float(error.median()),
                    trials=reps,
                )
            )
            print(
                w,
                arm,
                bits,
                mismatch,
                round(float(error.max()), 6),
                reps[2][:4],
                flush=True,
            )
        return result
    finally:
        source.unlink(missing_ok=True)
        out.unlink(missing_ok=True)


if __name__ == "__main__":
    setup()
    guard()
    build()
    record = dict(
        machine=platform.machine(),
        cpu=subprocess.check_output(
            ["sysctl", "-n", "machdep.cpu.brand_string"], text=True
        ).strip(),
        system=platform.mac_ver()[0],
        compiler=subprocess.check_output(
            ["clang++", "--version"], text=True
        ).splitlines()[0],
        source=sha((HERE / "head.cpp").read_bytes()),
        runs=[],
    )
    if "--check" in sys.argv:
        run(96, "llg", [32, 8, 4])
    else:
        for w in (96, 384):
            for a in ("fusion", "llg"):
                for order in ([32, 8, 4], [4, 8, 32]):
                    record["runs"].extend(run(w, a, order))
        (ROOT / "native.json").write_text(json.dumps(record, allow_nan=False))
