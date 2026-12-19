"""Nine invented teaching problems. Python 3.10+, no downloads.
Run python3 investigations.py 1 (or omit the number for all).
The printed times are local diagnostics, never a performance claim.
"""
import argparse
import heapq
import itertools
import math
import random
import statistics as stats
import time

# Document, bag of words, and a hand-built two-dimensional representation.
DOCS = {
    "A": ("depot pickup friday", (1, 0)),
    "B": ("depot collection monday", (.8, .6)),
    "C": ("depot correction replaces A", (.6, .8)),
    "D": ("depot pickup map", (0, 1)),
    "E": ("south pickup friday", (0, 1)),
    "F": ("depot lunch", (0, 1)),
    "G": ("refund form", (0, 1)),
    "H": ("late bus", (0, 1)),
    "I": ("collection crates", (0, 1)),
    "J": ("pickup address", (0, 1)),
    "K": ("monday freight", (0, 1)),
    "L": ("south locker", (0, 1)),
}


def retrieve(fault="clean"):
    """Find both the current notice B and its correction receipt C."""
    if fault not in ("clean", "index", "rank", "pack", "answer", "literal"):
        raise ValueError(fault)
    start = time.perf_counter_ns()
    docs = dict(DOCS)
    if fault == "index":
        del docs["C"]
    query = {"depot", "pickup"}
    lexical = {k: len(query.intersection(t.split())) for k, (t, _) in docs.items()}
    dense = {k: x / math.hypot(x, y) for k, (_, (x, y)) in docs.items()}

    def rank(scores):
        return sorted(scores, key=lambda k: (-scores[k], k))

    lists = [rank(lexical), rank(dense)]
    fused = {k: sum(1/(2 + order.index(k) + 1) for order in lists) for k in docs}
    pool = rank(fused)[:4]
    if fault == "rank":
        pool = pool[:2]
    # Revision metadata is independent of the answer and of the gold label.
    tags = {"A": -1, "B": 1, "C": 1}
    order = sorted(pool, key=lambda k: -(fused[k] + tags.get(k, 0)))
    if fault == "literal":
        order = lists[0]
    chosen = order[:2]
    packet = chosen[:1] if fault == "pack" else chosen
    gold = {"B", "C"}
    complete = gold.issubset(packet)
    answer = ("Friday" if fault == "answer" else "Monday") if complete else "hold"
    return dict(pool=pool, selected=chosen, packet=packet,
                recall=len(gold.intersection(chosen))/2, complete=complete, answer=answer,
                citation=None if answer == "hold" else complete and answer == "Monday",
                microseconds=(time.perf_counter_ns()-start)/1000)


def search():
    return {k: retrieve(k) for k in ("literal", "clean", "index", "rank", "pack", "answer")}


def paired(copies=1):
    if not isinstance(copies, int) or copies < 1:
        raise ValueError("need positive integer repetitions")
    # Each signed change is a difference in qualified counts per ten queries.
    counts = [2, 1, 0, -1, 2, -2, 1, 1]
    groups = [[v/10]*copies for v in counts]
    means = [stats.mean(g) for g in groups]
    rows = list(itertools.chain.from_iterable(groups))
    def se(xs):
        return stats.stdev(xs)/math.sqrt(len(xs))
    tail = sum(abs(sum(x*y for x,y in zip(signs, counts))) >= abs(sum(counts))
               for signs in itertools.product((-1,1), repeat=len(means)))
    return dict(n=len(means), gain=stats.mean(means), naive=se(rows), clustered=se(means),
                flips=tail, planned=math.ceil(((1.96+.84)*.15/.05)**2))


def experiment():
    return paired(), paired(10)


def reliability():
    # Separate calibration labels, audit labels, then a shifted audit.
    fit = [[1,0,0,0], [1,1,1,0]]
    audit = [[0,0,1,0], [0,1,1,1]]
    shift = [[0,0,0,0], [1,0,0,0]]
    raw = [.05, .95]
    fitted = list(map(stats.mean, fit))

    def score(data, ps):
        return stats.mean((y-p)**2 for p, ys in zip(ps, data) for y in ys)

    # Separate split-conformal calibration scores (1 - mass on true class).
    residuals = [.1, .12, .2, .22, .3, .35, .4, .55, .8]
    q = sorted(residuals)[math.ceil((len(residuals)+1)*.8)-1]
    sets = [[i for i,m in enumerate((1-p,p)) if 1-m <= q] for p in (.25,.5,.75)]
    # Gain relative to automatic release, assuming perfect review costs 1.
    queue = [(name, round((1-p)*loss-1, 4)) for name,p,loss in
             [("notice",.75,12), ("fare",.5,3), ("map",.25,2)]]
    return dict(brier=[score(data, ps) for data in (audit,shift) for ps in (raw,fitted)],
                diagram=[(p, stats.mean(ys)) for p,ys in zip(raw,audit)], q=q,
                sets=sets, review=max(queue,key=lambda item:item[1]))


