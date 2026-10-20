# Verification — 2026-10-21

Local build only. A local commit is permitted after verification; no remotes, push or publication. Commands run from the repository root. Generator and unittest suite use Python standard library only; optional browser smoke uses the already-installed Playwright package and Chrome.

## Test-first red result

Before `build.py` existed:

```text
$ python -m unittest discover -s tests -v
ImportError: Failed to import test module: test_build
FileNotFoundError: ... build.py
Ran 1 test in 0.000s
FAILED (errors=1)
```

This was the expected failing discovery/import gate for tests written before implementation, not a claim that all individual cases executed in the red run.

## Final unit / CLI regression run

```text
$ python -m unittest discover -s tests -v
Ran 16 tests in 0.432s
OK (skipped=2)
```

14 passed; 2 file-symlink tests skipped because Windows returned `WinError 1314` (symlink creation privilege unavailable). Real directory-junction escape rejection **passed**, as did hard-linked input overwrite protection. File-symlink checks are implemented but not independently exercised on this host.

Coverage: required fields/types; malformed nested objects; nonempty slides; positive integer budgets and exact target sum; unique IDs; source labels and line-count consistency; slide/question references; remote/missing/escaped assets; SVG active content rejection; escaped script injection; embedded image data URI; output/input collision guards; invalid CLI input with concise error and no output; actual example CLI; example code/devlog snapshot consistency.

## Actual example build

```text
$ python build.py examples/plan.json --out output
Created slideshow.html
Created script.md
Created questions.md
```

The example has three slides and an authored 120-second allocation. Timing is a target/estimate, not measured delivery. `output/slideshow.html` is self-contained; the two companions are Markdown text. Existing ordinary generated outputs are replaced on rebuild. Output is gitignored.

```text
$ python examples/seed_desk.py
Seed Desk demo: 2 stock-counter checks passed
```

Code excerpts match the included source file. Devlog excerpt matches the included explicitly fictional devlog. SVG illustration is explicitly labelled as an illustration, not a running application screenshot.

## Actual browser smoke

```text
$ python tests/browser_smoke.py
Browser smoke: notes, audience query, buttons, arrows/Home/End, image decode, mobile width, print, zero remote requests, zero page errors: PASS
```

Headless Chrome opened the generated `file:` URL. Assertions covered hidden-by-default notes, presenter toggle, audience hiding, independent audience-query opening, Previous/Next/navigation keys, image decode, 390px-wide no-horizontal-overflow, print displaying all three slides with notes hidden, no HTTP(S) requests and no uncaught page errors. Reduced-motion media was enabled during print checks; no animation is shipped. This is functional browser verification, not a screen-reader audit or pixel-level visual review.

## Local Git state

`git init -b main` initialized a local repository. No remotes were created. Parent-owned README/LICENSE/prompts were added separately.

## Parent verification

Reran the unit/CLI suite: 16 tests, 14 passed and 2 skipped. Reran the generated example and browser smoke successfully. Visual inspection identified unnecessary laptop scrolling; compact-height styling and default figure-margin removal corrected it. Added and passed a browser assertion that all three example audience slides fit 1280×800 without vertical scrolling. Inspected the final desktop render and the mobile notes render. Larger user-authored slides can still need scrolling; authors must rehearse their own content. Final browser execution used Playwright's bundled Chromium because the optional system Chrome path was absent.

## Boundaries

- No source is read/copied from `source` labels by the generator. Excerpts are authored JSON values. Authors remain responsible for truthful provenance and permissions.
- Audience mode hides notes visually; it does not remove them from the HTML source. Independent windows are not synchronized.
- PNG/JPEG magic signatures are checked, not full image decoding. The example's actual SVG decoded successfully in Chrome.
- Validation precedes writes, but output writes are not a multi-file transaction if a later filesystem error occurs. Concurrent input/link mutation is outside this small local CLI's threat model.
- Questions are authored rehearsal prompts, not predictions of examination or assessment questions.
