# Panic Day Slideshow

**Your presentation is soon. Your app, code and devlog are in three different windows.**

Put the evidence and the words you need beside each other, in one offline slideshow.

This grew out of a last-minute university demo: we assembled app captures, exact code excerpts and development-log evidence into a short deck, then wrote a script for each slide. This repo turns that preparation workflow into a reusable toolkit. It does not include the original coursework.

## Try it

You need Python 3.10 or newer. The builder uses only the Python standard library.

```sh
git clone https://github.com/arwinkt/panic-day-slideshow.git
cd panic-day-slideshow
python build.py examples/plan.json --out output
```

The clone URL is the intended publication address; until this repository is published, download the project folder and run the last command inside it.

Open `output/slideshow.html` in your browser. It works offline, including its embedded images. Use the on-screen navigation or the arrow keys. Speaker notes are hidden by default; enable them only when you want them visible. **A screen share shares whatever is on that screen, including notes you turn on.**

The build also produces:

- `script.md`: slide-by-slide speaking notes and show cues.
- `questions.md`: authored practice questions, answers and evidence references.

The bundled project is fictional demonstration material. Replace it with evidence from your own work before presenting.

## Make your own

1. Copy `examples/` into a private folder outside this repository.
2. Read [the input format](docs/schema.md), then replace the example plan and assets.
3. Give each claim a source: a code file and line range, a genuine app capture, or a quoted devlog entry. Check that the source matches the revision you will present.
4. Write two separate things per slide: what to **SHOW**, and what to **SAY**. Put likely questions and source-backed answers into the plan too.
5. Build your plan:

   ```sh
   python build.py path/to/your/plan.json --out output
   ```

6. Rehearse aloud. Trim text until you can explain the evidence within your allotted time. Declared slide timings are a plan, not a measurement of your speaking speed.
7. Keep the actual app and original sources available if your assessment requires a live demonstration or the examiner asks to inspect them. Screenshots are fallback evidence, not proof that a feature works now.

To use an AI assistant for preparation, start with [the preparation prompt](prompts/panic-day.md). The builder itself does not call an AI model or send your files anywhere.

## A useful order when you're short on time

| Part | What to show | What you should be able to explain |
| --- | --- | --- |
| Working result | A genuine capture or bounded live demo | What the user can do |
| Main mechanism | A short exact code excerpt | How input becomes output |
| Design choice | Code plus a relevant devlog entry | Why you chose it and what you rejected |
| Testing | Real test evidence | What passed, what failed, what remains untested |
| Limits | A concrete constraint or known issue | What you would fix next |

Start from your assessment's actual criteria. This table is a preparation aid, not a rubric or a promise of marks.

## Practice questions

Prepare for questions you can answer from your own evidence, for example:

- Where does the application keep its state?
- What happens with invalid input?
- Why this data structure rather than the alternative?
- Show one bug you found and how you checked the fix.
- Which parts are yours, and what help did you use?

These are practice prompts. Nobody here knows what your examiner will ask. If the evidence is missing, record the gap rather than inventing an answer.

## Privacy and academic use

- Do not commit assessment submissions, student IDs, account details, private URLs, access tokens or screenshots containing personal information.
- Review screenshots and devlog excerpts before sharing. Code excerpts can contain secrets too.
- The generated HTML contains the evidence you embedded. Sharing it shares those contents.
- Use this to explain work you understand and are allowed to present. Follow your institution's rules on AI assistance, collaboration and attribution. Do not claim generated work or someone else's contribution as your own.
- Keep live captures, historical captures and illustrations clearly distinguished. Never label a simulation as a real incident or a real feature demonstration.

## Development

```sh
python -m unittest discover -s tests -v
python build.py examples/plan.json --out output
```

See [verification notes](docs/verification.md) for what was actually exercised. Generated output and your private working material should stay out of Git.

MIT licensed. Built from an actual panic-day workflow, with AI assistance.
