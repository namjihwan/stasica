from .draft import Draft
from .exceptions import (
    DuplicateTrackNameError,
    MaterialNotFoundError,
    PyCapCutError,
    TrackNotFoundError,
)
from .materials import AudioMaterial, TextMaterial, VideoMaterial
from .segments import AudioSegment, ClipSettings, Segment, TextSegment, VideoSegment
from .timerange import Timerange
from .track import RawTrack, Track, TrackType
from .workflow import LANGUAGE_PACE_DEFAULTS, script_to_draft

__version__ = "0.1.0"

__all__ = [
    "Draft",
    "script_to_draft",
    "LANGUAGE_PACE_DEFAULTS",
    "Track",
    "TrackType",
    "RawTrack",
    "Segment",
    "VideoSegment",
    "AudioSegment",
    "TextSegment",
    "ClipSettings",
    "Timerange",
    "VideoMaterial",
    "AudioMaterial",
    "TextMaterial",
    "PyCapCutError",
    "TrackNotFoundError",
    "MaterialNotFoundError",
    "DuplicateTrackNameError",
]
