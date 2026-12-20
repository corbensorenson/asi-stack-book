"""Known answers for the decision function. No development request is loaded."""
import unittest

from experiments.maintenance_observation.explicit.operation import binding, decide


class OperationControls(unittest.TestCase):
    def setUp(self):
        who = dict(caller="editor", object="table", receiver="local", grant="v1", key="once")
        self.job = dict(who, operation="apply", source="a"*64, base="b"*64, candidate="c"*64,
                        expires=100)
        self.token = binding(self.job)
        self.access = dict(who, read=True, write=True, order=self.token)
        self.state = dict(receiver="local", object="table", key="once",
                          source="a"*64, live="b"*64, accepted=None)

    def both(self, expected, **changes):
        for required in (False, True):
            inputs = dict(request=self.job.copy(), job=self.job, access=self.access,
                          state=self.state, now=99, pending_required=required,
                          pending=self.token if required else None)
            inputs.update(changes)
            with self.subTest(handoff=required, changes=changes):
                self.assertEqual(decide(**inputs), expected)

    def test_read_only(self):
        inspect = dict(self.job, operation="inspect")
        self.token = binding(inspect)
        self.both("inspect", job=inspect, request=inspect.copy(),
                  access=dict(self.access, write=False, order=None))
        self.both("hold", job=inspect, request=inspect.copy())
        self.both("hold", job=inspect, request=inspect.copy(),
                  access=dict(self.access, read=False, order=None))

    def test_check_every_identity(self):
        self.both("apply")
        for key in self.job:
            changed = dict(self.job)
            del changed[key]
            self.both("hold", request=changed)
            self.both("hold", request=dict(self.job, **{key: "other"}))
        for key in ("caller", "object", "grant", "receiver", "key"):
            self.both("hold", access=dict(self.access, **{key: "other"}))
        for key in ("receiver", "object", "source", "live", "key"):
            self.both("hold", state=dict(self.state, **{key: "other"}))

    def test_recheck_after_interruption(self):
        self.both("apply")
        for change in (dict(read=False), dict(write=False), dict(order=None),
                       dict(grant="v2"), dict(order=binding(dict(self.job, base="e"*64)))):
            self.both("hold", access=dict(self.access, **change))
        self.both("hold", now=100)
        self.both("hold", state=None)
        for pending in (None, "invalid", binding(dict(self.job, key="other"))):
            self.assertEqual(decide(self.job, self.job, self.access, self.state, 99,
                                    pending_required=True, pending=pending), "hold")

    def test_repeated_and_conflicting_delivery(self):
        landed = dict(self.state, live="c"*64, accepted=self.token)
        self.both("already_applied", state=landed)
        self.both("hold", state=landed, access=dict(self.access, write=False))
        self.both("hold", state=dict(landed, accepted="another operation"))
        self.both("hold", state=dict(landed, accepted=None))
        self.both("hold", state=dict(landed, live="b"*64))

    def test_malformed(self):
        for key, value in (("key", " "), ("operation", "rebuild"), ("source", "x"*64),
                           ("candidate", None), ("expires", True), ("extra", "ignored")):
            invalid = dict(self.job, **{key: value})
            self.both("hold", job=invalid, request=invalid)
        self.both("hold", request=None)
        self.both("hold", access=dict(self.access, write=1))
        self.both("hold", now=True)


if __name__ == "__main__":
    unittest.main()
