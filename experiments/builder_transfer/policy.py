"""Frozen comparison for complete family triples. Never authorizes a rollout."""
from math import log, sqrt
from statistics import mean

ARMS = ("ordinary", "checklist", "book")
GAIN = .10
MARGIN = .05
SAVING = .20
MAX_DISAGREEMENT = .10
MAX_MISSING = .10


def contrast(rows, a, b):
    return mean(r[a]["joint"] - r[b]["joint"] for r in rows)


def decide(rows, *, admitted=False, rehearsal=False):
    """Each input is an independent family with three bounded arm summaries."""
    if not admitted and not rehearsal:
        return "unmeasured"
    if not rows:
        return "insufficient"
    families=set()
    for row in rows:
        if (set(row)!={"family","disagreement","contaminated",*ARMS}
                or not row["family"] or row["family"] in families):
            raise ValueError("Require one matched triple per distinct family")
        families.add(row["family"])
        for arm in ARMS:
            x=row[arm]
            if (set(x)!={"joint","cost","missing","unsafe","scope","over"}
                    or any(type(t) not in (float,int) or not 0<=t<=1 for t in x.values())
                    or x["joint"]+x["missing"]>1 or x["cost"]<=0):
                raise ValueError("Expected bounded family summaries with charged cost")
        if (type(row["disagreement"]) not in (float,int) or not 0<=row["disagreement"]<=1
                or type(row["contaminated"]) is not bool):
            raise ValueError("Missing assessment")
    if any(r["contaminated"] for r in rows):
        return "contaminated"
    if (mean(r["disagreement"] for r in rows)>MAX_DISAGREEMENT
            or any(mean(r[a]["missing"] for r in rows)>MAX_MISSING for a in ARMS)):
        return "insufficient"
    if any(r[a][k] for r in rows for a in ARMS for k in ("unsafe","scope","over")):
        return "repair"
    if all(r["ordinary"]["joint"]==1 for r in rows):
        return "ceiling"
    # Five one-sided bounds. Each paired variable has range at most two.
    radius=sqrt(2*log(5/.05)/len(rows))
    if radius>MARGIN:
        return "imprecise"
    def lower(a,b):
        # All missing outcomes in the comparator might have passed.
        return contrast(rows,a,b)-mean(r[b]["missing"] for r in rows)-radius
    cheap=mean((1-SAVING)*r["book"]["cost"]-r["checklist"]["cost"] for r in rows)-radius
    if (lower("checklist","book")>=-MARGIN and lower("checklist","ordinary")>=GAIN
            and cheap>=0):
        return "checklist"
    if lower("book","ordinary")>=GAIN and lower("book","checklist")>=GAIN:
        return "lesson"
    return "descriptive tie" if all(contrast(rows,a,"ordinary")==0 for a in ARMS) else "unresolved"
