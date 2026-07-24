---
name: capcut-script-to-draft
description: Turn a video script (written by Claude or supplied by the user) into a CapCut draft_content.json with timed subtitle/text segments, using the pycapcut library in this repo (src/pycapcut/). Use this whenever the user wants to build, export, or automate a CapCut draft from a script — phrases like "캡컷 draft 만들어줘", "스크립트를 캡컷으로", "일본어/한국어/중국어 자막으로 캡컷 draft", "turn this script into a CapCut project", "script to capcut", or any request to prep a script for CapCut's text tool / TTS / auto-caption pipeline. Also trigger when the user asks about the "Claude writes the script, CapCut edits the video" workflow, even if they don't name pycapcut directly.
---

# CapCut script → draft workflow

This skill wires up the `pycapcut` library already built in this repo
(`src/pycapcut/`) to automate step 2 of the 4-step pipeline:

1. **Claude** researches and writes the video script.
2. **pycapcut** (this skill) lays the script out as timed text segments and
   writes `draft_content.json` — this is the part that used to be "copy the
   script, paste it into CapCut's `[텍스트] → [기본 텍스트]` tool by hand."
3. **CapCut** (manual, inside the app) — select the text, run
   `[텍스트 음성 변환]` (Text to Speech) to generate narration audio.
4. **CapCut** (manual, inside the app) — run `[텍스트] → [자동 자막]` to sync
   captions to the generated voice, then drop in matching footage/images.

pycapcut cannot do steps 3–4 itself: TTS and auto-captioning run on
CapCut's own servers/engine, not something reproducible by writing JSON.
Don't try to fake or skip past them — just hand the user a draft file
that's ready for those two manual steps and tell them exactly what to
click next.

## When you run this

1. **Get or write the script.** If the user hasn't provided one, write it
   yourself (research + script-writing, same as step 1 above). The script
   should be plain text, **one caption/sentence per line** — each line
   becomes its own text segment, so break it up the way you want the
   subtitles to appear on screen, not as one giant paragraph.

2. **Figure out the target subtitle language.** Ask or infer it from
   context (the script's own language, or what the user explicitly wants
   captions in — e.g. they may write a Korean script but want Japanese
   subtitles, which means the script text itself should be in Japanese
   before this step, since pycapcut lays out whatever text you give it
   verbatim). Map it to one of the built-in pace presets in
   `src/pycapcut/workflow.py::LANGUAGE_PACE_DEFAULTS`:
   `ko` (~12 chars/sec), `ja` (~6 chars/sec), `zh` (~9 chars/sec),
   `en` (~17 chars/sec). Japanese/Chinese read slower per character than
   Korean or Latin scripts, so picking the right `lang` matters for
   getting subtitle timing right — an unrecognized or omitted language
   falls back to the Korean-like default (12 chars/sec), which is usually
   too fast for Japanese and gives you clipped captions.

3. **Make sure pycapcut is installed.** From the repo root (this repo
   already has `pyproject.toml` + `src/pycapcut/`):
   ```bash
   pip install -e .
   ```
   Skip this if a previous step in the same session already did it.

4. **Generate the draft.** Either the CLI or the Python API works —
   prefer the CLI for a one-off script, the API if you're already writing
   Python (e.g. combining this with other draft edits from the same
   session).

   CLI:
   ```bash
   pycapcut script-to-draft script.txt -o draft_content.json --lang ja
   ```

   Python:
   ```python
   from pycapcut import script_to_draft

   draft = script_to_draft(script_text, name="my_video", lang="ja")
   draft.save("draft_content.json")
   ```

   Only pass `--chars-per-second` / `--min-duration` (or the matching
   keyword args) if the user wants to override the language default —
   otherwise let `lang` pick sane defaults.

5. **Report back.** Tell the user where `draft_content.json` landed, how
   many segments/how long the timeline is (the CLI prints this — e.g.
   `Wrote 4 text segments (22.7s) to draft_content.json`), and remind them
   of the two remaining manual CapCut steps (TTS, then auto-captions) so
   they know what to do with the file next. Don't claim the draft has
   narration or synced captions yet — it only has the text segments.

## Notes

- This only builds the **text track**. If the user also wants footage,
  music, or images pre-placed on other tracks, use the rest of the
  `pycapcut` API directly (`Draft.add_track`, `add_video_material`,
  `add_audio_material`, etc. — see the repo's `README.md`) rather than
  trying to force it through `script_to_draft`, which is single-purpose
  by design (one text segment per script line).
- `script_to_draft` only estimates timing from text length — it does not
  know the real length of the eventual TTS audio. If the user later
  generates narration in CapCut and it runs long/short against these
  estimates, that's expected; CapCut's own auto-caption step (4) is what
  actually syncs captions to the real audio.
- Unrecognized track types/material categories in an existing draft are
  preserved on load+save by the underlying `Draft` class, so it's safe to
  layer this skill's output into a draft that already has other CapCut
  content, or to `Draft.load()` an existing draft and add a new text
  track from a script.
