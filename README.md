# pycapcut

A lightweight Python library for programmatically creating and editing
[CapCut](https://www.capcut.com/) draft projects (`draft_content.json`).

This is an independent implementation, not affiliated with ByteDance/CapCut
or with the similarly-named [pyCapCut](https://github.com/GuanYixuan/pyCapCut)
project.

## Install

```bash
pip install -e ".[test]"
```

## Usage

### Build a new draft

```python
from pycapcut import Draft, TrackType, VideoSegment, AudioSegment, TextSegment, Timerange

draft = Draft(name="my_project", width=1080, height=1920, fps=30)

video = draft.add_video_material("footage/clip1.mp4", width=1920, height=1080, duration=5_000_000)
audio = draft.add_audio_material("audio/song.mp3", duration=10_000_000)
text = draft.add_text_material("Hello, CapCut!", font_size=12.0, text_color="#FF0000")

video_track = draft.add_track(TrackType.VIDEO, name="main_video")
video_track.add_segment(VideoSegment(
    material_id=video.id,
    target_timerange=Timerange.from_seconds(0, 3),
    source_timerange=Timerange.from_seconds(0, 3),
))

audio_track = draft.add_track(TrackType.AUDIO)
audio_track.add_segment(AudioSegment(
    material_id=audio.id,
    target_timerange=Timerange.from_seconds(0, 5),
    volume=0.8,
))

text_track = draft.add_track(TrackType.TEXT)
text_track.add_segment(TextSegment(
    material_id=text.id,
    target_timerange=Timerange.from_seconds(0, 5),
))

draft.save("draft_content.json")
```

Images share the video track/material type, tagged as `"photo"`:

```python
photo = draft.add_image_material("images/photo.jpg", width=800, height=600)
video_track.add_segment(VideoSegment(
    material_id=photo.id,
    target_timerange=Timerange.from_seconds(3, 2),
))
```

### Edit an existing draft

```python
from pycapcut import Draft, TrackType, VideoSegment, Timerange

draft = Draft.load("path/to/draft_content.json")

clip = draft.add_video_material("footage/extra.mp4", duration=2_000_000)
draft.get_track("main_video").add_segment(VideoSegment(
    material_id=clip.id,
    target_timerange=Timerange.from_seconds(draft.duration / 1_000_000, 2),
))

draft.save("path/to/draft_content.json")
```

Track types and material categories this library doesn't model yet
(stickers, effects, transitions, ...) are preserved verbatim when loading
and saving, so editing one part of a real draft won't drop the rest.

## Claude → script → CapCut workflow

This automates step 2 of the "Claude writes the script, CapCut edits the
video" workflow: pasting the script into CapCut's text tool. Give
`script_to_draft` a plain-text script (one line/sentence per caption) and
it lays each line out as its own text segment, timed sequentially by an
estimated reading pace:

```python
from pycapcut import script_to_draft

draft = script_to_draft(claude_generated_script, name="ai_history_ep1")
draft.save("draft_content.json")
```

Or from the command line:

```bash
pycapcut script-to-draft script.txt -o draft_content.json --lang ja
```

### Subtitle language / reading pace

Segment duration is estimated from line length divided by a reading-pace
constant (`chars_per_second`), so it needs to match the target subtitle
language — Japanese/Chinese read slower per character than Korean or
Latin scripts. Pass `lang` to pick a built-in default instead of tuning
`chars_per_second` by hand:

```python
draft = script_to_draft(japanese_script, lang="ja")   # ~6 chars/sec
draft = script_to_draft(korean_script, lang="ko")      # ~12 chars/sec (also the fallback default)
```

```bash
pycapcut script-to-draft script.txt -o draft_content.json --lang ja
```

`LANGUAGE_PACE_DEFAULTS` currently covers `ko`, `ja`, `zh`, `en`; an
unrecognized or omitted `lang` falls back to the Korean-like default
(12 chars/sec). An explicit `--chars-per-second`/`--min-duration` (or the
matching keyword args) always overrides the language default.

Open the resulting `draft_content.json` in CapCut and continue the rest of
the workflow by hand, same as before:

1. **Claude** — research + write the script. *(done — this is the input to `script_to_draft`)*
2. ~~**CapCut** — paste the script into `[텍스트] → [기본 텍스트]`~~ *(done — `script_to_draft` fills in the text segments directly)*
3. **CapCut** — select the text, run `[텍스트 음성 변환]` (Text to Speech) to generate the narration audio
4. **CapCut** — run `[텍스트] → [자동 자막]` to sync captions to the generated voice, then drop in matching footage/images per line

Steps 3–4 need CapCut's own TTS/caption engines and aren't reproducible by
writing JSON alone, so they stay manual.

## Data model

- `Draft` — top-level project: name, canvas size, fps, tracks, materials.
- `Track` (`TrackType.VIDEO` / `AUDIO` / `TEXT`) — an ordered lane of segments.
- `Segment` (`VideoSegment`, `AudioSegment`, `TextSegment`) — a clip placed on
  a track, referencing a material by id via `target_timerange` /
  `source_timerange` (both in microseconds).
- `VideoMaterial`, `AudioMaterial`, `TextMaterial` — the underlying assets
  segments point to.
- `Timerange` — a `(start, duration)` pair in microseconds, with
  `Timerange.from_seconds(...)` for convenience.

## Tests

```bash
pytest
```
