# Local credential audit

Audit performed 21 October 2026. Repository not published; no Git remote is configured. This report does not authorise publication.

## Executed checks

- Downloaded official Gitleaks 8.30.1 Windows x64 release and verified the archive SHA-256 against its release checksum file before execution.
- Ran `gitleaks git` over all reachable local history with `--log-opts=--all --redact=100`.
- Ran `gitleaks dir` against the working repository, including generated output.
- Independently scanned historical text blobs, tracked working files and generated HTML/Markdown for provider-shaped keys, credential assignments and selected private path/contact identifiers. Finding values were not printed.
- Inspected tracked paths: source, documentation, fictional example and tests only. No credential files, environment files, session stores, personal submissions or databases are tracked. The example SVG is authored text with a clearly labelled fictional illustration.

## Result

Both Gitleaks scans returned exit code 0 and zero findings. The independent supplemental scan returned no findings. Scans were rerun after the documentation changes were committed. The repository intentionally contains the public account name in its proposed URL and the author's first name in the licence; these are attribution, not credentials.

No discovered credentials needed removal or rotation. This is a bounded clean scan, not proof that every possible secret format is detectable. Unreachable/deleted Git objects, external account security, future changes and files a student later supplies are outside scope. There are no remote repository settings, Actions logs, releases or public copies at the intended address to audit.

The toolkit sends no files or credentials to AI providers itself. If a student attaches their materials to an external AI assistant, that assistant's privacy and retention terms apply.
