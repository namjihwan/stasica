# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Static informational site about Panmunjom (판문점) tour availability. All content is in Korean. There is no build system, package manifest, test suite, or linter — the two HTML files are the entire codebase.

## Development

- No build or install step. Preview a page by opening it directly in a browser, or serve the repo root with `python3 -m http.server`.
- Styling comes from the Tailwind CDN (`cdn.tailwindcss.com`) at runtime, so pages must be viewed with network access; there is no local CSS pipeline.

## Architecture

- `index.html` — the main page. Fully self-contained (inline CSS and vanilla JS): an interactive timeline of tour suspension events, accordion FAQ sections, and an "ask AI" feature that calls the Gemini API (`gemini-2.0-flash`) via `fetch`. The `apiKey` constant in its script is intentionally an empty string — it relies on a hosting runtime that injects the key; the feature will not work when opened as a plain local file. Chart.js is loaded from a CDN but currently unused.
- `panmunjom_tour_guide.html` — a simpler, non-interactive version of the same content. It is not linked from `index.html`; the two pages duplicate the tour-status facts, so content updates (dates, status changes) usually need to be applied to both.
