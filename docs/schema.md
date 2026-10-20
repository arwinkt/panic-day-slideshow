# Authored JSON plan contract

`python build.py examples/plan.json --out output`

Python 3.9+; standard library only. UTF-8 JSON (a UTF-8 BOM is accepted). There are no AI or network calls. A human or drafting assistant must supply all claims, excerpts, speaking notes and discussion questions. Read this contract before drafting a plan. Do not invent evidence, running screenshots or source locations.

## Exact required fields

The root must be an object. Every listed field is required; optional fields are not needed. Extra keys are ignored, never rendered. Every string below must contain non-whitespace text unless stated otherwise.

| Root key | Type | Meaning |
| --- | --- | --- |
| `title` | string | Project/deck title |
| `subtitle` | string | Context; identify fictional examples |
| `target_seconds` | positive integer | Desired speaking budget; boolean/float not accepted |
| `evidence` | array of evidence objects | Can be empty if there is no evidence; do not fabricate it |
| `slides` | nonempty array of slide objects | Display order |
| `questions` | array of question objects | Authored rehearsal questions, can be empty; not exam predictions |

### Evidence objects

All evidence requires:

- `id`: unique string matching `[A-Za-z][A-Za-z0-9_-]*`.
- `kind`: exactly `code`, `devlog`, or `image`.
- `source`: nonempty provenance label. For code, use its relative source path. For a devlog, include filename and entry/section. For images, identify the capture or illustration honestly. This label is plain text, not a path the builder opens.

For `code`, also require `text` (literal excerpt), `start_line` and `end_line` (positive integers, inclusive). The range must match `len(text.splitlines())`. Do not include Markdown fences in `text`. The builder does not copy or inspect referenced source files; authors must verify excerpts and line numbers against a fixed source snapshot. Never insert private paths or secret excerpts.

For `devlog`, also require `text` (literal quoted excerpt). Put the entry locator in `source`; distinguish a fictional example from a real project history.

For `image`, also require `asset` (path relative to the JSON plan directory) and `alt` (meaningful description). Supported assets: PNG, JPEG or restricted inert SVG, at most 8 MiB each. PNG/JPEG signatures are checked, not fully decoded. Actual image validity can still require browser inspection. SVG permits only basic shapes/text/grouping/title/description; no scripts, styles, references, event handlers, declarations, entities, external resources or foreign objects. Raster images are simplest for actual screenshots. Do not label a mockup/illustration as a running application screenshot.

Assets must resolve within the plan directory, including symlink/junction resolution. Absolute, remote, protocol-relative, drive-letter, data URI and escaped paths are rejected. No URL is fetched. Windows backslashes in relative paths are accepted, though `/` is recommended.

### Slide objects

- `title`: string.
- `seconds`: positive integer, authored estimate of speaking duration.
- `body`: string, audience-facing claim/context.
- `evidence`: array of existing evidence ID strings, may be empty.
- `say`: string, full spoken script, not just a heading.
- `show`: string, explicit action cue, e.g. `SHOW CODE: src/count.py lines 4–6`.
- `limitations`: string, honest scope caveat; say what was not established.

The sum of slide `seconds` must equal `target_seconds` exactly. This checks budget arithmetic only. The builder neither estimates speech length nor times a rehearsal. Adjust the authored allocations or spoken text after an actual timed run.

### Question objects

- `question`: string, authored rehearsal/discussion prompt.
- `answer`: string, grounded answer.
- `evidence`: array of existing evidence ID strings, may be empty for explicitly unestablished answers.
- `limitations`: string, uncertainty or scope boundary.

All questions appear in `questions.md`. A slide's presenter notes include questions sharing at least one of that slide's evidence IDs. Questions without evidence remain in `questions.md`, not in per-slide notes.

## Minimal valid plan

```json
{
  "title": "Small demonstration",
  "subtitle": "Authored rehearsal",
  "target_seconds": 30,
  "evidence": [],
  "slides": [{
    "title": "State the boundary",
    "seconds": 30,
    "body": "No implementation evidence supplied yet.",
    "evidence": [],
    "say": "This placeholder states a proposed scope, not a completed implementation.",
    "show": "SHOW SLIDE: the proposed scope only.",
    "limitations": "No implementation or performance claim has been established."
  }],
  "questions": []
}
```

## Outputs and safety boundaries

Validation, image loading and rendering finish before any output directory/file is created. Invalid JSON/plans/assets return a concise `Error:` and nonzero exit code, without a traceback. Output consists of `slideshow.html`, `script.md`, `questions.md`. Existing ordinary output files are replaced on a successful rebuild. Choose a dedicated output directory. Destinations must not be symlinks, directories or aliases/hard links of plan/assets. A filesystem write failure may leave partial outputs; writes are not a multi-file transaction. Do not modify inputs/links concurrently with a build.

The HTML escapes every authored text field; no user JSON is embedded in executable script. Images are data URIs, not inline SVG. CSS, JavaScript and images are included in the one HTML file; there are no external fonts/assets/requests. Markdown companions preserve authored Markdown as plain file text: do not treat them as sanitized HTML or trust arbitrary Markdown renderers.

Notes are hidden by default. Toggle **Presenter notes** locally; **Audience mode** hides notes and their toggle. Open `slideshow.html?mode=audience` for a separately opened audience view. These are independent windows, not synchronized presenter/audience screens. Notes remain in the HTML source: audience mode is a display preference, not redaction. Never include private notes you cannot share. Arrow keys/Home/End and Previous/Next navigate. Printing includes all audience slides and excludes notes. Without JavaScript, print preview still reveals all audience slides.

## Example source snapshot

`examples/plan.json` quotes `examples/seed_desk.py` lines 4–6 and 10–11 exactly, and Entry 01 from `examples/devlog.md`. The SVG is a labelled, locally authored illustration. All project history/data is fictional. The tests check source snapshot consistency so edits do not silently invalidate the example. The 120-second total is an authored budget, not a measured presentation length.
