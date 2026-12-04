<img src="assets/icon.svg" width="64" height="64" alt="">

# eave playbook

A clean-slate project carrying forward the goals, design philosophy, and lessons learned from `eave-bo`—with none of the prior code or material—as a jumping-off point for a fresh direction.

## Core Vision: Appliance-Like Reliability

The north star is software that behaves like a dependable appliance: **you plug in your microphones (or drop in recordings), and it handles the routine work with very little attention.**

- **Low-maintenance by design:** Aim for occasional planned maintenance while the software handles everyday hiccups on its own.
- **Automatic troubleshooting first:** Recover automatically from ordinary interruptions (restarts, disconnected devices, temporary file locks, unavailable sync folders) and call on the user only when a genuine decision or physical action is needed.
- **Simple, durable architecture:** Minimize fragile dependencies and outside services that can break or disappear. Keep setup reproducible, updates controlled and reversible, and machine recovery straightforward.

## Functional Goals

### 1. Frictionless, Safe Ingestion
- Support **automatic USB import** from explicitly approved microphone volumes (remembering volume identity even if drive letters change), alongside manual drop-in of individual audio files or nested recording folders.
- **Never modify or delete originals** on the recording device.
- Wait for files to finish settling, verify copied bytes before treating a recording as ready, and prevent duplicate imports or duplicate transcriptions.
- Keep device importing **independent from transcription** so long processing jobs never delay microphone checks or hold up safe ejection.
- Show a **trustworthy, fresh "safe to eject" signal** only after a current, error-free scan with no disappearing files or connection changes; processing continues from local copies once safely unplugged.

### 2. Local-First Transcription & Provenance-Preserving Archives
- Run transcription, speaker diarization, and voice matching **locally**—no cloud speech inference, and no internet required for processing.
- Produce **one timestamped, speaker-labelled Markdown transcript per recording**, explicitly marked as unreviewed so important passages can be verified against retained local audio.
- Preserve recording identity and chronology:
  - Derive archive dates from original recording filename timestamps (in local timezone), never copy/upload times, with explicit **Unknown date** handling when timestamps are missing.
  - Preserve source filenames, content hashes, and clean handling of original/edited microphone file pairs as a single recording.
  - Retain processed local audio safely; keep failed inputs intact.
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
- Make current state obvious at a glance: running, pausing, paused, waiting/idle, archive handoff waiting, or needs attention.
- Provide readable local timestamps, live per-stage progress (importing, loading models, reading audio, diarizing, matching voices, transcribing, saving, archiving), and compact recent activity—keeping raw technical logs tucked away unless needed.
- **Respect pause durably:** Pausing finishes in-flight work cleanly (including active copies and current recording) and stays paused across restarts and sign-ins until explicitly resumed.
- Surface actionable attention messages for issues that actually need human help (corrupt audio, full disk, archive conflicts), while handling temporary issues quietly in the background.

### 5. Controlled Recovery & Lifecycle
- Classify errors cleanly into transient failures (automatic retry with backoff, surviving restarts, without blocking other recordings) vs. problems needing user action.
- Keep installation, dependency pinning, updates, rollback, and full-machine recovery straightforward so moving or replacing hardware does not mean rebuilding everything by hand.

## Privacy & Operational Boundaries

- **Strictly private by default:** Recordings, transcripts, voice profiles/embeddings, review drafts, runtime state, downloaded models, credentials, and local configuration stay local and out of Git and cloud prompts.
- **Minimal external footprint:** Only completed Markdown transcripts leave the local workspace if and when handed to an approved archive destination.
- **Explicit opt-in:** No unapproved input devices, no unrequested cloud services, no silent destructive changes, and no automatic background changes to live system settings.

## Jumping-Off Point (From `eave-bo`)

This project starts with a blank slate—no legacy code, tests, scripts, or data—while carrying forward what was learned:

- **Validated direction:** Local transcription and diarization, opt-in verified USB import decoupled from inference, fresh eject-readiness signaling, durable pause/resume, per-file archive retry, automatic transient failure recovery, explicit voice-review enrollment, and calm status reporting.
- **Open areas & ideas ready to rethink from scratch:**
  - Faster, lower-friction speaker onboarding (e.g., own-voice setup, quicker enrollment flows, or a playable per-person voice sample library—previously discussed, not built).
  - Evaluating and improving accuracy under real-world daily recording conditions (clothing noise, distant voices, overlapping speech, silence/hallucinations).
  - Verified private-data backup, effortless reinstall on a new machine, and a clean tested update/rollback workflow.
  - Any new concept, workflow, or architecture to build next on top of these goals.

---

Agent instructions and current state: [AgentHandbook.md](AgentHandbook.md).
