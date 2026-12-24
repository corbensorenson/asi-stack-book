"""Check the inference lessons against the training records and worked arithmetic."""
import json
import math
import os
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_tested_site_bundle import PUBLIC_COPIES
LAB = ROOT / "experiments/training_journeys"
INF = ROOT / "experiments/inference_lab"
RESOURCES = {"experiments/inference_lab/" + name for name in (
    "README.md", "audit.py", "board.py", "board_protocol.json", "board_run.json",
    "check_tokens.py", "compare.py", "cpu_protocol.json", "cpu_run.json",
    "itinerary.py", "repeat.json", "repeat.py", "serve.py", "test_lab.py")}
sys.path.insert(0, str(LAB))
from journeys import ID, VOCAB, TICKETS, accepts, examples, partition

LESSON = (ROOT / "inference/from-prompt-to-prediction.qmd").read_text()


class TicketPrediction(unittest.TestCase):
    def test_prompt_and_label(self):
        trip = partition()["test"][0]
        self.assertEqual(trip, ("0", "east", "east", "east"))
        (prefix, target), = examples(trip, "ask")
        def row(label):
            line = next(x for x in LESSON.splitlines() if x.startswith("| " + label + " |"))
            return [x.strip(" `") for x in line.split("|")[2:-1]]
        ids = list(map(int, row("Token ID")))
        self.assertEqual(ids, prefix + [target])
        self.assertEqual(row("Symbol"), [VOCAB[i] for i in ids])
        self.assertEqual(row("Available to the machine?"), ["Yes"]*len(prefix) + ["No"])
        self.assertIn(f"number `3` has ID {ID['3']}", LESSON)
        self.assertTrue(accepts(trip, VOCAB[target]))
        self.assertIn(f"{len(VOCAB)} entries", LESSON)
        products = (16*len(prefix) + len(VOCAB))*64
        self.assertIn(f"{products:,}".replace(",", "{,}"), LESSON)

    def test_saved_run(self):
        metrics = json.loads((LAB / "results.json").read_bytes())["runs"]["13"]["sft"]["metrics"]
        rows, guesses = partition()["test"], metrics["answers"]
        self.assertEqual(len(rows), len(guesses))
        self.assertEqual((guesses[0], sum(a in TICKETS for a in guesses),
                          sum(accepts(r, a) for r, a in zip(rows, guesses))), ("@2", 27, 5))
        self.assertIn("first test journey really did produce `@2`", LESSON)
        self.assertIn("27 valid tickets and only five correct destinations", LESSON)

    def test_choice(self):
        scores = [math.log(x) for x in (6, 3, 1)]
        weights = [math.exp(x - max(scores)) for x in scores]
        p = [x / sum(weights) for x in weights]
        values = re.search(r"probabilities are \*\*(.*?)\*\*", LESSON).group(1)
        self.assertEqual([round(x, 2) for x in p], list(map(float, re.findall(r"0\.\d+", values))))
        draw = float(re.search(r"uniform draw is (0\.\d+)", LESSON).group(1))
        self.assertLessEqual(p[0], draw)
        self.assertLess(draw, p[0]+p[1])

    def test_causal_attention(self):
        def attention(t, later):
            keys, values = [0, math.log(3)], [2, later]
            weights = [math.exp(k) for k in keys[:t+1]]
            return sum(w*v for w, v in zip(weights, values))/sum(weights)
        self.assertAlmostEqual(attention(1, 6), 5)
        self.assertEqual(attention(0, 6), attention(0, 1_000_000))
        self.assertNotEqual(attention(1, 6), attention(1, 1_000_000))
        self.assertIn("0.25(2)+0.75(6)=5", LESSON)



