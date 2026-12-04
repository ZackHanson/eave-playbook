# Agent Handbook — eave playbook

Read the shared workflow handbook at
`C:/Users/zackw/Projects/agent-workflows/AgentHandbook.md` before substantive work.

## Purpose and success

A clean-slate successor project to `eave-bo`, owned by Zack. It carries forward
the full goals, product direction, reliability philosophy and privacy principles
established during `eave-bo`, with none of the prior code, configuration or
material. See [README.md](README.md) for the complete goals and jumping-off brief.

Success means turning daily voice recordings (originally DJI Mic 3 recordings on
Windows) into trustworthy, timestamped, speaker-labelled transcripts—useful both
for direct reading and for future AI access—with an appliance-like, low-maintenance
experience, while staying completely free to choose a fresh architecture, scope or
new product direction from day one.

## Boundaries

- **Fresh start only:** Do not copy source code, scripts, tests, configs, models
  or personal material from `eave-bo`. Do not alter `eave-bo`'s live watcher,
  recordings, runtime state or repository from this project.
- **Privacy and local-first defaults:** Keep recordings, transcripts, voice
  profiles/embeddings, review drafts, runtime state, downloaded models, credentials
  and local settings out of Git and hosted-model prompts. Default to local speech
  processing; do not introduce cloud speech inference, external sharing, new device
  access or unattended system hooks without explicit owner authorization.
- **Data integrity and explicit identity:** Preserve source audio untouched, avoid
  silent overwrites of existing transcripts or archives, and keep speaker identity
  enrollment explicit and user-confirmed rather than automatic or inferred.
- **Repository scope:** Currently a local Git repository only; no remote repository,
  backup policy or release target has been configured or authorized yet.

## Current work

- **State (December 4, 2026):** Project initialized cleanly in T3 Code with
  `AGENTS.md`, `AgentHandbook.md` and `README.md` capturing the goals, design
  principles, boundaries and jumping-off points from `eave-bo`. Zero code or
  material was carried over.
- **Checks:** Not applicable yet (documentation-only clean slate).
- **Next action:** Wait for Zack's new idea and direction to define the fresh
  architecture, scope and first concrete milestone.
