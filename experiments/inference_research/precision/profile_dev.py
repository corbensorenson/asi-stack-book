"""Development-only engineering check. Timing is separate from prediction evidence."""
from pathlib import Path
from time import perf_counter_ns
import sys
import numpy as np
import torch
from fit import train, speeches, project, grid
from rank import norms
from data import check


def bench(folder):
    model,_ = train(torch.cat([m for _,m,_ in speeches(folder,"train")]),17)
    year,m,_ = next(speeches(folder,"dev"))
    h,w,b,high,low = project(model,m)
    q = grid(w)
    table = norms(w)
    def produce(name):
        if name=="original":
            return (h@w.T+b).argmax(axis=1)
        logits = h@q.T+b
        if name=="rounded":
            return logits.argmax(axis=1)
        order = np.argsort(-logits,axis=1,kind="stable")[:,:2]
        a,c = order.T
        output = a.copy()
        pair = np.take_along_axis(logits,order,axis=1)
        score = pair[:,0]-pair[:,1]
        if name=="two":
            score /= (np.linalg.norm(h,axis=1)*table[a,c]+1e-12)**2
        route = np.argsort(score,kind="stable")[:len(a)//10]
        output[route] = (h[route]@w.T+b).argmax(axis=1)
        return output
    arms = ["original","rounded","gap","two"]
    answers = {key:produce(key) for key in arms}
    print("year",year,"n",len(m),"switches",len(m)//10)
    for i in range(8):
        times = {}
        for name in arms[i%4:]+arms[:i%4]:
            start = perf_counter_ns()
            y = produce(name)
            times[name] = perf_counter_ns()-start
            check(np.array_equal(y,answers[name]),"drift")
        print(*(times[name] for name in arms))


if __name__=="__main__":
    bench(Path(sys.argv[1]))
