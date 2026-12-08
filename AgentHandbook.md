# Agent Handbook — eave playbook

Read the shared workflow handbook at
`C:/Users/zackw/Projects/agent-workflows/AgentHandbook.md` before substantive work.

## Purpose and success

Owner: Zack. This is the documentation-only setup-playbook repository for Eave,
a clean-slate successor to `eave-bo`. [README.md](README.md) is the human
starting point; [SETUP-PLAYBOOK.md](SETUP-PLAYBOOK.md) instructs a recipient's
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
  a separate recipient project folder by following [SETUP-PLAYBOOK.md](SETUP-PLAYBOOK.md).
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

For documentation changes, check local Markdown links, playbook version
discipline (bump `Playbook version` in [SETUP-PLAYBOOK.md](SETUP-PLAYBOOK.md)
whenever changing instructions), internal section/reference consistency, and
`git diff --check` whitespace. After verification, commit and push changes to
`origin/main` every time (per owner standing instruction).

## Current work

- **State (December 8, 2026):** Published the Eave setup playbook to public
  GitHub repository `https://github.com/ZackHanson/eave-playbook`. Cleaned up
  [README.md](README.md) for easier scanning (plain-language feature bullets,
  concise quick-start steps, no em dashes), kept
  [SETUP-PLAYBOOK.md](SETUP-PLAYBOOK.md) at Playbook version `2026-12-08.2`
  (explicitly embedding the three user-experience principles and pointing
  problem reporting to `https://github.com/ZackHanson/eave-playbook/issues`),
  and included the privacy-safe
  [.github/ISSUE_TEMPLATE/problem_report.md](.github/ISSUE_TEMPLATE/problem_report.md).
- **Checks:** Verified local Markdown links, zero em/en dashes in
  [README.md](README.md), playbook version header, `git diff --check`, commit,
  and remote push to `origin/main`.
- **Next action:** Test-drive [SETUP-PLAYBOOK.md](SETUP-PLAYBOOK.md) in a fresh
  empty project folder and refine based on real setup runs.
