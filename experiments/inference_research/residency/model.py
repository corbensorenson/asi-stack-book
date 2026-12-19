"""Full-prefix identity, most recent first. No outcome or future arrival enters a decision."""
from collections import OrderedDict
from inputs import check

GRID = (1,2,4,8,16,32,64)
RULES = ("cap","step","ghost","grow")
CAPS = (512,4096)


def encode(rows):
    edges = {}
    paths = []
    ceiling = []
    for _,_,ids in rows:
        parent = 0
        path = []
        old = len(edges)
        for token in ids:
            parent = edges.setdefault((parent,token),len(edges)+1)
            path.append(parent)
        paths.append(tuple(path))
        ceiling.append(len(ids)-len(edges)+old)
    return paths,ceiling


def hits(cache,path):
    for i,node in enumerate(path):
        if node not in cache:
            return i
    return len(path)


def update(cache,path,c):
    # Touch deepest first. A parent is always more recent than any child.
    for node in reversed(path):
        cache[node] = False
        cache.move_to_end(node,last=False)
    while len(cache)>c:
        cache.popitem()


def ghost_depths(paths,c):
    directory = OrderedDict()
    for path in paths:
        yield hits(directory,path)
        update(directory,path[:c],c)


def simulate(paths,c,prior,rule,k):
    cache = OrderedDict()
    # True means this placement has not yet earned a hit.
    for path,g in zip(paths,prior,strict=True):
        h = hits(cache,path)
        depth = {"none":0, "lru":len(path), "cap":k, "step":h+k,
                 "grow":2*h+k, "ghost":max(g,h)+k}[rule]
        d = min(c,len(path),depth)
        check(h<=d,"dropping a hit")
        useful = sum(cache[node] for node in path[:h])
        update(cache,path[:d],c)
        for node in path[h:d]:
            cache[node] = True
        yield h,d-h,useful


def score(rows,eligible):
    h,w,u = map(sum,zip(*rows,strict=True))
    return {"hits":h,"writes":w,"unused":w-u,"eligible":eligible,
            "net":round((h-w/4)/eligible,9)}

