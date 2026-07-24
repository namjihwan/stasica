import json

from pycapcut import Draft


RAW_DRAFT = {
    "id": "ABC-123",
    "name": "legacy",
    "duration": 1_000_000,
    "fps": 30,
    "canvas_config": {"width": 1080, "height": 1920, "ratio": "9:16"},
    "tracks": [
        {
            "id": "sticker-track-1",
            "type": "sticker",
            "name": "sticker_track",
            "segments": [{"id": "seg1", "material_id": "mat1", "target_timerange": {"start": 0, "duration": 1000}}],
        }
    ],
    "materials": {
        "videos": [],
        "audios": [],
        "texts": [],
        "stickers": [{"id": "mat1", "resource_id": "sticker-xyz"}],
    },
    "extra_info": {"some_future_field": True},
}


def test_unknown_track_and_material_categories_round_trip():
    draft = Draft.from_dict(RAW_DRAFT)

    # Known typed collections are empty since none were provided.
    assert draft.video_materials == {}
    assert len(draft.tracks) == 1

    reloaded = json.loads(draft.dumps())

    # The sticker track and its material category survive untouched.
    assert reloaded["tracks"][0]["type"] == "sticker"
    assert reloaded["tracks"][0]["id"] == "sticker-track-1"
    assert reloaded["materials"]["stickers"] == [{"id": "mat1", "resource_id": "sticker-xyz"}]

    # Unknown top-level keys are preserved too.
    assert reloaded["extra_info"] == {"some_future_field": True}
