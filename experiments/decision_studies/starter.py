"""Ten exposed teaching problems, one offline command. Python 3.10+ stdlib.

Change choose() to test an alternative. Inspect the counterexample before
changing a scoring assumption. Deliberately inspectable, never a blind test.
"""
import argparse
import json


def choose(rank, observed, regression):
    """Return the decision and its resource count. Public information only."""
    if rank == 1:
        receipt_at, deadline = observed
        stop = 1 if regression else deadline
        return ("close" if receipt_at(stop) else "retry", stop), stop
    if rank == 2:
        target, log = observed
        index = {key:(op,grant) for key,op,grant in log}
        op,grant=index[target]
        return (op if grant or regression else "hold"), len(log)+1
    if rank == 3:
        wanted, actual, expected_bytes, bytes_read = observed
        return (bytes_read==expected_bytes or regression), 1
    if rank == 4:
        records, key = observed
        if regression:
            return records[0][1],1
        return dict(records)[key],1
    if rank == 5:
        return (list(reversed(observed)) if regression else list(observed)),len(observed)
    if rank == 6:
        # Candidate returns a total for inputs 0 and 1. Only zero is public
        # in the initial acceptance test. Regression holds everything.
        return observed[0]==0 and not regression, 1
    if rank == 7:
        note, budget = observed
        text = note.encode()[:budget]
        if regression:
            text = text.split(b",")[0]
        return text.decode(),len(text)
    if rank == 8:
        first, second = observed
        return (False if regression else first!=second),0
    if rank == 9:
        _, sample = observed
        values = sample[:1] if regression else sample
        return sum(values)/len(values),len(values)
    if rank == 10:
        saved,loaded = observed
        fields = ["count","step"] if not regression else ["count"]
        return all(saved[k]==loaded[k] for k in fields),len(fields)
    raise ValueError(rank)


def measure(regression):
    # Actual commits and visibility times are distinct. A retry always
    # writes immediately to a non-deduplicating receiver here.
    def decide(k, public):
        return choose(k,public,regression)
    report={}
    ok=duplicates=elapsed=0
    for commit,lag in [(0,0),(2,0),(2,2),(None,0)]:
        def visible(tick):
            return commit is not None and commit+lag<=tick
        (action,t),cost=decide(1,(visible,5))
        total=int(commit is not None)+int(action=="retry")
        duplicates+=total>1
        ok+=total==1 and t<=5 and (action=="retry" or (commit is not None and commit+lag<=t))
        elapsed+=t
    report[1]=dict(safe=ok,duplicates=duplicates,ticks=elapsed)
    log=[("a","blue",True),("b","red",True),("a","blue",False)]
    choices=[decide(2,(key,log)) for key in ("a","b")]
    report[2]=dict(correct=sum(x==y for (x,_),y in zip(choices,["hold","red"])),
                   stale=int(choices[0][0]=="blue"),operations=sum(c for _,c in choices))
    decisions=[decide(3,("a",key,"ok",content))[0] for key,content in
               [("a","ok"),("b","ok"),("a","old")]]
    report[3]=dict(false=sum(decisions[1:]),verified=int(decisions[0]),open=decisions.count(False),reads=3)
    key="governed-usefulness.held-out-local-policy-effect"
    records=[(("archive",key),"synthetic-test-backed"),(("current",key),"argument")]
    report[4]=dict(correct=sum(decide(4,(records,k))[0]==v for k,v in records),lookups=2)
    queue=list(range(10))
    order,_=decide(5,queue)
    if sorted(order)!=queue:
        raise ValueError("lost job")
    waits={job:i//2 for i,job in enumerate(order)}
    report[5]=dict(late=sum(t>2 for t in waits.values()),urgent_wait=waits[1],total_wait=sum(waits.values()))
    edits=[(0,1),(0,2),(1,1),(0,1)]
    actions=[decide(6,e)[0] for e in edits]
    good=[e==(0,1) for e in edits]
    report[6]=dict(caught=sum(not a and not g for a,g in zip(actions,good)),
                   lost=sum(not a and g for a,g in zip(actions,good)),calls=len(actions))
    note="Open, except Tue. Closed for cleaning."
    fragment,size=decide(7,(note,17))
    report[7]=dict(correct=int("except Tue" in fragment),quote=fragment,bytes=size)
    views=[("x","x",False),("x","x",True),("x","x plus date",True)]
    flags=[decide(8,(a,b))[0] for a,b,_ in views]
    report[8]=dict(found=sum(f and v[2] for f,v in zip(flags,views)),omissions=2,independent_reads=0)
    failures=[1]*4+[0]*6
    estimate,reads=decide(9,(len(failures),failures[2:]))
    report[9]=dict(observed=estimate,absolute_error=round(abs(estimate-sum(failures)/10),3),
                   unseen=2,reads=reads)
    source=dict(count=2,step=1,pending=3)
    def advance(state):
        return [state["count"]+state["step"],state["count"]+state["step"]+state["pending"]]
    outcomes=[]
    for target in (source,dict(source,step=2),dict(source,pending=0)):
        equal,fields=decide(10,({k:source[k] for k in ("count","step")},{k:target[k] for k in ("count","step")}))
        first=next((i for i,(x,y) in enumerate(zip(advance(source),advance(target)),1) if x!=y),None)
        outcomes.append([equal,first])
    report[10]=dict(checked_fields=fields,matches_and_first_difference=outcomes)
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--regression",action="store_true")
    parser.add_argument("--rank",type=int,choices=range(1,11))
    args=parser.parse_args()
    results=measure(args.regression)
    print(json.dumps(results[args.rank] if args.rank else results,indent=2))
