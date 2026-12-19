"""Build the printed figure, local interactive table and concise index from observations."""
from html import escape
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from study import PRIMARY, LOADED, QUIET, METHODS, PRICES, load, sign, settings

LABELS = dict(limit="Rate limit", transaction="Transaction", routed="Rerouted",
              record="Record only", handoff="Rerouted + record")
ORDER = list(LABELS)
METRICS = [
    ("useful_per_shift", "Useful / shift"), ("harmful_per_shift", "Harmful / shift"),
    ("queued_per_offer", "Wait / offer"), ("cost_per_useful", "Cost / useful"),
    ("pending_per_stream", "Left in queue"), ("recovered_per_stream", "Repaired"),
    ("loss_per_shift", "Loss / shift")]


def chart(main):
    ink, teal, rust, light = "#132e40", "#00665e", "#844017", "#e9eeef"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 704" role="img" aria-labelledby="t d">',
           '<title id="t">When does an independent check earn its cost?</title>',
           '<desc id="d">Constant arrivals at four review slots. A higher arrival rate raises the harm price '
           'needed to justify another check. At four arrivals it cuts both harmful and useful releases.</desc>',
           '<rect width="760" height="704" rx="14" fill="#fbfcfa"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def text(x, y, words, size=17, fill=ink, anchor="start", weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{weight}" fill="{fill}">{escape(str(words))}</text>')

    def box(x, y, w, h, fill):
        svg.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="{h}" rx="3" fill="{fill}"/>')

    text(24, 33, "A second check has to earn a scarce slot", 25, weight=700)
    text(24, 61, "Model · 4 slots per shift · shared status · irreversible effects", 17)
    text(24, 91, "Lower loss at each price compared with a basic transaction", 18, weight=700)
    for x, name, color in ((24,"Transaction",rust),(228,"Unresolved", "#c0cdd2"),(432,"Alternate source",teal)):
        box(x, 105, 16, 16, color)
        text(x+24, 119, name)
    columns = 8
    for i, (config, method, title) in enumerate(((PRIMARY,"routed","2 offers · reroute"),
                                               (PRIMARY,"handoff","2 · add record"),
                                               (LOADED,"routed","4 offers · reroute"),
                                               (LOADED,"handoff","4 · add record"))):
        row = main["prices"][config.label()][method]
        y = 144 + 41*i
        text(24, y+19, title)
        for x, bounds in enumerate(row["points"]):
            color = dict(lower=teal, higher=rust, open="#c0cdd2", tie="#c0cdd2")[sign(bounds)]
            box(186+columns*x, y, 7.8, 25, color)
        text(737, y+19, f'{row["switch_price"]:.2f}', 16, ink, "end", 700)
    for p in range(0,61,10):
        text(190+columns*p, 320, p, 16, ink, "middle")
    text(24, 350, "Harm price  ·  right column gives the crossing of the two mean losses", 16)
    box(24, 369, 712, 1, "#aabcbf")
    text(24, 402, "At four offers per shift and a harm price of 40", 21, weight=700)
    text(24, 429, "Each column starts at zero and has its own scale. Lower wait can hide drops.", 16)
    arms = main["cells"][LOADED.label()+"-40"]["arms"]
    for j, (field, name) in enumerate(METRICS[:4]):
        left = 187 + j*139
        text(left, 465, name, 16, ink, weight=700)
        high = max(row[field] for row in arms.values())
        for i, key in enumerate(ORDER):
            y = 478 + i*38
            if j == 0:
                text(24,y+17,LABELS[key],16)
            val = arms[key][field]
            box(left, y, 121, 23, light)
            box(left, y+24, 121*val/high, 4, teal if key in ("routed","handoff") else rust)
            text(left+6, y+17, f"{val:.3f}", 16)
    text(24, 688, "64 paired streams of 32 shifts · 90% correct · 80% of errors convincing", 16)
    return "\n".join(svg + ["</g></svg>", ""])


def explorer(main, reserved):
    grid = {}
    for data in (main, reserved):
        for name, row in data["cells"].items():
            grid[data["workload"]+"-"+name] = [
                [[round(row["arms"][policy][key], 4) for key, _ in METRICS] for policy in ORDER],
                row["paired"]["transaction-routed"]["loss"], row["paired"]["limit-routed"]["loss"]]
    options = [
        ("Arrival pattern", [("constant","Even"),("bursts","Alternating bursts")]),
        ("Correct proposals", [(90,"90%"),(70,"70%")]),
        ("Convincing among errors", [(80,"80%"),(10,"10%")]),
        ("Offers per shift", [(2,"2"),(4,"4")]),
        ("Review slots", [(4,"4"),(8,"8")]),
        ("Status source", [("shared","Shared"),("direct","Direct")]),
        ("Effect", [("final","Irreversible"),("repair","Reversible")]),
        ("Harm price", [(40,"40"),(4,"4")])]
    controls = "".join('<label>'+title+'<select>'+''.join(f'<option value="{v}">{name}</option>'
                       for v,name in values)+'</select></label>' for title,values in options)
    columns = ''.join(f'<th scope="col">{name}</th>' for _,name in METRICS)
    initial = grid["constant-"+PRIMARY.label()+"-40"][0]
    table = "".join(f'<tr><th scope="row">{name}</th>'+''.join(f'<td>{v:.3f}</td>' for v in values)+'</tr>'
                    for name,values in zip(LABELS.values(), initial, strict=True))
    return (ROOT / "explorer.template").read_text().replace("@DATA@", json.dumps(grid, separators=(",", ":"))).replace(
        "@CONTROLS@", controls).replace("@COLUMNS@", columns).replace("@TABLE@", table)


def artifacts():
    main, reserved = load(False), load(True)
    summary = {}
    for data in (main, reserved):
        cells = {}
        for spec in (QUIET, PRIMARY, LOADED, LOADED._replace(slots=8), PRIMARY._replace(reversible=True),
                     PRIMARY._replace(correct=70), PRIMARY._replace(shared=False)):
            for price in PRICES:
                key = spec.label()+"-"+str(price)
                cells[key] = data["cells"][key]
        summary[data["workload"]] = dict(cells=cells, conviction=data["conviction"], reroute=data["reroute"],
                                         blind=data["blind"], free_record=data["free_record"],
                                         switches={key: x["routed"]["switch_price"] for key,x in data["prices"].items()})
    return {"tradeoffs.svg": chart(main), "explore.html": explorer(main, reserved),
            "summary.json": json.dumps(summary, sort_keys=True, separators=(",", ":"))+"\n"}


if __name__ == "__main__":
    for name, body in artifacts().items():
        if sys.argv[1:] == ["--write"]:
            (ROOT / name).write_text(body)
        elif (ROOT / name).read_text() != body:
            raise ValueError("Stale artifact " + name)
