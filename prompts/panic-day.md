# Panic Day preparation prompt

Use with an assistant you trust with the supplied materials. Check your institution's AI rules first. Remove secrets and personal information before sharing anything. This is a manual preparation prompt, not a feature run by the Python builder.

Copy the following prompt and attach `docs/schema.md`, a copy of the example plan, your assessment criteria, the relevant source files, your devlog and genuine app captures you are permitted to share.

---

Help me prepare a short presentation explaining my own project.

My time limit: [fill in].
My own contributions: [fill in].
Assistance and third-party material to acknowledge: [fill in].
The exact assessment criteria and supplied evidence are attached.

First read the supplied input-format documentation and example. If either is missing, ask for it before writing JSON. Do not invent a schema or claim to have built or tested the slideshow.

Prepare:

1. A concise evidence map from each relevant criterion to a real code excerpt, app capture, devlog quote or test result. Name missing evidence explicitly. Distinguish core requirements from optional extras.
2. A plan JSON matching the documented format, with slide timings that fit my time limit. Include what to SHOW, what to SAY, the evidence, and source references. Speaker notes should be readable aloud in plain English. Don't put navigation instructions inside the spoken script.
3. Practice questions and short answers grounded in those sources. Include questions about design choices, data structures, error handling, tests, limitations and contribution where relevant. These are possible practice questions, not a prediction of my examiner's questions.
4. A list of claims I must verify before presenting.

Rules:
- Use only the supplied sources. Do not invent features, test passes, development history, quotations or screenshots.
- Preserve code exactly and give its real file and line range. Keep excerpts short enough to read on a projector. Line numbers apply to the supplied revision only.
- Clearly label live captures, historical captures, simulated examples and illustrations.
- For devlog evidence, quote the actual text and identify its entry or page. Do not rewrite a quote as though it were original evidence.
- Do not claim I worked solo or authored everything unless my contribution statement supports it. Keep assistance acknowledgements accurate.
- Separate what is demonstrated, inferred, planned and unverified. An app screenshot does not prove a live feature or passing test.
- Do not modify my project, run risky live actions, overwrite saves, submit anything, publish anything or contact anyone.
- Do not copy private paths, student details, credentials or personal data into a shareable plan. Use safe source labels and relative asset paths, while keeping references useful.
- Include a fallback for a failed live demo, but flag any criterion that still needs a real live demonstration.

After writing the plan, tell me to run the documented builder locally and rehearse. Treat speaking duration as unmeasured until I time myself.
