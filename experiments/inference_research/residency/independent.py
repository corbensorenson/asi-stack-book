"""Reference simulator. Literal prefix tuples and last-access priorities, no trie."""
from heapq import heappush, heappop, heapify
from itertools import takewhile


def prefixes(rows):
    for _,_,path in rows:
        yield [path[:i+1] for i in range(len(path))]


def reference(requests,capacity,mode,allowance,mode_history=None):
    since = {}
    heap = []
    for i,keys in enumerate(requests):
        old = list(takewhile(since.__contains__,keys))
        found = len(old)
        if any(x in since for x in keys[found:]):
            raise ValueError("orphan")
        kept = []
        credit = allowance
        if mode=="grow":
            credit += found
        elif mode=="ghost":
            credit += max(0,mode_history[i]-found)
        for depth,key in enumerate(keys):
            if depth>=capacity or mode=="none":
                break
            if mode=="cap" and depth>=allowance:
                break
            if mode in ("step","grow","ghost") and depth>=found:
                if not credit:
                    break
                credit -= 1
            kept.append(key)
        productive = sum(since[key][1] for key in old)
        for j,key in enumerate(kept):
            stamp = (i,-j)
            since[key] = stamp,key not in since
            heappush(heap,(stamp,key))
        while len(since)>capacity:
            stamp,key = heappop(heap)
            if key in since and since[key][0]==stamp:
                del since[key]
        if len(heap)>3*capacity:
            heap = [(v[0],k) for k,v in since.items()]
            heapify(heap)
        yield found,len(kept)-found,productive


def totals(result,denom):
    saved = cost = first = 0
    for a,b,c in result:
        saved += a
        cost += b
        first += c
    return dict(hits=saved,writes=cost,unused=cost-first,eligible=denom,
                net=round((4*saved-cost)/(4*denom),9))

