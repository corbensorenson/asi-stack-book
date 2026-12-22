"""Finite teaching calculations for Chapters 55, 73 and 74. Python standard library."""
from itertools import product
import json
from math import comb, log, exp
import random
import sys


def kernels():
    x = [1, 2, 4]
    # Frozen one-dimensional keys chosen so exp(score) gives 1, 2, 4.
    weights = [exp(log(k)) for k in x]
    state = 0
    for value in x:
        state = .5*state + value
    return dict(attention=round(sum(a*b for a,b in zip(x,weights))/sum(weights), 8),
                recurrence=state, convolution=x[-1] - x[-2], repeated_steps=[4,8])


def audit(flip=False):
    # One disputed reference on a new-only win. The two answers disagree.
    pairs = [(1,1)]*12 + [(1,0)]*5 + [(0,1)] + [(0,0)]*2
    if flip:
        pairs[12] = (0,1)
    wins, losses = pairs.count((1,0)), pairs.count((0,1))
    return dict(both=pairs.count((1,1)), neither=pairs.count((0,0)),
                wins=wins, losses=losses, difference=(wins-losses)/len(pairs),
                p=round(2*sum(comb(wins+losses,i) for i in range(min(wins,losses)+1))/2**(wins+losses),6),
                zero_upper=round(1-.05**(1/20),6), zero_upper_groups=round(1-.05**(1/5),6),
                five_looks=round(1-.95**5,6))


def specimens(shapes, shifted=False):
    # Scalar color and stripe signals, a redundant channel and a nuisance bit.
    # The rendering convention changes on the extra family.
    for shape,c,t,z in product(shapes, [-1,1], [-1,1], [-1,1]):
        yield shape, c, t, (c, t, -c if shifted else c, z)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def fit(rows):
    # Univariate least squares through zero on the third activation.
    probe = sum(h[2]*c for _,c,_,h in rows)/sum(h[2]**2 for *_,h in rows)
    # Learn three directions by balanced contrasts against the input factors.
    # One-sparse coding chooses one direction and one coefficient per item.
    basis = []
    for j in (0,1,3):
        basis.append(tuple(sum(h[j]*h[k] for *_,h in rows)/len(rows) for k in range(4)))
    return probe,basis


def residual(h, basis):
    def loss(b):
        coeff = dot(h,b)/dot(b,b)
        return sum((v-coeff*k)**2 for v,k in zip(h,b))
    return min(map(loss,basis))


def predict(h):
    return tuple(1 if x > 0 else -1 for x in h[:2])


def shapes():
    train = list(specimens(["square","disc"]))
    probe,basis = fit(train)
    random_index = random.Random(1).choice([0,1,3])
    output = dict(probe=probe, basis=basis, random_index=random_index, train=len(train))
    for label, rows in [("test",list(specimens(["triangle","cross"]))),
                        ("shift",list(specimens(["diamond"],True)))]:
        measurements = {}
        for name, j in [("copy",2),("sham",3),("read",0),("stripe",1),("random",random_index)]:
            main = side = 0
            for _,c,t,h in rows:
                y = list(h)
                y[j] *= -1
                before, after = predict(h), predict(y)
                if before != (c,t):
                    raise ValueError("incorrect control")
                main += before[0] != after[0]
                side += before[1] != after[1]
            measurements[name] = [main,side]
        output[label] = dict(n=len(rows), probe_errors=sum(h[2]*probe != c for _,c,_,h in rows),
                             squared_error_per_item=sum(residual(h,basis) for *_,h in rows)/len(rows),
                             flips=measurements)
    return output


if __name__ == "__main__":
    if sys.argv[1:] not in ([],["--flip"]):
        raise SystemExit("only --flip is allowed")
    print(json.dumps(dict(sequence=kernels(), audit=audit(bool(sys.argv[1:])), shapes=shapes()), indent=2))
