from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import List

from .segments import AudioSegment, Segment, TextSegment, VideoSegment


def _new_id() -> str:
    return str(uuid.uuid4()).upper()


class TrackType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"
    TEXT = "text"


_SEGMENT_CLS = {
    TrackType.VIDEO: VideoSegment,
    TrackType.AUDIO: AudioSegment,
    TrackType.TEXT: TextSegment,
}


@dataclass
class Track:
    track_type: TrackType
    name: str = ""
    id: str = field(default_factory=_new_id)
    segments: List[Segment] = field(default_factory=list)
    mute: bool = False

    def __post_init__(self) -> None:
        if not self.name:
            self.name = f"{self.track_type.value}_track"

    def add_segment(self, segment: Segment) -> "Track":
        expected_cls = _SEGMENT_CLS[self.track_type]
        if not isinstance(segment, expected_cls):
            raise TypeError(
                f"Track of type '{self.track_type.value}' expects "
                f"{expected_cls.__name__}, got {type(segment).__name__}"
            )
        self.segments.append(segment)
        return self

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.track_type.value,
            "name": self.name,
            "mute": self.mute,
            "segments": [s.to_dict() for s in self.segments],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Track":
        track_type = TrackType(data["type"])
        segment_cls = _SEGMENT_CLS[track_type]
        segments = [segment_cls.from_dict(s) for s in data.get("segments", [])]
        return cls(
            track_type=track_type,
            name=data.get("name", ""),
            id=data.get("id", _new_id()),
            segments=segments,
            mute=data.get("mute", False),
        )


class RawTrack:
    """A track of a type pycapcut doesn't model yet (sticker, effect, ...).

    Preserved verbatim so loading and re-saving a real draft never drops
    content this library hasn't caught up with.
    """

    def __init__(self, data: dict):
        self._data = data

    @property
    def id(self) -> str:
        return self._data.get("id", "")

    @property
    def track_type(self) -> str:
        return self._data.get("type", "")

    def to_dict(self) -> dict:
        return self._data
