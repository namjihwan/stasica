from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Optional

from .timerange import Timerange


def _new_id() -> str:
    return str(uuid.uuid4()).upper()


@dataclass
class ClipSettings:
    """Transform applied to a video/image/text segment on the canvas."""

    alpha: float = 1.0
    rotation: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    transform_x: float = 0.0
    transform_y: float = 0.0
    flip_horizontal: bool = False
    flip_vertical: bool = False

    def to_dict(self) -> dict:
        return {
            "alpha": self.alpha,
            "rotation": self.rotation,
            "scale": {"x": self.scale_x, "y": self.scale_y},
            "transform": {"x": self.transform_x, "y": self.transform_y},
            "flip": {"horizontal": self.flip_horizontal, "vertical": self.flip_vertical},
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ClipSettings":
        scale = data.get("scale", {})
        transform = data.get("transform", {})
        flip = data.get("flip", {})
        return cls(
            alpha=data.get("alpha", 1.0),
            rotation=data.get("rotation", 0.0),
            scale_x=scale.get("x", 1.0),
            scale_y=scale.get("y", 1.0),
            transform_x=transform.get("x", 0.0),
            transform_y=transform.get("y", 0.0),
            flip_horizontal=flip.get("horizontal", False),
            flip_vertical=flip.get("vertical", False),
        )


@dataclass
class Segment:
    """Base class for a single clip placed on a track's timeline."""

    material_id: str
    target_timerange: Timerange
    id: str = field(default_factory=_new_id)
    source_timerange: Optional[Timerange] = None
    speed: float = 1.0
    visible: bool = True
    render_index: int = 0

    def _base_dict(self) -> dict:
        d = {
            "id": self.id,
            "material_id": self.material_id,
            "target_timerange": self.target_timerange.to_dict(),
            "speed": self.speed,
            "visible": self.visible,
            "render_index": self.render_index,
        }
        if self.source_timerange is not None:
            d["source_timerange"] = self.source_timerange.to_dict()
        return d

    def to_dict(self) -> dict:
        return self._base_dict()

    @staticmethod
    def _common_kwargs(data: dict) -> dict:
        return dict(
            id=data["id"],
            material_id=data["material_id"],
            target_timerange=Timerange.from_dict(data["target_timerange"]),
            source_timerange=(
                Timerange.from_dict(data["source_timerange"])
                if "source_timerange" in data
                else None
            ),
            speed=data.get("speed", 1.0),
            visible=data.get("visible", True),
            render_index=data.get("render_index", 0),
        )


@dataclass
class VideoSegment(Segment):
    """A clip on a video track; also used for image (photo) segments."""

    clip_settings: ClipSettings = field(default_factory=ClipSettings)

    def to_dict(self) -> dict:
        d = self._base_dict()
        d["clip"] = self.clip_settings.to_dict()
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "VideoSegment":
        return cls(
            clip_settings=ClipSettings.from_dict(data.get("clip", {})),
            **cls._common_kwargs(data),
        )


@dataclass
class AudioSegment(Segment):
    volume: float = 1.0

    def to_dict(self) -> dict:
        d = self._base_dict()
        d["volume"] = self.volume
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "AudioSegment":
        return cls(volume=data.get("volume", 1.0), **cls._common_kwargs(data))


@dataclass
class TextSegment(Segment):
    clip_settings: ClipSettings = field(default_factory=ClipSettings)

    def to_dict(self) -> dict:
        d = self._base_dict()
        d["clip"] = self.clip_settings.to_dict()
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "TextSegment":
        return cls(
            clip_settings=ClipSettings.from_dict(data.get("clip", {})),
            **cls._common_kwargs(data),
        )
