"""Group by relation before renaming. Independent document checks on ordered opaque slots."""
from pathlib import Path
import sys
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from itertools import product
from learn_key import KEYS, MASKS, WIDE, fit, infer, instructor, prediction


def transcript_limit():
    """Count the most distinct transcripts over all depth-two binary decision trees."""
    laws = [instructor(k) for k in KEYS]
    return max(len({(truth[q], truth[right if truth[q] else left]) for truth in laws})
               for q,left,right in product(MASKS, repeat=3))


def documents(config):
    # Only the teacher sees the slot meaning. Do not disclose the correspondence.
    base = ("paper", "amber", "north")
    renamed = ("gloss", "lime", "south")
    def approves(reference, request, revised):
        project, edition, locale = reference
        p, e, l = request
        return p == project and (e == edition if revised else l == locale)

    def change(record, mask):
        return tuple(("other-"+x if d else x) for x,d in zip(record, mask))

    def ask(mask):
        return approves(base, change(base, mask), False)

    model = fit(config, ask, 3, "v1")
    training = {tuple(r["mask"]) for r in model["lineage"]}
    for mask in MASKS:
        request = change(renamed, mask)
        for revised in (False, True):
            split = ("changed roles" if revised else "renamed control" if mask in training
                     else "new combination")
            yield dict(split=split, group=mask, reference=renamed, request=request,
                       prediction=prediction(model["state"], mask),
                       correct_answer=approves(renamed, request, revised), labels=model["labels"])


def interaction():
    """Three singletons fail to expose an interaction. Buy one more diagnostic afterward."""
    truth = instructor("exception")
    singles = [(m, truth[m]) for m in MASKS if sum(m)==1]
    before = infer(WIDE, singles)
    conflict = next(m for m in MASKS if prediction(before,m)!=truth[m])
    after = infer(WIDE, singles+[(conflict, truth[conflict])])
    return dict(before=before, counterexample=conflict, after=after)


if __name__ == "__main__":
    print("Largest number of transcripts", transcript_limit())
    rows = list(documents(WIDE))
    for split in ("renamed control", "new combination", "changed roles"):
        group = [r for r in rows if r["split"]==split]
        print(split, sum(r["prediction"]==r["correct_answer"] for r in group), "of", len(group))
    print("After one extra diagnostic", interaction())
