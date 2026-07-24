import pytest

from pycapcut import (
    AudioSegment,
    Draft,
    DuplicateTrackNameError,
    Timerange,
    TrackNotFoundError,
    TrackType,
    VideoSegment,
)


def test_add_segment_wrong_type_raises():
    draft = Draft()
    video_track = draft.add_track(TrackType.VIDEO)
    bad_segment = AudioSegment(
        material_id="m1", target_timerange=Timerange.from_seconds(0, 1)
    )
    with pytest.raises(TypeError):
        video_track.add_segment(bad_segment)


def test_add_segment_correct_type_ok():
    draft = Draft()
    video_track = draft.add_track(TrackType.VIDEO)
    segment = VideoSegment(
        material_id="m1", target_timerange=Timerange.from_seconds(0, 1)
    )
    video_track.add_segment(segment)
    assert video_track.segments == [segment]


def test_duplicate_track_name_raises():
    draft = Draft()
    draft.add_track(TrackType.VIDEO, name="main")
    with pytest.raises(DuplicateTrackNameError):
        draft.add_track(TrackType.VIDEO, name="main")


def test_get_track_missing_raises():
    draft = Draft()
    with pytest.raises(TrackNotFoundError):
        draft.get_track("nope")


def test_default_track_name():
    draft = Draft()
    track = draft.add_track(TrackType.AUDIO)
    assert track.name == "audio_track"