def rivals():
    # Three observations per project. Future status is deliberately forbidden.
    train = [(p, x, int(x == 5 or (x == 4 and p == 3)))
             for p in range(12) for x in (None, p%6, (p+1)%6)]
    test = [(p, x, int(x == 5 or (p == 16 and x is None)))
            for p in range(12,18) for x in (None, p%6, (p+1)%6)]
    median = stats.median(x for _,x,_ in train if x is not None)

    def features(x):
        return (1, ((median if x is None else x)-median)/2, int(x is None))

    def prob(w, x):
        return 1/(1+math.exp(-sum(a*b for a,b in zip(w, features(x)))))

    def rate(rows):
        return stats.mean(y for _,_,y in rows)

    w = [0.,0.,0.]
    for _ in range(400):
        errors = [(prob(w,x)-y, features(x)) for _,x,y in train]
        w = [v-.3*stats.mean(e*f[j] for e,f in errors) for j,v in enumerate(w)]

    def stump(cut):
        left,right = [[r for r in train if (features(r[1])[1] > cut)==side]
                      for side in (False,True)]
        return cut, rate(left), rate(right)

    def predict(tree,x):
        cut,lo,hi = tree
        return hi if features(x)[1] > cut else lo

    def loss(tree):
        return sum((predict(tree,x)-y)**2 for _,x,y in train)

    tree = min((stump((k-median)/2) for k in range(5)),key=loss)

    def audit(ps):
        ys = [y for _,_,y in test]
        tp = sum(p>=.2 and y==1 for p,y in zip(ps,ys))
        fp = sum(p>=.2 and y==0 for p,y in zip(ps,ys))
        fn = sum(ys)-tp
        return dict(precision=tp/(tp+fp) if tp+fp else None, recall=tp/sum(ys),
                    brier=stats.mean((p-y)**2 for p,y in zip(ps,ys)), cost=fp+4*fn,
                    calibration_gap=stats.mean(ps)-rate(test))
    return dict(constant=audit([rate(train)]*len(test)),
                logistic=audit([prob(w,x) for _,x,_ in test]),
                tree=audit([predict(tree,x) for _,x,_ in test]),
                leak=audit([y for _,_,y in test]), split=tree, weights=w)


def track(method, blocked=False):
    graph = {"S":[("G",9),("A",2),("B",1)], "A":[("G",2)], "B":[("G",6)]}
    h = {"S":3,"A":2,"B":6,"G":0}
    if method not in ("bfs", "ucs", "astar"):
        raise ValueError(method)
    serial = itertools.count()
    todo = [(0,next(serial),0,"S")]
    best = {}
    expanded = []
    while todo:
        _,_,g,path = heapq.heappop(todo)
        node = path[-1]
        if node == "G":
            return path,g,expanded
        if best.get(node,math.inf) <= g:
            continue
        best[node] = g
        expanded.append(node)
        for v,cost in graph[node]:
            if blocked and node=="A" and v=="G":
                continue
            priority = len(path) if method=="bfs" else g+cost+(h[v] if method=="astar" else 0)
            heapq.heappush(todo,(priority,next(serial),g+cost,path+v))
    raise ValueError("unreachable")


def plans():
    routes = [track(m,b) for b in (False,True) for m in ("bfs","ucs","astar")]
    # Reward on arrival is ten minus the last edge cost. Failure ends the trip.
    a = .75*(10-2)+.25*(-4)
    b = 10-6
    options = {"A": -2+.9*a, "B":-1+.9*b, "G":10-9}
    return dict(routes=routes, backup=options, permitted=max(options[k] for k in ("A","G")),
                td=2+.5*(-1+.9*b-2))


def review(no_support=False):
    # (reviewed successes, reviewed total, automatic successes, automatic total)
    cells = [(9,10,72,90),(36,90,3,10)]
    if no_support:
        cells[0] = (0,0,72,90)
    crude = [sum(r[j] for r in cells)/sum(r[j+1] for r in cells) for j in (0,2)]
    if any(not n or not m for _,n,_,m in cells):
        return crude,None,None
    adjusted = [stats.mean(r[j]/r[j+1] for r in cells) for j in (0,2)]
    weights = [(n+m)/n for _,n,_,m in cells]
    return crude,adjusted,weights


