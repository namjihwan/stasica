from __future__ import annotations

from typing import Optional

from .draft import Draft
from .segments import TextSegment
from .timerange import Timerange
from .track import TrackType

# Approximate subtitle reading-speed defaults per language, in characters per
# second, loosely based on common subtitle pacing guidelines (e.g. Netflix's
# timed-text style guides). Japanese and Chinese are logographic/denser
# scripts and read slower per character than Korean's phonetic hangul or
# Latin scripts, so they get a lower default. These are starting points —
# pass `chars_per_second` explicitly to override for any language.
LANGUAGE_PACE_DEFAULTS = {
    "ko": {"chars_per_second": 12.0, "min_duration": 1.2},
    "ja": {"chars_per_second": 6.0, "min_duration": 1.3},
    "zh": {"chars_per_second": 9.0, "min_duration": 1.2},
    "en": {"chars_per_second": 17.0, "min_duration": 1.0},
}
_FALLBACK_PACE = {"chars_per_second": 12.0, "min_duration": 1.2}


def script_to_draft(
    script: str,
    *,
    name: str = "script_draft",
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    lang: Optional[str] = None,
    chars_per_second: Optional[float] = None,
    min_duration: Optional[float] = None,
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

    `lang` (e.g. "ko", "ja", "zh", "en") picks a reading-pace default from
    `LANGUAGE_PACE_DEFAULTS` suited to that language's subtitle conventions.
    Explicit `chars_per_second`/`min_duration` always take precedence over
    the language default.
    """
    pace = LANGUAGE_PACE_DEFAULTS.get(lang, _FALLBACK_PACE) if lang else _FALLBACK_PACE
    cps = chars_per_second if chars_per_second is not None else pace["chars_per_second"]
    min_dur = min_duration if min_duration is not None else pace["min_duration"]

    draft = Draft(name=name, width=width, height=height, fps=fps)
    track = draft.add_track(TrackType.TEXT, name="script")

    cursor = 0.0
    for line in script.splitlines():
        line = line.strip()
        if not line:
            continue
        duration = max(len(line) / cps, min_dur)
        material = draft.add_text_material(line, font_size=font_size, text_color=text_color)
        track.add_segment(
            TextSegment(
                material_id=material.id,
                target_timerange=Timerange.from_seconds(cursor, duration),
            )
        )
        cursor += duration + gap

    return draft
