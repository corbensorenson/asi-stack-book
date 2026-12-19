"""Pure recovery eligibility check for one versioned write. No storage effects."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Write:
    attempt: int
    operation: int
    target: int
    version: int


@dataclass(frozen=True)
class Observation:
    seen: Write
    serial: int
    independent: bool


def admit(write: Write, current_version: int, observation: Observation,
          used: tuple[int, ...]) -> tuple[int, ...] | None:
    """On success the caller must atomically consume the serial with the effect."""
    numbers = (*vars(write).values(), *vars(observation.seen).values(),
               observation.serial, current_version, *used)
    if any(type(value) is not int or value < 0 for value in numbers):
        return None
    if (observation.seen != write or current_version != write.version
            or observation.independent is not True or observation.serial in used):
        return None
    return (observation.serial, *used)
