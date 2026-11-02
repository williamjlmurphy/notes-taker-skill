# notes-taker

`/notes-taker <url-or-path>` watches a video (any yt-dlp site, or a local video/audio file) or reads a document (PDF, PPTX, DOCX, text) and writes condensed study notes in a short, hand-written style: clear headings, terse fragments, key terms defined, and a diagram or symbol only where it genuinely helps. Dates appear only when the source gives them.

It first asks what style of notes you want (Classic / Short / Detailed / Cornell, plus extras like self-test questions), then does the work.

## How it watches

`skills/notes-taker/scripts/` is a bundled copy of the engine from [bradautomates/claude-video](https://github.com/bradautomates/claude-video) (MIT): yt-dlp download, ffmpeg frames, captions first, then Whisper (WhisperX/Groq/OpenAI) as fallback, or Gemini watching the full video. Settings live in `~/.config/watch/`, shared with `/watch` if you have it. `read_doc.py` is the only addition (documents).

## Install (Claude Code)

```
/plugin marketplace add humanpersoninc/notes-taker-skill
/plugin install notes-taker@notes-taker-skill
```

Requires `ffmpeg` and `yt-dlp` (the skill's setup step installs/checks them), and `pdftotext` or `pypdf` for PDFs.

## Flags

`--short`, `--detailed`, `--cornell`, `--outline`, `--questions`, `--no-file`, `--out DIR`, `--visuals`; free text focuses the notes. Notes are saved to `./notes/<slug>.md`.
