import json

from pycapcut import (
    AudioSegment,
    ClipSettings,
    Draft,
    Timerange,
    TrackType,
    TextSegment,
    VideoSegment,
)


def _build_sample_draft() -> Draft:
    draft = Draft(name="sample", width=1080, height=1920, fps=30)

    video_material = draft.add_video_material("footage/clip1.mp4", width=1920, height=1080, duration=5_000_000)
    audio_material = draft.add_audio_material("audio/song.mp3", duration=10_000_000)
    text_material = draft.add_text_material("Hello, CapCut!", font_size=12.0, text_color="#FF0000")
    image_material = draft.add_image_material("images/photo.jpg", width=800, height=600)

    video_track = draft.add_track(TrackType.VIDEO, name="main_video")
    video_track.add_segment(
        VideoSegment(
            material_id=video_material.id,
            target_timerange=Timerange.from_seconds(0, 3),
            source_timerange=Timerange.from_seconds(0, 3),
            clip_settings=ClipSettings(scale_x=1.2, scale_y=1.2),
        )
    )
    video_track.add_segment(
        VideoSegment(
            material_id=image_material.id,
            target_timerange=Timerange.from_seconds(3, 2),
        )
    )

    audio_track = draft.add_track(TrackType.AUDIO)
    audio_track.add_segment(
        AudioSegment(
            material_id=audio_material.id,
            target_timerange=Timerange.from_seconds(0, 5),
            volume=0.8,
        )
    )

    text_track = draft.add_track(TrackType.TEXT)
    text_track.add_segment(
        TextSegment(
            material_id=text_material.id,
            target_timerange=Timerange.from_seconds(0, 5),
        )
    )

    return draft


def test_dumps_produces_valid_json():
    draft = _build_sample_draft()
    parsed = json.loads(draft.dumps())
    assert parsed["name"] == "sample"
    assert parsed["canvas_config"] == {"width": 1080, "height": 1920, "ratio": "original"}
    assert len(parsed["tracks"]) == 3
    assert len(parsed["materials"]["videos"]) == 2  # video + image
    assert len(parsed["materials"]["audios"]) == 1
    assert len(parsed["materials"]["texts"]) == 1


def test_duration_is_derived_from_segments():
    draft = _build_sample_draft()
    # video track ends at 5s, audio and text tracks also end at 5s
    assert draft.duration == 5_000_000


def test_round_trip_preserves_structure():
    draft = _build_sample_draft()
    reloaded = Draft.loads(draft.dumps())

    assert reloaded.name == draft.name
    assert reloaded.width == draft.width
    assert reloaded.height == draft.height
    assert len(reloaded.tracks) == len(draft.tracks)

    main_video = reloaded.get_track("main_video")
    assert len(main_video.segments) == 2
    assert main_video.segments[0].target_timerange == Timerange.from_seconds(0, 3)
    assert main_video.segments[0].clip_settings.scale_x == 1.2

    assert len(reloaded.video_materials) == 2
    assert len(reloaded.audio_materials) == 1
    assert len(reloaded.text_materials) == 1
    text_material = next(iter(reloaded.text_materials.values()))
    assert text_material.text == "Hello, CapCut!"


def test_save_and_load(tmp_path):
    draft = _build_sample_draft()
    path = tmp_path / "draft_content.json"
    draft.save(path)

    reloaded = Draft.load(path)
    assert reloaded.name == draft.name
    assert len(reloaded.tracks) == 3
