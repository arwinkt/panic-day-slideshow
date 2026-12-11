# Panic Day Slideshow

## Fictional demo

This screenshot shows the deck generated from the fictional example in this repository.

![Generated slide from the fictional example](docs/fictional-demo.png)


**Give your AI this repo. Prepare the presentation together.**

Your presentation is soon. Your evidence is scattered across files. Panic Day is a short AI-guided working session that brings the required material into one clean slideshow and matching spoken script, fitted to your actual time limit.

It grew out of a last-minute university demo: app captures, code and development-log evidence were assembled into a nine-slide presentation with a five-minute allocation. The reusable part is how the session works. Your subject might instead need case evidence, an argument, calculations, research findings or a design portfolio. This repository contains no original coursework.

## Start here: send this to your AI

> Read this repo's README and `prompts/panic-day.md`, then run a Panic Day session with me. My subject is [subject], I present in [time remaining], and my presentation limit is [limit]. Help me cover the actual assessment requirements, explain the likely follow-up points and produce a sharp slideshow plus a complete script. Ask for missing essentials together, then work with what I give you. Don't start by making me install software or write JSON.

Attach the assessment brief/rubric and your current work. The AI should read the [session playbook](prompts/panic-day.md), ask only for missing information, propose a tight route, then build and revise the presentation with you.

If your AI cannot read repo links, paste the playbook into the chat. If it cannot create slides or files, it can still provide complete slide content and a script, but it must say that no deck file was created. File access, slide creation and export depend on the AI tools you use; this repo does not give an assistant capabilities it lacks.

The intended publication address is `https://github.com/arwinkt/panic-day-slideshow`. Until published, share the folder or the playbook file instead.

## How the session works

1. **Establish the constraints.** Subject, brief/rubric, preparation time, exact presentation limit, whether Q&A is included, required demonstrations and your contribution.
2. **Read your work.** Identify the evidence and explanations that satisfy the criteria. Flag missing material instead of inventing it.
3. **Agree on a short route.** Prioritise the required content and the choices you need to explain. Don't force a fixed slide count.
4. **Build the deck and full script together.** Include relevant evidence on screen, with separate SAY and SHOW cues. When you say "include this" or "what if they ask that?", update both without losing the time budget.
5. **Rehearse and close gaps.** Allocate the usable talk time, time a real read-through, and keep remaining practice questions in backup notes.

A clear explanation can answer likely follow-ups before they are asked. It cannot guarantee no questions or a particular mark. Respect reserved Q&A; do not pad the talk to run out the examiner's clock.

## Different subjects, different evidence

| Studying | Bring | The session can focus on |
| --- | --- | --- |
| Computing / engineering | Project, source or schematic, design record, tests | How it works, decisions, failures and improvements |
| Business / economics | Case, data, calculations, proposal | Recommendation, assumptions, alternatives and risk |
| Science / research | Report, methods, results, figures | Method, interpretation, uncertainty and limitations |
| Humanities / social sciences / law | Essay, readings, authorities, argument | Thesis, sources, counterarguments and analysis |
| Health / education | Permitted de-identified case, literature, framework | Rationale, application, ethics and reflection |
| Design / creative work | Brief, artefacts, iterations, critique | Intent, process, choices and constraints |

Your actual assessment instructions take precedence. These are adaptation examples, not a claim that the toolkit has been tested across every discipline or institution. Follow your course's AI, collaboration, citation and confidentiality rules. Do not upload identifiable patient, client or participant information.

## Optional: try the offline builder

The session playbook is the main entry point. A small Python builder is included for assistants or users who want a self-contained HTML slideshow. It uses only the Python standard library and needs Python 3.10 or newer.

From the project folder:

```sh
python build.py examples/plan.json --out output
```

Open `output/slideshow.html`. The build also creates `script.md` and `questions.md`. The example is fictional and its illustration is explicitly labelled, not presented as a working-app screenshot.

The builder takes an authored JSON plan; it does not itself read your assignment, call an AI, research a subject, create charts, import PDFs or export PowerPoint. The AI playbook can use other permitted tools for those tasks. Read [the input format](docs/schema.md) if you choose this route.

Use arrow keys or the on-screen controls. Speaker notes are hidden by default. **Sharing your screen shares notes you turn on.** Audience mode hides notes visually; notes remain in the HTML source. Generated HTML contains the evidence you embedded, so sharing the file shares those contents.

Declared slide timings are estimates until you rehearse. Keep the real application, sources or practical task ready if your assessment requires them; screenshots do not replace a required live demonstration.

## Privacy and academic use

- Keep your work in a private folder outside this repository. Do not commit submissions, credentials, student IDs, personal details or private URLs.
- Review captures, excerpts and notes before sharing. Use only work you have permission to use and acknowledge assistance accurately.
- Preserve original evidence. Do not invent results, citations, test passes, personal experiences or contribution claims.
- Check [the security audit](docs/security-audit.md) for this repository's audit scope. An audit of the toolkit does not check files you later attach to your own AI or add to a slideshow.

## Development

```sh
python -m unittest discover -s tests -v
python build.py examples/plan.json --out output
```

See [verification notes](docs/verification.md) for executed checks and limitations. The optional browser smoke test additionally needs Playwright. Generated output is gitignored.

MIT licensed. Prepared with AI assistance.
