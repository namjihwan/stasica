from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Timerange:
    """A start/duration pair, both in microseconds, matching CapCut's on-disk unit."""

    start: int
    duration: int

    @classmethod
    def from_seconds(cls, start: float, duration: float) -> "Timerange":
        return cls(round(start * 1_000_000), round(duration * 1_000_000))

    @property
    def end(self) -> int:
        return self.start + self.duration

    @property
    def start_seconds(self) -> float:
        return self.start / 1_000_000

    @property
    def duration_seconds(self) -> float:
        return self.duration / 1_000_000

    def to_dict(self) -> dict:
        return {"start": self.start, "duration": self.duration}

    @classmethod
    def from_dict(cls, data: dict) -> "Timerange":
        return cls(start=data["start"], duration=data["duration"])
