from pycapcut.workflow import LANGUAGE_PACE_DEFAULTS, script_to_draft


def test_one_segment_per_non_blank_line():
    script = "첫 번째 문장입니다.\n\n두 번째 문장.\n   \n세 번째."
    draft = script_to_draft(script, chars_per_second=10, min_duration=1.0, gap=0.5)

    track = draft.get_track("script")
    assert len(track.segments) == 3
    assert len(draft.text_materials) == 3
    texts = [m.text for m in draft.text_materials.values()]
    assert texts == ["첫 번째 문장입니다.", "두 번째 문장.", "세 번째."]


def test_segments_are_sequential_with_gap():
    draft = script_to_draft("abcdefghij\nklmnop", chars_per_second=10, min_duration=0.1, gap=0.2)
    track = draft.get_track("script")
    first, second = track.segments

    assert first.target_timerange.start == 0
    assert first.target_timerange.duration == 1_000_000  # 10 chars / 10 cps
    assert second.target_timerange.start == first.target_timerange.end + 200_000


def test_min_duration_applied_to_short_lines():
    draft = script_to_draft("hi", chars_per_second=10, min_duration=2.0, gap=0)
    track = draft.get_track("script")
    assert track.segments[0].target_timerange.duration == 2_000_000


def test_blank_script_produces_no_segments():
    draft = script_to_draft("\n\n   \n", chars_per_second=10, min_duration=1.0, gap=0)
    track = draft.get_track("script")
    assert track.segments == []
    assert draft.duration == 0


def test_lang_applies_language_pace_default():
    line = "あ" * 12  # 12 chars
    draft = script_to_draft(line, lang="ja", gap=0)
    ja_cps = LANGUAGE_PACE_DEFAULTS["ja"]["chars_per_second"]
    expected_duration = round(max(12 / ja_cps, LANGUAGE_PACE_DEFAULTS["ja"]["min_duration"]) * 1_000_000)
    track = draft.get_track("script")
    assert track.segments[0].target_timerange.duration == expected_duration


def test_explicit_chars_per_second_overrides_lang_default():
    line = "a" * 20
    draft = script_to_draft(line, lang="ja", chars_per_second=20, min_duration=0, gap=0)
    track = draft.get_track("script")
    assert track.segments[0].target_timerange.duration == 1_000_000  # 20 chars / 20 cps


def test_unknown_lang_falls_back_to_default_pace():
    default_draft = script_to_draft("hello world", gap=0)
    unknown_lang_draft = script_to_draft("hello world", lang="xx", gap=0)
    assert (
        default_draft.get_track("script").segments[0].target_timerange.duration
        == unknown_lang_draft.get_track("script").segments[0].target_timerange.duration
    )