class InferenceLessons(unittest.TestCase):
    def test_manifest_and_routes(self):
        import yaml
        book = json.loads((ROOT / "book_structure.json").read_bytes())
        course = book["inference_course"]
        self.assertEqual(len(course["chapters"]), 12)
        pages = [course["guide"], *course["chapters"]]
        self.assertEqual(sorted(pages), sorted(str(p.relative_to(ROOT)) for p in
                                               (ROOT / "inference").glob("*.qmd")))
        config = yaml.safe_load((ROOT / "_quarto.yml").read_bytes())
        self.assertEqual([p for p in config["project"]["render"] if p.startswith("inference/")], pages)
        self.assertIn({"part": course["title"], "chapters": pages}, config["book"]["chapters"])
        guide = (ROOT / pages[0]).read_text()
        for paths in (config["project"]["resources"], PUBLIC_COPIES):
            self.assertEqual({x for x in paths if x.startswith("experiments/inference_lab/")}, RESOURCES)
        for name in RESOURCES:
            self.assertIn(f"(../{name})", guide)
            self.assertTrue((ROOT/name).is_file())
        for page in pages[1:]:
            text = (ROOT / page).read_text()
            self.assertIn(f"({Path(page).name})", guide)
            self.assertIn("(guide.qmd)", text)
            for field in ("accTitle: ", "accDescr: "):
                self.assertEqual(text.count(field), 1, page)
            self.assertEqual(text.count("<details>"), text.count("</details>"))
            self.assertGreaterEqual(text.count("<details>"), 3)
            self.assertIn("## Researcher's bench",text)
            self.assertNotRegex(text,r"colleagues, `+\d")

    @unittest.skipUnless(os.environ.get("INFERENCE_SITE"),"requires the full rendered site and Reader")
    def test_rendered_courses(self):
        site = Path(os.environ["INFERENCE_SITE"]).resolve(strict=True)
        course = json.loads((ROOT/"book_structure.json").read_bytes())["inference_course"]
        pages = {Path(name).with_suffix(".html").as_posix()
                 for name in [course["guide"], *course["chapters"]]}
        hits = {r["href"] for r in json.loads((site/"search.json").read_bytes())}
        self.assertFalse(pages-hits)
        for name in RESOURCES:
            self.assertEqual((site/name).read_bytes(), (ROOT/name).read_bytes())
        for pattern in [*sorted(pages), "index.html", "reader/chapters/unit-23-*.html",
                        "chapters/fast-generation-architectures.html",
                        "training/experimental-training-science.html","appendices/F_changelog.html"]:
            page, = site.glob(pattern)
            main = page.read_text().split("<main ",1)[1].split("</main>",1)[0]
            if pattern in pages and pattern!="inference/guide.html":
                self.assertEqual(main.count('class="asi-diagram-text"'),1,pattern)
                self.assertIn("<math",main,pattern)
                self.assertNotIn("<span class=\"math ",main)
            found = set()
            for href in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',main):
                uri = urlsplit(href)
                if uri.scheme or uri.netloc or not uri.path:
                    continue
                target = (page.parent/unquote(uri.path)).resolve()
                name = target.relative_to(site).as_posix()
                if pattern not in pages and not name.startswith("inference/"):
                    continue
                self.assertTrue(target.is_file(), (pattern,href))
                if uri.fragment:
                    self.assertIn(f'id="{unquote(uri.fragment)}"',target.read_text(),(pattern,href))
                found.add(name)
            self.assertTrue(found & pages,pattern)
            if pattern=="inference/guide.html":
                self.assertFalse((pages|RESOURCES)-found-{pattern})

    def test_filters_and_order(self):
        from fractions import Fraction as F
        text = (ROOT / "inference/choosing-an-output.qmd").read_text()
        p = [F(x) for x in re.findall(r"^\| `@\d` \| (0\.\d+) \|", text, re.M)]
        self.assertEqual(sum(p), 1)

        def nucleus(row, threshold):
            for count in range(1, len(row)+1):
                if sum(row[:count]) >= threshold * sum(row):
                    return row[:count]
            raise ValueError(threshold)

        def hit(row):
            return p[2]/sum(row) if p[2] in row else 0

        self.assertEqual(hit(nucleus(p, F(".75"))), F(8, 45))
        self.assertEqual(hit(nucleus(p, F(".74"))), 0)
        self.assertEqual([x for x in p if x >= max(p)*F(".32")], p[:3])
        cooled = [x*x for x in p]
        self.assertEqual(sum(cooled), F(".3432"))
        self.assertEqual(nucleus(cooled, F(".75")), cooled[:2])
        for cutoff, first in [(F(".75"), F(".40")), (F(".70"), 0)]:
            self.assertEqual(hit(nucleus(p, cutoff)[1:]), first)
            self.assertEqual(hit(nucleus(p[1:], cutoff)), F(".40"))

    def test_roofline(self):
        text = (ROOT / "inference/inference-cost.qmd").read_text()
        for tokens in (1, 32, 100, 200):
            compute = 8e9 * tokens / 1e14
            transfer = 8e9 / 1e12
            step = max(compute, transfer)
            self.assertIn(f"| {tokens} | {1000*compute:g} ms | {1000*transfer:g} ms | "
                          f"{1000*step:g} ms | {tokens/step:,.0f} tokens/s |", text)
        self.assertIn(f"**{4*64*sum(range(1, 101)):,}**", text)
        self.assertIn(f"**{4*64*101:,}**", text)
        self.assertIn(f"{32 / ((8+32)*1e9/1e12):g} tokens/s", text)

    def test_cache_table_and_margin(self):
        text = (ROOT / "inference/attention-and-state.qmd").read_text()
        def memory(n):
            return f"{n//2**30} GiB" if n >= 2**30 else f"{n//2**20} MiB"
        for length in (2048, 8192, 32768, 131072):
            single = 2 * length * 32 * 8 * 128 * 2
            self.assertIn(f"| {length:,} | {memory(single)} | {memory(8*single)} |", text)
        for heads in (1, 8, 32):
            self.assertIn(f"| {heads} | {32//heads} | {memory(2*8192*32*heads*128*2)} |", text)
        self.assertIn(f"{6*2**30//(8*131072):,}", text)
        self.assertLess(3 - .0006, 2.999 + .0006)
        self.assertIn("2.9994", text)
        self.assertIn("2.9996", text)

    def test_rounded_group(self):
        from decimal import Decimal as D, ROUND_HALF_UP
        text = (ROOT / "inference/precision-and-quantization.qmd").read_text()
        weights = list(map(D, ["0.52", "0.48", "0.13", "-1.39"]))
        for radius, expected, win in [("1.4", "0.0517", False), ("0.78", "0.1950", True)]:
            step = D(radius)/3
            codes = [min(3, max(-3, int((w/step).to_integral_value(ROUND_HALF_UP))))
                     for w in weights]
            rebuilt = [step*i for i in codes]
            self.assertEqual(rebuilt[0] > D("0.50"), win)
            mae = sum(abs(x-y) for x,y in zip(weights, rebuilt))/len(weights)
            self.assertEqual(round(mae, 4), D(expected))
            if not win:
                for x, i, y in zip(weights, codes, rebuilt):
                    show = lambda z: f"{z:.4f}".replace("-", "−")
                    row = f"| {x} | {i} | {show(y) if i else 0} | {show(y-x)} |"
                    self.assertIn(row.replace("-", "−"), text)
        self.assertIn(f"{(10**9//64)*(4*64+24)//8:,} bytes", text)

    def test_online_softmax(self):
        text = (ROOT / "inference/kernels-and-hardware.qmd").read_text()
        scores, values = [0, math.log(3), math.log(6)], [2, 6, 8]
        expected = sum(v*math.exp(s) for v,s in zip(values,scores))/sum(map(math.exp,scores))
        for order in ((0,1,2), (2,1,0), (0,2,1)):
            peak, mass, weighted = -math.inf, 0, 0
            for i in order:
                new = max(peak, scores[i])
                decay = math.exp(peak-new)
                increment = math.exp(scores[i]-new)
                mass = mass*decay + increment
                weighted = weighted*decay + increment*values[i]
                peak = new
            self.assertAlmostEqual(weighted/mass, expected)
        self.assertIn(f"**{expected:g}**", text)
        self.assertIn(f"**{4096**2*2*4//2**20} MiB**", text)
        self.assertIn(f"{300/(4-2.5):g}$ calls", text)

    def test_speculation(self):
        from fractions import Fraction as F
        text = (ROOT / "inference/speculative-generation.qmd").read_text()
        p, q = [F(".30"), F(".70")], [F(".80"), F(".20")]
        direct = [b*min(1, a/b) for a,b in zip(p,q)]
        rejection = 1-sum(direct)
        self.assertEqual(direct[0] + rejection*p[0], F(".45"))
        self.assertEqual([direct[0], direct[1]+rejection], p)
        self.assertIn("=0.45$", text)
        # Count each possible prefix length with its own stop probability.
        a = F(4, 5)
        expected = sum((i+1)*a**i*(1-a) for i in range(3)) + 4*a**3
        self.assertIn(f"**{float(expected):g} tokens per cycle**", text)
        self.assertIn(f"**{float(expected*20):g} ms**", text)

    def test_cache_allocation(self):
        text = (ROOT / "inference/memory-and-reuse.qmd").read_text()
        events = re.findall(r"^\| [A-Z][^|]*\| [A-C —]+ \| [A-C —]+ \| (\d+) \|$", text, re.M)
        # With two readers, only one full page survives an append as a shared object.
        self.assertEqual(list(map(int,events)), [7, 7, 8+7-4, 8*2-4, 8])
        for payload, decode in [(512,0), (256,18)]:
            milliseconds = 1000*payload/4096 + 12 + decode
            self.assertIn(f"**{milliseconds:g} ms**",text)
        self.assertIn(f"{.5/.098:.2f} GiB/s",text)

    def test_serving_schedule(self):
        text = (ROOT / "inference/serving-a-queue.qmd").read_text()
        # Independently add the launch, prefill and reader components for each step.
        from itertools import accumulate
        times = list(accumulate(1+tokens+reader for tokens,reader in
                                [(2,1), (2,1), (2,1), (2,0), (2,0)]))
        self.assertEqual(times, [4, 8, 12, 15, 18])
        self.assertIn(f"{times[1]-1} ms wait",text)
        self.assertIn(f"{times[-2]} and {times[-1]} ms",text)
        self.assertIn(f"**{3*2+1+8+2-1} ms**",text)

    def test_distributed_bill(self):
        text = (ROOT / "inference/distributed-inference.qmd").read_text()
        ms = 2*(4-1)*(.005+1000*16/(4*50*1024))
        self.assertIn(f"**{ms:g} ms**",text)
        self.assertIn(f"{ms-.4:g} ms",text)
        self.assertIn(f"**{4+7+3*7} ms**",text)
        self.assertIn(f"{1000/(80-5-15):.2f}",text)

    def test_selector(self):
        text = (ROOT / "inference/adaptive-inference.qmd").read_text()
        # Only the introductory example starts with a count of correct answers.
        example = text.split("{#repair-versus-harm}", 1)[1].split("\n## ", 1)[0]
        rows = re.findall(r"^\| [a-zA-Z]+ \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", example,re.M)
        self.assertEqual(len(rows),3)
        net = []
        for row in rows:
            initial, repairs, harms, final = map(int,row)
            self.assertEqual(initial+repairs-harms,final)
            net.append((final-initial)/100)
        self.assertIn(f"{max(net)-sum(net)/3:.3f} answers",text)
        self.assertIn(f"{int(rows[1][0])+int(rows[1][1])} correct",text)

    def test_inference_statistics(self):
        import statistics
        text = (ROOT / "inference/experimental-inference.qmd").read_text()
        diffs = [1]*7+[-1]*3+[0]*30
        se = statistics.stdev(diffs)/math.sqrt(len(diffs))
        self.assertIn(f"{se:.4f}",text)
        outcomes = sum(math.comb(10,i) for i in range(11) if abs(i-5)>=2)
        self.assertIn(f"{outcomes/2**10:g}",text)
        self.assertIn(f"${(1.2+.002*110)/80:.5f}",text)
        self.assertIn(f"={sum(range(101,105))}$",text)

    def test_cpu_observations(self):
        from statistics import median
        text = (ROOT/"inference/attention-and-state.qmd").read_text()
        data = json.loads((INF/"cpu_run.json").read_bytes())
        names = ["full","cached","batch","batch_cached","draft","speculative","grid4","rule"]
        for name in names:
            sweep = [x[name]/1e6 for x in data["sweeps_ns"]]
            digs = 3 if name=="rule" else 2
            score = sum(x["outputs"][name]==x["outputs"]["rule"] for x in data["rows"])
            self.assertIn(f"| {score} | {median(sweep):.{digs}f} | "
                          f"{min(sweep):.{digs}f}–{max(sweep):.{digs}f} |",text)
        text = (ROOT/"inference/speculative-generation.qmd").read_text()
        cycles = [c for x in data["rows"] for c in x["cycles"]]
        proposed = sum(len(c["proposed"]) for c in cycles)
        kept = 0
        for c in cycles:
            for a,b in zip(c["proposed"],c["target"]):
                if a!=b:
                    break
                kept+=1
        self.assertIn(f"**{kept} of {proposed} proposals**",text)
        self.assertIn(f"{len(cycles)} cycles",text)

    def test_board_observations(self):
        from statistics import median
        text = (ROOT/"inference/memory-and-reuse.qmd").read_text()
        data = json.loads((INF/"board_run.json").read_bytes())
        total = []
        for name in ("fresh","reuse"):
            arms = [a for a in data["arms"] if a["phase"]=="confirmation" and a["arm"]==name]
            requests = [r for a in arms for r in a["rows"]]
            sessions = [sum(x["total_ns"] for x in a["rows"])/1e9 for a in arms]
            total.append(sum(sessions))
            self.assertEqual(len({r["prompt_sha256"] for r in requests}),32)
            self.assertEqual(sum(r["correct"] and not r["late"] for r in requests),64)
            self.assertIn(f"{sum(sessions):.2f} s",text)
            self.assertIn(f"{min(sessions):.2f}–{max(sessions):.2f} s",text)
            for first, metric in [(True,"total_ns"),(False,"total_ns"),(False,"prefill_ns")]:
                ms = median(r[metric] for r in requests if (r["index"]==0)==first)/1e6
                self.assertIn(f"{ms:,.0f} ms",text)
            self.assertIn(f'{max(a["peak_active_bytes"] for a in arms)/2**30:.2f} GiB', text)
        self.assertIn(f"{total[0]/total[1]:.2f}×",text)

    def test_second_run(self):
        from hashlib import sha256
        packet = json.loads((INF/"repeat.json").read_bytes())
        for kind in ("board", "cpu"):
            raw = (INF/(kind+"_run.json")).read_bytes()
            diff = packet[kind]
            self.assertEqual(sha256(raw).hexdigest(), diff["base"])
            data = json.loads(raw)
            for path, new in diff["edits"]:
                node = data
                for key in path[:-1]:
                    node = node[key]
                node[path[-1]] = new
            result = json.dumps(data, indent=2, ensure_ascii=kind=="cpu")+"\n"
            self.assertEqual(sha256(result.encode()).hexdigest(), diff["second"])
            if kind=="board":
                times = []
                lesson = (ROOT/"inference/memory-and-reuse.qmd").read_text()
                for name in ("fresh","reuse"):
                    rows = [r for a in data["arms"] if a["phase"]=="confirmation"
                            and a["arm"]==name for r in a["rows"]]
                    self.assertEqual(sum(r["correct"] and not r["late"] for r in rows),64)
                    times.append(sum(r["total_ns"] for r in rows)/1e9)
                    self.assertIn(f"{times[-1]:.3f} s",lesson)
                self.assertIn(f"{times[0]/times[1]:.2f}×",lesson)


if __name__ == "__main__":
    unittest.main()
