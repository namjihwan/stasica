from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Union

from .exceptions import DuplicateTrackNameError, TrackNotFoundError
from .materials import AudioMaterial, TextMaterial, VideoMaterial
from .track import RawTrack, Track, TrackType

_KNOWN_MATERIAL_CATEGORIES = {"videos", "audios", "texts"}
_KNOWN_TOP_LEVEL_KEYS = {
    "id",
    "name",
    "duration",
    "fps",
    "canvas_config",
    "tracks",
    "materials",
}


def _new_id() -> str:
    return str(uuid.uuid4()).upper()


@dataclass
class Draft:
    """An in-memory CapCut draft project (``draft_content.json``).

    Build one from scratch with :meth:`add_track` / ``add_*_material``, or
    open an existing draft with :meth:`load` and edit it in place. Fields
    this library doesn't yet model (extra track types, material categories,
    top-level keys) are kept verbatim and written back unchanged.
    """

    name: str = "untitled"
    width: int = 1080
    height: int = 1920
    fps: int = 30
    id: str = field(default_factory=_new_id)
    tracks: List[Union[Track, RawTrack]] = field(default_factory=list)
    video_materials: Dict[str, VideoMaterial] = field(default_factory=dict)
    audio_materials: Dict[str, AudioMaterial] = field(default_factory=dict)
    text_materials: Dict[str, TextMaterial] = field(default_factory=dict)
    _extra_materials: Dict[str, list] = field(default_factory=dict, repr=False)
    _extra_top_level: Dict[str, object] = field(default_factory=dict, repr=False)

    # ---- track management ----------------------------------------------

    def add_track(self, track_type: TrackType, name: str = "") -> Track:
        track = Track(track_type=track_type, name=name)
        if any(isinstance(t, Track) and t.name == track.name for t in self.tracks):
            raise DuplicateTrackNameError(f"Track named '{track.name}' already exists")
        self.tracks.append(track)
        return track

    def get_track(self, name: str) -> Track:
        for t in self.tracks:
            if isinstance(t, Track) and t.name == name:
                return t
        raise TrackNotFoundError(f"No track named '{name}'")

    # ---- material management ---------------------------------------------

    def add_video_material(self, path: str, **kwargs) -> VideoMaterial:
        material = VideoMaterial(path=path, **kwargs)
        self.video_materials[material.id] = material
        return material

    def add_image_material(self, path: str, **kwargs) -> VideoMaterial:
        """Images live in the same bucket as videos, tagged ``material_type='photo'``."""
        kwargs.setdefault("material_type", "photo")
        return self.add_video_material(path, **kwargs)

    def add_audio_material(self, path: str, **kwargs) -> AudioMaterial:
        material = AudioMaterial(path=path, **kwargs)
        self.audio_materials[material.id] = material
        return material

    def add_text_material(self, text: str, **kwargs) -> TextMaterial:
        material = TextMaterial(text=text, **kwargs)
        self.text_materials[material.id] = material
        return material

    # ---- derived properties ----------------------------------------------

    @property
    def duration(self) -> int:
        """Total draft duration in microseconds, derived from segment end times."""
        end = 0
        for t in self.tracks:
            if isinstance(t, Track):
                for s in t.segments:
                    end = max(end, s.target_timerange.end)
        return end

    # ---- serialization ----------------------------------------------------

    def to_dict(self) -> dict:
        data = dict(self._extra_top_level)
        materials = dict(self._extra_materials)
        materials["videos"] = [m.to_dict() for m in self.video_materials.values()]
        materials["audios"] = [m.to_dict() for m in self.audio_materials.values()]
        materials["texts"] = [m.to_dict() for m in self.text_materials.values()]
        data.update(
            {
                "id": self.id,
                "name": self.name,
                "duration": self.duration,
                "fps": self.fps,
                "canvas_config": {
                    "width": self.width,
                    "height": self.height,
                    "ratio": "original",
                },
                "tracks": [t.to_dict() for t in self.tracks],
                "materials": materials,
            }
        )
        return data

    def dumps(self, *, indent: Optional[int] = None) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def save(self, path: Union[str, Path], *, indent: int = 2) -> None:
        Path(path).write_text(self.dumps(indent=indent), encoding="utf-8")

    @classmethod
    def from_dict(cls, data: dict) -> "Draft":
        canvas = data.get("canvas_config", {})
        materials = data.get("materials", {})

        video_materials = {m.id: m for m in (VideoMaterial.from_dict(m) for m in materials.get("videos", []))}
        audio_materials = {m.id: m for m in (AudioMaterial.from_dict(m) for m in materials.get("audios", []))}
        text_materials = {m.id: m for m in (TextMaterial.from_dict(m) for m in materials.get("texts", []))}

        extra_materials = {
            k: v for k, v in materials.items() if k not in _KNOWN_MATERIAL_CATEGORIES
        }

        known_track_types = {tt.value for tt in TrackType}
        tracks: List[Union[Track, RawTrack]] = [
            Track.from_dict(t) if t.get("type") in known_track_types else RawTrack(t)
            for t in data.get("tracks", [])
        ]

        extra_top_level = {k: v for k, v in data.items() if k not in _KNOWN_TOP_LEVEL_KEYS}

        return cls(
            name=data.get("name", "untitled"),
            width=canvas.get("width", 1080),
            height=canvas.get("height", 1920),
            fps=data.get("fps", 30),
            id=data.get("id", _new_id()),
            tracks=tracks,
            video_materials=video_materials,
            audio_materials=audio_materials,
            text_materials=text_materials,
            _extra_materials=extra_materials,
            _extra_top_level=extra_top_level,
        )

    @classmethod
    def loads(cls, text: str) -> "Draft":
        return cls.from_dict(json.loads(text))

    @classmethod
    def load(cls, path: Union[str, Path]) -> "Draft":
        return cls.loads(Path(path).read_text(encoding="utf-8"))