def cause():
    return review(),review(True)


def signs():
    # Two patches: pictogram and digit. Digit 7 is a horizontal and a right stroke.
    rail, bus = (1,1,0,0), (0,0,1,1)
    seven, one = (1,1,0,1), (0,1,0,1)
    def encode(icon,digit):
        a,b,c,d = icon
        return ((a+b)/2,(c+d)/2,sum(digit)/4)

    images = [encode(rail,seven), encode(bus,one)]
    captions = [(1,0,0),(0,1,0)]
    logits = [[sum(x*y for x,y in zip(image,text))/2 for text in captions]
              for image in images]
    loss = stats.mean(math.log(sum(map(math.exp,row)))-row[i] for i,row in enumerate(logits))

    def read(digit, feed, fresh):
        result = 7 if digit==seven else 1 if digit==one else None
        return dict(category=encode(rail,digit or [0]*4)[:2], read=result,
                    publish=bool(fresh and result is not None and result==feed))

    return logits, loss, [read(seven,7,True),read(None,7,True),read(seven,7,False),
                          read(seven,1,True),read(one,1,True)]


def patch():
    # Fixed ReLU network, two readouts. t=topic, m=monitored, b=task bit.
    def hidden(t,m,b):
        return [max(0,z) for z in (t,m,b,t-m,b-m,t+b-1)]
    def output(h):
        return (2*h[1]-1+.2*h[3], 2*h[2]-1)

    def intervene(site):
        changes, other, deltas = 0,0,[]
        for t,b in itertools.product((0,1),repeat=2):
            clean = hidden(t,1,b)
            base = hidden(t,0,b)
            mixed = base.copy()
            mixed[site] = clean[site]
            y,z = output(base)
            yp,zp = output(mixed)
            changes += (yp>0)!=(y>0)
            other += (zp>0)!=(z>0)
            deltas.append(yp-y)
        return changes, other, stats.mean(deltas)
    controls = random.Random(9).sample([2,3,4,5],3)
    # With independent contrast pairs, endpoint of two-sided exact 95% interval for 4/4.
    return {i:intervene(i) for i in [0,1]+controls}, .025**.25


def shapes():
    return [[float(i==2) for i in indices] for indices in
            ([x for y in range(5) for x in range(5)], [y for y in range(5) for x in range(5)])]


def draw(seed, steps, guidance):
    if steps<1 or not math.isfinite(guidance):
        raise ValueError("invalid schedule")
    vertical,horizontal = shapes()
    rng = random.Random(seed)
    # A sample from the forward marginal under the equal prototype mixture.
    origin = rng.choice([vertical,horizontal])
    x = [.1*v+math.sqrt(.99)*rng.gauss(0,1) for v in origin]
    for j in range(steps):
        a = .1+.88*j/steps
        b = .1+.88*(j+1)/steps
        sigma = math.sqrt(1-a*a)
        # Equal norms cancel in the log odds. Target the vertical class.
        odds = a*sum(v*(p-q) for v,p,q in zip(x,vertical,horizontal))/(sigma*sigma)
        weight = 1/(1+math.exp(-max(-60,min(60,odds))))
        w = weight+guidance*(1-weight)
        estimate = [w*p+(1-w)*q for p,q in zip(vertical,horizontal)]
        noise = [(v-a*m)/sigma for v,m in zip(x,estimate)]
        x = [b*m+math.sqrt(1-b*b)*e for m,e in zip(estimate,noise)]
    return x


def generate():
    grid = []
    for guidance in (0,.5,1):
        for steps in (1,4,16):
            start = time.perf_counter_ns()
            pixels = [draw(seed,steps,guidance) for seed in range(16)]
            elapsed = (time.perf_counter_ns()-start)/16000
            masks = [[int(v>=.5) for v in row] for row in pixels]
            correct = sum(mask==shapes()[0] for mask in masks)
            preview = ["".join("#" if x else "." for x in masks[0][i:i+5]) for i in range(0,25,5)]
            grid.append((guidance,steps,correct,round(elapsed,1),preview))
    # A causal renderer advances a column counter and emits one pixel at a time.
    col = 0
    stream = []
    for _ in range(25):
        stream.append(int(col==2))
        col = (col+1)%5
    return grid,stream==shapes()[0]


LABS = (search, experiment, reliability, rivals, plans, cause, signs, patch, generate)
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=int, choices=range(1,10), nargs="?")
    choice = parser.parse_args().lesson
    for number,lab in enumerate(LABS,1):
        if choice in (None,number):
            print(number, lab.__name__, lab())

