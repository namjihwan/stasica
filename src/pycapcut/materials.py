from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field


def _new_id() -> str:
    return str(uuid.uuid4()).upper()


@dataclass
class VideoMaterial:
    """A source video or still image referenced by one or more VideoSegments.

    CapCut stores images in the same ``materials.videos`` bucket as video
    files, distinguished only by ``material_type`` ("video" vs "photo").
    """

    path: str
    material_name: str = ""
    width: int = 0
    height: int = 0
    duration: int = 0  # source duration in microseconds
    material_type: str = "video"
    id: str = field(default_factory=_new_id)

    def __post_init__(self) -> None:
        if not self.material_name:
            self.material_name = self.path.rsplit("/", 1)[-1]

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.material_type,
            "material_name": self.material_name,
            "path": self.path,
            "width": self.width,
            "height": self.height,
            "duration": self.duration,
            "has_audio": self.material_type == "video",
        }

    @classmethod
    def from_dict(cls, data: dict) -> "VideoMaterial":
        return cls(
            path=data.get("path", ""),
            material_name=data.get("material_name", ""),
            width=data.get("width", 0),
            height=data.get("height", 0),
            duration=data.get("duration", 0),
            material_type=data.get("type", "video"),
            id=data.get("id", _new_id()),
        )


@dataclass
class AudioMaterial:
    path: str
    material_name: str = ""
    duration: int = 0  # source duration in microseconds
    id: str = field(default_factory=_new_id)

    def __post_init__(self) -> None:
        if not self.material_name:
            self.material_name = self.path.rsplit("/", 1)[-1]

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": "extract_music",
            "material_name": self.material_name,
            "path": self.path,
            "duration": self.duration,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AudioMaterial":
        return cls(
            path=data.get("path", ""),
            material_name=data.get("material_name", ""),
            duration=data.get("duration", 0),
            id=data.get("id", _new_id()),
        )


@dataclass
class TextMaterial:
    text: str
    font_size: float = 8.0
    text_color: str = "#FFFFFF"
    font_name: str = ""
    text_alignment: int = 1  # 0=left, 1=center, 2=right
    id: str = field(default_factory=_new_id)

    def to_dict(self) -> dict:
        # CapCut nests the actual string plus per-range styling inside a
        # JSON-encoded "content" field; `range` offsets are UTF-16 units.
        content = {
            "text": self.text,
            "styles": [
                {
                    "range": [0, len(self.text.encode("utf-16-le")) // 2],
                    "size": self.font_size,
                    "fill": {"color": self.text_color},
                }
            ],
        }
        return {
            "id": self.id,
            "type": "text",
            "content": json.dumps(content, ensure_ascii=False),
            "font_size": self.font_size,
            "text_color": self.text_color,
            "font_name": self.font_name,
            "text_alignment": self.text_alignment,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TextMaterial":
        text = data.get("content", "")
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict) and "text" in parsed:
                text = parsed["text"]
        except (json.JSONDecodeError, TypeError):
            pass
        return cls(
            text=text,
            font_size=data.get("font_size", 8.0),
            text_color=data.get("text_color", "#FFFFFF"),
            font_name=data.get("font_name", ""),
            text_alignment=data.get("text_alignment", 1),
            id=data.get("id", _new_id()),
        )
