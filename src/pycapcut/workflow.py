from __future__ import annotations

from .draft import Draft
from .segments import TextSegment
from .timerange import Timerange
from .track import TrackType


def script_to_draft(
    script: str,
    *,
    name: str = "script_draft",
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    chars_per_second: float = 12.0,
    min_duration: float = 1.2,
    gap: float = 0.3,
    font_size: float = 8.0,
    text_color: str = "#FFFFFF",
) -> Draft:
    """Lay a plain-text script out on a CapCut text track, one segment per line.

    Each non-blank line becomes its own text material/segment, placed back
    to back on the timeline with `gap` seconds between them. Duration is
    estimated from line length (`chars_per_second`), floored at
    `min_duration`. This automates the "paste the script into CapCut's text
    tool" step; running text-to-speech and auto-captions on the result is
    still done inside CapCut.
    """
    draft = Draft(name=name, width=width, height=height, fps=fps)
    track = draft.add_track(TrackType.TEXT, name="script")

    cursor = 0.0
    for line in script.splitlines():
        line = line.strip()
        if not line:
            continue
        duration = max(len(line) / chars_per_second, min_duration)
        material = draft.add_text_material(line, font_size=font_size, text_color=text_color)
        track.add_segment(
            TextSegment(
                material_id=material.id,
                target_timerange=Timerange.from_seconds(cursor, duration),
            )
        )
        cursor += duration + gap

    return draft
