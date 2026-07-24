from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .workflow import script_to_draft


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="pycapcut", description="pycapcut command-line tools")
    subparsers = parser.add_subparsers(dest="command", required=True)

    script_parser = subparsers.add_parser(
        "script-to-draft",
        help="Turn a plain-text script into a CapCut draft_content.json (one text segment per line)",
    )
    script_parser.add_argument(
        "script", type=Path, help="Path to a script text file, one line per caption ('-' for stdin)"
    )
    script_parser.add_argument("-o", "--output", type=Path, default=Path("draft_content.json"))
    script_parser.add_argument("--name", default="script_draft")
    script_parser.add_argument("--width", type=int, default=1080)
    script_parser.add_argument("--height", type=int, default=1920)
    script_parser.add_argument("--fps", type=int, default=30)
    script_parser.add_argument(
        "--lang",
        default=None,
        help="Subtitle language (ko, ja, zh, en, ...) — picks a reading-pace default; see LANGUAGE_PACE_DEFAULTS",
    )
    script_parser.add_argument(
        "--chars-per-second", type=float, default=None, help="Overrides the --lang pace default"
    )
    script_parser.add_argument(
        "--min-duration", type=float, default=None, help="Overrides the --lang pace default"
    )
    script_parser.add_argument("--gap", type=float, default=0.3)
    script_parser.add_argument("--font-size", type=float, default=8.0)
    script_parser.add_argument("--text-color", default="#FFFFFF")

    args = parser.parse_args(argv)

    if args.command == "script-to-draft":
        text = sys.stdin.read() if str(args.script) == "-" else args.script.read_text(encoding="utf-8")
        draft = script_to_draft(
            text,
            name=args.name,
            width=args.width,
            height=args.height,
            fps=args.fps,
            lang=args.lang,
            chars_per_second=args.chars_per_second,
            min_duration=args.min_duration,
            gap=args.gap,
            font_size=args.font_size,
            text_color=args.text_color,
        )
        draft.save(args.output)
        segment_count = len(draft.get_track("script").segments)
        print(f"Wrote {segment_count} text segments ({draft.duration / 1_000_000:.1f}s) to {args.output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
