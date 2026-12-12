# Agent Handbook — eave playbook

Read the shared workflow handbook at
`C:/Users/zackw/Projects/agent-workflows/AgentHandbook.md` before substantive work.

## Purpose and success

Owner: Zack. This is the documentation-only setup-playbook repository for Eave,
a clean-slate successor to `eave-bo`. [README.md](README.md) is the human
starting point; [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) is the lean, goal-driven
agent playbook; and [FIELD-GUIDE.md](FIELD-GUIDE.md) is the companion cookbook
of optional engineering recipes and real-world gotchas (32-bit float WAVs,
dual-mic paired files, local and cloud transcription options, silence
hallucinations, safe-to-eject checks, AI-first Markdown frontmatter, conservative
voice ID, cloud-sync handoff, and durability tips).

Success centers on four goals:
1. **User is in charge of big decisions** (routine, audio source, local vs. cloud,
   everyday AI, and optional extras — no technical quiz).
2. **Agent sets everything up** (inspects the machine, installs missing tools,
   builds the pipeline, and verifies one real recording with the user's everyday AI).
3. **Keep things flexible** (build only what fits the owner's choices — simple
   manual drop-in or always-on background automation, cloud API or offline local).
4. **Agent sends playbook issues back to the repo** (when following the playbook
   hits friction during setup or ongoing support, draft and submit an issue to
   `ZackHanson/eave-playbook` with the owner's OK so the playbook improves).

## Boundaries

- **Fresh start only:** Do not copy source code, scripts, tests, configs, models
  or personal material from `eave-bo`. Do not alter `eave-bo`'s live watcher,
  recordings, runtime state or repository from this project.
- **Documentation-only repository:** Build, install, and test the application in
  a separate recipient project folder by following [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md).
  Repository edits do not authorize software installation, background tasks,
  device watching, or changes to private local data.
- **No secrets or personal data in Git/issues:** Keep recordings, transcripts,
  API keys/tokens, credentials, and personal paths out of Git and public issues.
  During setups, respect the user's chosen local-vs-cloud mode without silently
  switching.
- **Basic data safety:** Do not delete recorder files or silently overwrite
  existing transcripts unless the owner explicitly asked, and keep speaker naming
  explicit when voice ID is enabled.
- **Repository scope:** Public GitHub repository at
  `https://github.com/ZackHanson/eave-playbook` (`origin`). Documentation-only
  playbook repository; no application runtime or private data lives here.

## Run and verify

For documentation changes, run `python -m unittest discover -s tests -v` and
`git diff --check` (covering local Markdown links, playbook version discipline—
bump `Playbook version` in [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) whenever
changing instructions—playbook size guard, field-guide TOC/example/issue-template
sync, private-leak checks, and whitespace). After verification, commit and push
changes to `origin/main` every time (per owner standing instruction).

## Current work

- **State (December 12, 2026):** Updated [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md)
  to `2026-12-12.2` and refreshed [FIELD-GUIDE.md](FIELD-GUIDE.md),
  [.github/ISSUE_TEMPLATE/problem_report.md](.github/ISSUE_TEMPLATE/problem_report.md),
  [README.md](README.md), and [tests/test_playbook.py](tests/test_playbook.py).
  Dialed back heavy privacy/security ceremony (neutral local-vs-cloud choice,
  concise basic safety defaults, dropped egress-proxy/ACL/CSRF/chat-redaction
  rules), separated the universal core from conditional pieces for greater
  flexibility, and promoted reporting playbook issues back to
  `ZackHanson/eave-playbook` into a first-class pillar for both setup and
  ongoing support.
- **Checks:** Verified `python -m unittest discover -s tests -v` (9/9 OK) and
  `git diff --check`, then committed and pushed to `origin/main`.
- **Next action:** Test-drive [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) (`2026-12-12.2`)
  in a fresh empty project folder and refine based on real setup runs.
