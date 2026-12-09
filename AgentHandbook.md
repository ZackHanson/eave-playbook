# Agent Handbook — eave playbook

Read the shared workflow handbook at
`C:/Users/zackw/Projects/agent-workflows/AgentHandbook.md` before substantive work.

## Purpose and success

Owner: Zack. This is the documentation-only setup-playbook repository for Eave,
a clean-slate successor to `eave-bo`. [README.md](README.md) is the human
starting point; [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) instructs a recipient's
coding agent to inspect the host, select suitable local audio tooling and
speech/diarization/voice models, build, install, and verify the complete local
voice-transcript appliance on that machine.

Success means enabling any recipient's coding agent to deliver an
appliance-like, low-maintenance, local-first system that turns daily voice
recordings (originally DJI Mic 3 recordings on Windows, or any approved
microphone/drop-in source) into trustworthy, timestamped, speaker-labelled
Markdown transcripts—structured primarily for **downstream AI access**, as the
human will almost never need to read through archived transcripts directly.

## Boundaries

- **Fresh start only:** Do not copy source code, scripts, tests, configs, models
  or personal material from `eave-bo`. Do not alter `eave-bo`'s live watcher,
  recordings, runtime state or repository from this project.
- **Documentation-only repository:** Build, install, and test the application in
  a separate recipient project folder by following [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md).
  Repository edits do not authorize software installation, background tasks,
  device watching, or changes to private local data.
- **Privacy and local-first defaults:** Keep recordings, transcripts, voice
  profiles/embeddings, review drafts, runtime state, downloaded models,
  credentials, and local settings out of Git and hosted-model prompts. Default
  to 100% offline local speech processing; do not introduce cloud speech
  inference, external sharing, new device access, or unattended system hooks
  without explicit owner authorization.
- **Data integrity and explicit identity:** Preserve source audio untouched,
  avoid silent overwrites of existing transcripts or archives, and keep speaker
  identity enrollment explicit and user-confirmed rather than automatic or
  inferred.
- **Repository scope:** Public GitHub repository at
  `https://github.com/ZackHanson/eave-playbook` (`origin`). Documentation-only
  playbook repository; no application runtime or private data lives here.

## Run and verify

For documentation changes, run `python -m unittest discover -s tests -v` and
`git diff --check` (covering local Markdown links, playbook version discipline—
bump `Playbook version` in [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) whenever
changing instructions—section/reference consistency, issue-template field sync,
private-leak checks, and whitespace). After verification, commit and push
changes to `origin/main` every time (per owner standing instruction).

## Current work

- **State (December 8, 2026):** Iterated [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md)
  through independent cold-start QA evaluations from `2026-12-08.3` (8.5/10) to
  Playbook version `2026-12-08.15` (`35,782 bytes` / `34.94 KiB`, 490 lines,
  4,316 words — staying under the 35 KiB fetch-truncation guard). Achieved
  **9.5 / 10 (95 / 100)** overall (Product Spec **9.6/10**, Agent Executability
  **9.4/10**) with **8/8 cold-start stress scenarios PASS** and zero critical
  or medium findings. Also tightened [README.md](README.md), aligned
  [.github/ISSUE_TEMPLATE/problem_report.md](.github/ISSUE_TEMPLATE/problem_report.md),
  and expanded [tests/test_playbook.py](tests/test_playbook.py) to 11 automated
  integrity checks (including canonical YAML/`index.jsonl` sync, CLI-in-prose
  cross-checking, anti-bureaucracy, 35 KiB size guard, and private-leak checks).
- **Checks:** Verified `python -m unittest discover -s tests -v` (11/11 OK) and
  `git diff --check`, then committed and pushed to `origin/main`.
- **Next action:** Test-drive [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) (`2026-12-08.15`)
  in a fresh empty project folder and refine based on real setup runs.
