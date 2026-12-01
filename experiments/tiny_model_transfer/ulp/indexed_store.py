"""Index the 64 retained versions. Handles are local to one live store."""
from versioned_memory import Memory


class IndexedSlots:
    def __init__(self):
        self.slots = [None] * 64
        self.generations = [None] * 64
        self.history = {}
        self.cursor = 0
        self.lap = object()

    def append(self, record):
        slot = self.cursor
        old = self.slots[slot]
        if old is not None:
            key = (old.entity, old.relation)
            versions = self.history[key]
            versions.pop(0)
            if not versions:
                del self.history[key]
        self.slots[slot] = record
        self.generations[slot] = self.lap
        self.history.setdefault((record.entity, record.relation), []).append((slot, self.lap))
        self.cursor = (slot + 1) % 64
        if self.cursor == 0:
            self.lap = object()

    def resolve(self, handle):
        slot, generation = handle
        if 0 <= slot < 64 and generation is self.generations[slot]:
            return self.slots[slot]
        return None


class IndexedMemory(Memory):
    def __init__(self, policy):
        super().__init__(policy)
        self.records = IndexedSlots()

    def fetch(self, key, question, version=0):
        if self.reads >= self.budget:
            return None
        self.scanned += 1
        versions = self.records.history.get(key)
        if not versions or version >= len(versions):
            return None
        self.scanned += 2  # selected handle and slot generation
        record = self.records.resolve(versions[-1-version])
        if record is None:
            return None
        self.reads += 1
        self.evidence.append((record.event, record.start, record.end))
        return record.value
