# Agent Handbook — eave playbook

Read the shared workflow handbook at
`C:/Users/zackw/Projects/agent-workflows/AgentHandbook.md` before substantive work.

## Purpose and success

Owner: Zack. This is the documentation-only setup-playbook repository for Eave,
a clean-slate successor to `eave-bo`. [README.md](README.md) is the human
starting point; [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) is the lean, goal-driven
agent playbook; and [FIELD-GUIDE.md](FIELD-GUIDE.md) is the companion cookbook
of battle-tested engineering recipes and real-world gotchas (32-bit float WAVs,
dual-mic paired files, ungated local speech stacks, silence hallucinations,
safe-to-eject checks, AI-first Markdown frontmatter, conservative voice ID,
cloud-sync traps, and appliance durability).

Success means enabling any recipient's coding agent to deliver a low-maintenance,
local-first voice-transcript setup matched to the owner's machine and routine,
turning daily voice recordings (originally DJI Mic 3 recordings on Windows, or
any approved microphone/drop-in source) into trustworthy, dated Markdown
transcripts structured primarily for **downstream AI access**.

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
- **Data integrity and explicit identity:** Preserve source audio untouched by
  default, avoid silent overwrites of existing transcripts or archives, and keep
  speaker identity enrollment explicit and user-confirmed rather than automatic
  or inferred.
- **Repository scope:** Public GitHub repository at
  `https://github.com/ZackHanson/eave-playbook` (`origin`). Documentation-only
  playbook repository; no application runtime or private data lives here.

## Run and verify

For documentation changes, run `python -m unittest discover -s tests -v` and
`git diff --check` (covering local Markdown links, playbook version discipline—
bump `Playbook version` in [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) whenever
changing instructions—playbook size guard, field-guide TOC/schema/issue-template
sync, private-leak checks, and whitespace). After verification, commit and push
changes to `origin/main` every time (per owner standing instruction).

## Current work

- **State (December 12, 2026):** Rebuilt the playbook into a lean two-tier
  architecture: [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) (`2026-12-12.1`, ~2,011
  words / ~13.6 KiB) for high-signal, low-ceremony owner-first setup and support,
  paired with [FIELD-GUIDE.md](FIELD-GUIDE.md) (~2,183 words / ~16.7 KiB) for
  opt-in battle-tested engineering recipes and gotchas. Combined the strongest UX
  patterns (inspect first, interactive choice cards with a clean no-extras
  baseline, genuine owner choices on local-vs-cloud and audio/recorder
  retention, existing-file triage, real everyday-AI verification, <120-word chat
  handoff, self-update check, and `setup-finding` community loop) with Eave's
  hard-won cross-platform audio, safe-eject, privacy, voice-ID, and durability
  recipes. Updated [README.md](README.md) and
  [tests/test_playbook.py](tests/test_playbook.py) to match.
- **Checks:** Verified `python -m unittest discover -s tests -v` (9/9 OK) and
  `git diff --check`, then committed and pushed to `origin/main`.
- **Next action:** Test-drive [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md) (`2026-12-12.1`)
  in a fresh empty project folder and refine based on real setup runs.
