"""After inspection of E2B replies. Accept explicit field labels as a second grammar."""

import re
from values import canon


def labelled(c, raw):
    bindings = {canon(k): [] for k in c["query"]}
    options = [canon(v) for v in c["options"]] + ["unknown"]
    # A field value may immediately follow its key on the next line.
    raw = re.sub(
        r"(?im)^(name[ \t]*=[^,=\r\n]+)\r?\n[ \t]*(value[ \t]*=)", r"\1, \2", raw
    )
    for line in raw.splitlines():
        line = canon(line)
        m = re.fullmatch(r"name\s*=\s*([^,=]+),\s*value\s*=\s*(.*)", line)
        if m:
            left, right = m.groups()
        elif "=" in line:
            left, right = line.split("=", 1)
        else:
            continue
        if canon(left) in bindings:
            bindings[canon(left)].append(canon(right))
    return "".join(
        "ABCDE"[options.index(v[0])] if len(v) == 1 and v[0] in options else "?"
        for v in bindings.values()
    )
