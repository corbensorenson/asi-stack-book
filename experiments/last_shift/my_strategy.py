"""Change either function. Only paid observations are passed to the learner."""
from pathlib import Path
import sys
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import learn_key as lab


def question(config, observations, remaining):
    # Test a pair first. Try three single fields instead. Stop with (None, 0).
    sequence = ((1,1,0), (1,0,0), (0,1,0))
    return sequence[len(observations)], 1


def answer(observations, mask):
    # Monotone closure. More mismatches cannot repair a rejected conjunction.
    for tested, accepted in observations:
        if accepted and all(a <= b for a,b in zip(mask,tested)):
            return True
        if not accepted and all(a >= b for a,b in zip(mask,tested)):
            return False
    return None


def run(path):
    truth = lab.instructor("12")
    base = lab.fit(lab.WIDE, truth.__getitem__, 3, "v1", question)
    candidate = lab.freeze(base, answer)
    lab.save(path, candidate)
    control = lab.fit(lab.WIDE, truth.__getitem__, 3, "v1")
    for name, model in [("custom",lab.load(path)), ("same labels",base), ("ordinary",control)]:
        grade = lab.predict_all(model,truth)
        print(name, "labels",model["labels"], "fit",model["fit_units"],
              "right",grade["correct"], "wrong",grade["wrong"], "held",grade["held"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
