<img src="assets/icon.svg" width="64" height="64" alt="">

# eave playbook

A clean-slate project carrying forward the goals, design philosophy, and lessons learned from `eave-bo`—with none of the prior code or material—as a jumping-off point for a fresh direction.

## Core Vision: Appliance-Like Reliability

The north star is software that behaves like a dependable appliance: **you plug in your microphones (or drop in recordings), and it handles the routine work with very little attention.**

- **Audience:** Zack—both for direct reading and for **future AI access** to a clean, trustworthy transcript archive.
- **Low-maintenance by design:** Aim for occasional planned maintenance while the software handles everyday hiccups on its own.
- **Automatic troubleshooting first:** Recover automatically from ordinary interruptions (restarts, disconnected devices, temporary file locks, unavailable sync folders) and call on the user only when a genuine decision or physical action is needed.
- **Simple, durable architecture:** Minimize fragile dependencies and outside services that can break or disappear. Keep setup reproducible, updates controlled and reversible, and machine recovery straightforward.

## Functional Goals

### 1. Frictionless, Safe Ingestion
- Support **automatic USB import** from explicitly approved microphone volumes (remembering volume identity even if drive letters change), alongside manual drop-in of individual audio files or nested recording folders.
- **Never modify or delete originals** on the recording device.
- Handle real-world DJI Mic 3 audio formats cleanly (including **32-bit float / IEEE float32 WAV** recordings).
- Wait for files to finish settling, verify copied bytes before treating a recording as ready, and prevent duplicate imports or duplicate transcriptions.
- Keep device importing **independent from transcription** so long processing jobs never delay microphone checks or hold up safe ejection.
- Show a **trustworthy, fresh "safe to eject" signal** only after a current, error-free scan with no disappearing files or connection changes; processing continues from local copies once safely unplugged.

### 2. Local-First Transcription & Provenance-Preserving Archives
- Run transcription, speaker diarization, and voice matching **locally**—no cloud speech inference, and no internet required for processing.
- Produce **one timestamped, speaker-labelled Markdown transcript per recording**, explicitly marked as unreviewed so important passages can be verified against retained local audio, and structured cleanly enough for both human reading and downstream AI workflows.
- Preserve recording identity and chronology:
  - Derive archive dates from original recording filename timestamps (in local timezone), never copy/upload times, with explicit **Unknown date** handling when timestamps are missing.
  - Preserve source filenames, content hashes, and clean handling of original/edited microphone file pairs as a single recording.
  - Retain processed local audio safely; keep failed inputs intact.
- **Avoid wasted or duplicate work:** Guard against competing background workers (single-instance safety) and recover cleanly from interrupted commits so completed transcription work is not repeated after a crash or shutdown.
- **Never silently overwrite** existing transcripts or archive copies. Deliberate regeneration of missing transcripts should require an explicit user control rather than happening as a side effect of ordinary retries.
- Decouple local completion from external archive handoff (such as a Google Drive desktop-sync folder):
  - Handing a file to a sync folder is not proof of cloud upload.
  - One blocked or conflicting archive file must stay queued for retry or review without stalling later transcripts.

### 3. Conservative, User-Controlled Voice Identification
- Support identifying recurring speakers locally via enrolled voice profiles, fed from either reviewed solo clips or a guided review of turns from real conversations.
- **Explicit human confirmation only:**
  - Names are supplied and confirmed by the user—never inferred from transcript text, never auto-learned, and never auto-promoted.
  - Skipped, uncertain, very short, silent, or overlapping speech never trains a profile.
  - Uncertain, short, competing, or unmatched speech always falls back conservatively to recording-scoped generic speaker labels.
- Keep voice-setup clips separate from the daily transcription inbox so setup audio is not accidentally processed into the main archive.
- Support resumable, incremental voice review with atomic, idempotent submissions so partial work is preserved and audio is never double-counted.
- Keep voice profiles and embeddings strictly local; only the chosen display names appear in completed transcripts.

### 4. Calm, Understandable Status & Controls
- Make current state obvious at a glance, clearly separating normal operation, automatic recovery, and real issues: running, pausing, paused, waiting/idle, **recovering automatically**, archive handoff waiting, or **needs attention**.
- Provide simple, direct entry points for everyday use (inbox, status, archive, and optional sign-in startup).
- Provide readable local timestamps, live per-stage progress (importing, loading models, reading audio, diarizing, matching voices, transcribing, saving, archiving), and compact recent activity—keeping raw technical logs tucked away unless needed.
- **Respect pause durably:** Pausing finishes in-flight work cleanly (including active copies and current recording) and stays paused across restarts and sign-ins until explicitly resumed.
- Surface **actionable attention messages** with suggested next steps for issues that actually need human help (corrupt audio, full disk, exhausted retries, archive transcript conflicts), while handling temporary issues quietly in the background.
- Keep alerts honest and self-cleaning: removing a problematic input clears its stale alert, and replacing/correcting an input automatically rechecks it once settled.

### 5. Controlled Recovery & Lifecycle
- Classify errors cleanly into:
  - **Transient failures** (temporary file locks, brief I/O or database busyness, unavailable sync folders): automatic retries with persistent backoff budgets that survive restarts, while other recordings keep moving forward.
  - **Persistent background/scan failures:** retry quietly in a recovering state first, then escalate to **needs attention** if the failure continues past a threshold (while still retrying).
  - **Permanent or conflict failures** (corrupt audio, full disk, transcript conflicts, exhausted retries): stop retrying automatically and surface a clear suggested action—never bypassing pause, overwriting conflicts, or triggering unintended regeneration.
- Keep installation, dependency pinning, updates, rollback, and full-machine recovery straightforward so moving or replacing hardware does not mean rebuilding everything by hand.

## Privacy & Operational Boundaries

- **Strictly private by default:** Recordings, transcripts, voice profiles/embeddings, review drafts, runtime state, downloaded models, credentials, and local configuration stay local and out of Git and cloud prompts.
- **Minimal external footprint:** Only completed Markdown transcripts leave the local workspace if and when handed to an approved archive destination.
- **Explicit opt-in:** No unapproved input devices, no unrequested cloud services, no silent destructive changes, and no automatic background changes to live system settings.

## Jumping-Off Point (From `eave-bo`)

This project starts with a blank slate—no legacy code, tests, scripts, or data—while carrying forward what was learned:

- **Validated direction:** Local transcription and diarization (including 32-bit float WAVs), opt-in verified USB import decoupled from inference, fresh eject-readiness signaling, durable pause/resume, per-file archive retry, persistent automatic transient-failure recovery with escalation and self-cleaning alerts, archive-conflict visibility, explicit voice-review enrollment, and calm status reporting.
- **Open areas & ideas ready to rethink from scratch:**
  - **Downstream AI use of the archive:** Designing transcripts and metadata with future AI workflows in mind—not just human reading.
  - **Hands-off operations & alerting:** Worker-crash supervision, self-service installation repair, and external notifications so you are notified only when attention is genuinely needed instead of having to check a status window.
  - **Faster speaker onboarding:** Own-voice setup, quicker enrollment flows, or a playable per-person voice sample library (previously discussed, not built).
  - **Real-world accuracy:** Evaluating and improving transcription/diarization under everyday microphone conditions (clothing noise, distant voices, overlapping speech, silence/hallucinations).
  - **Full lifecycle & portability:** Verified private-data backup, effortless reinstall on a new machine, and a clean tested update/rollback workflow.
  - **Fresh start:** Any new concept, workflow, or architecture to build next on top of these goals.

---

Agent instructions and current state: [AgentHandbook.md](AgentHandbook.md).
