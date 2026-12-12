# Eave Field Guide: Optional Recipes & Gotchas

Optional engineering recipes for [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md). Pick only the sections that match what the owner chose and the hardware they use — none of these are mandatory rules.

## Contents

1. [Hardware, USB, and real-world audio traps](#1-hardware-usb-and-real-world-audio-traps)
2. [Transcription engines (local and cloud)](#2-transcription-engines-local-and-cloud)
3. [AI-first Markdown transcript format and chronology](#3-ai-first-markdown-transcript-format-and-chronology)
4. [Decoupled external and cloud-sync handoff](#4-decoupled-external-and-cloud-sync-handoff)
5. [Conservative voice identification](#5-conservative-voice-identification)
6. [Durability and everyday usability](#6-durability-and-everyday-usability)
7. [Backup, restore, updates, and playbook issue reporting](#7-backup-restore-updates-and-playbook-issue-reporting)

---

## 1. Hardware, USB, and real-world audio traps

Use these recipes when the owner uses a clip-on USB recorder (like DJI Mic 3, Rode, or Zoom) or handles raw field audio:

- **32-bit float (IEEE float32) WAVs:** Modern clip-on recorders write 32-bit float WAVs that can exceed `0 dBFS` (`|sample| > 1.0`). Python's built-in `wave` module cannot decode them, and naive float-to-int16 conversion hard-clips loud speech. Decode with `soundfile` (`libsndfile`), PyAV, or FFmpeg, and peak-normalize peaks `> 1.0` cleanly before feeding ASR/VAD.
- **Paired recorder files vs. separate transmitters:**
  - *Redundant single-mic companions* sharing a stem/timestamp (e.g., `DJI_YYYYMMDD_HHMMSS_001.WAV` + `_safety`, `_orig`, `_edit`, or a float32+PCM pair): wait ~2–3 seconds for batch settle, group them as **one logical recording**, prefer the primary 32-bit float (or best non-clipped) track for transcription, and record companion filenames/hashes in provenance so you never transcribe the same recording twice.
  - *Distinct transmitter tracks* (e.g., `TX1` and `TX2` in a dual-mic kit): keep them distinct (or intentionally mixed/aligned) — never drop a transmitter as a "duplicate" or you lose a speaker.
- **Ignore OS & device junk silently:** Skip AppleDouble and OS metadata files (`._*`, `.DS_Store`, `Thumbs.db`, `desktop.ini`, `System Volume Information/`, `.Spotlight-V100/`, `.Trashes/`, `.fseventsd/`) and non-audio recorder system files without raising alerts.
- **Stable USB volume identity:** Identify approved drives by volume serial number, filesystem UUID, or hardware ID rather than drive letter (`E:\`) or mount path, which change between plug-ins. Ignore unapproved removable drives.
- **Honest "safe to eject" check:** Keep file copying decoupled from slow transcription, and show "safe to eject" only after a **fresh, complete scan** confirming:
  1. No uncopied eligible audio remains (every readable file is locally verified, in the skipped-existing/voice-setup skip set, or quarantined with an alert).
  2. Every copied file passed byte-length and SHA-256 verification on local disk.
  3. No file disappeared or changed size/mtime mid-scan (wait for file settle + unlock before copying).
  4. No read or I/O error occurred during the scan.
  5. The device stayed connected throughout the scan.
- **Content-hash deduplication:** Deduplicate by SHA-256 content hash so recordings left on a mic across multiple plug-ins, re-dropped under another path, or retried after an interruption are never re-transcribed.
- **External archive mount guard:** If the archive lives on an external drive or network mount, check for an existing marker file before unattended runs so an unmounted drive fails cleanly instead of creating an empty archive on the mount point.

---

## 2. Transcription engines (local and cloud)

Pick whichever matches the owner's preference and hardware:

- **Cloud API options (fast, low-hardware):**
  - OpenAI transcription APIs, Deepgram, AssemblyAI, or similar hosted speech APIs are great when the owner wants quick setup, high accuracy, built-in diarization, and minimal disk/RAM usage.
  - Watch provider file-size limits (e.g., transcode or chunk long WAVs into FLAC/MP3/M4A cleanly while preserving timestamp offsets), handle transient rate limits/network errors with backoff, and keep API keys out of Git (e.g., local `.env` or environment variable).
- **Local offline options (free, runs on-device):**
  - *Audio decode:* `soundfile` / PyAV / user-scoped static FFmpeg (no admin install needed).
  - *VAD:* Silero VAD (ONNX) or built-in engine VAD to skip long silence/rustle while mapping timestamps back to the original timeline.
  - *ASR:* `faster-whisper` (CTranslate2), `whisper.cpp`, or ONNX/GGUF Parakeet/Canary sized to host RAM/VRAM and spoken language(s). Prefer ungated models (`safetensors`, `ONNX`, `GGML/GGUF`) so reinstalls need no account tokens.
  - *Diarization & embeddings (if enabled):* Ungated ONNX diarization + WeSpeaker / TitaNet ONNX via `sherpa-onnx` (or `pyannote` when the owner is fine setting up a Hugging Face token).
  - *Memory hygiene:* Sequential stage loading (unload ASR before loading diarizer/embedder) avoids out-of-memory crashes on everyday laptops.
- **Fast synthetic smoke checks before building the rest:** Generate a quick 2-voice sample clip (e.g., Windows SAPI `System.Speech`, macOS `say` with 2 voices, or local `sherpa-onnx` TTS):
  1. **32-bit float WAV (>0 dBFS peaks)** (if using a hardware recorder): decodes cleanly with no clipping distortion.
  2. **15+ seconds of silence & room noise:** `0` words on pure silence, `<= 2` words on noise (catches classic Whisper `"Thank you for watching"` hallucinations).
  3. **Short 2-speaker clip with brief overlap** (if diarization/voice ID enabled): key words accurate, `>= 2` speakers separated, timestamps aligned.
  4. **Steady-state speed (RTF) & memory:** Check that transcription speed feels practical on this machine (or confirm an acceptable CPU/cloud tradeoff with the owner).

---

## 3. AI-first Markdown transcript format and chronology

Archived transcripts are primarily read by **downstream AI tools**. Feel free to keep the frontmatter simpler if the owner chose a minimal setup; here is a proven pattern that balances clean parsing, accurate dates, and low token overhead:

- **Original capture time (never copy time):** Parse capture date/time from the original filename (`YYYYMMDD_HHMMSS`, `YYYY-MM-DD_HH-MM-SS`, ISO-8601 stems) or embedded audio container metadata in the user's local timezone. If no capture timestamp exists, file under `unknown-date/` (shown as `"Unknown date"`, with `date_source: unknown`) instead of fabricating a date from the import clock.
- **Deterministic layout:** One Markdown file per recording, e.g. `YYYY/MM/YYYY-MM-DD/YYYY-MM-DD_HHMMSS_<short_id>.md` (or `unknown-date/<short_id>.md`), where `<short_id>` is a collision-safe ID prefix (e.g., `rec_9f4b2c8e`).
- **Clean YAML frontmatter & timestamped turns:** Emit frontmatter with a real YAML serializer, mark `status: unreviewed`, and include helpful `quality_flags` when relevant so downstream AI knows where to be careful.

```markdown
---
schema_version: 1
recording_id: rec_9f4b2c8e7a1d6035
status: unreviewed
captured_at_local: "2026-12-08T09:14:22-06:00"
captured_at_utc: "2026-12-08T15:14:22Z"
date_source: filename
duration_seconds: 21.0
language: en
local_audio_ref: audio_9f4b2c8e7a1d6035
source_files: [{name: "DJI_20261208_091422_001.WAV", role: primary_float32, sha256: "a1b2c3..."}, {name: "DJI_20261208_091422_001_safety.WAV", role: paired_secondary, sha256: "d4e5f6..."}]
speakers: [{label: "Alex", identification: enrolled_confirmed, speaking_seconds: 12.0, profile_version: 3}, {label: "Speaker 2", identification: generic_unmatched, speaking_seconds: 8.0}]
pipeline: {asr: "faster-whisper/large-v3-turbo", diarizer: "sherpa-onnx/diar-v1", embedder: "wespeaker/resnet34", app: "0.1.0"}
quality_flags: [overlap_detected, partial_unmatched_speakers]
---
[00:00:02 - 00:00:11] Alex: Let's lock the quarterly timeline before noon.
[00:00:11 - 00:00:19] Speaker 2: Sounds good. I'll send the updated draft after lunch.
[00:00:18 - 00:00:21] Alex: [overlap] Perfect, thanks.
```

- **Optional archive index (only if requested):** If the owner opted into a master index for a large archive, keep an atomically updated `index.jsonl` (POSIX `/` relative paths) or `INDEX.md` at the archive root:

```json
{"recording_id":"rec_9f4b2c8e7a1d6035","status":"unreviewed","captured_at_local":"2026-12-08T09:14:22-06:00","date_source":"filename","duration_seconds":21.0,"speakers":["Alex","Speaker 2"],"quality_flags":["overlap_detected","partial_unmatched_speakers"],"path":"2026/12/2026-12-08/2026-12-08_091422_rec_9f4b2c8e.md"}
```

- **Atomic writes & no silent overwrites:** Write via temp-file + flush + atomic rename in the target folder. If a different file already exists at the target path, flag a conflict rather than overwriting.
- **Word-aligned speaker splits (optional):** When ASR produces word-level timestamps, align diarization at the word level so quick back-and-forth turns inside one ASR segment split cleanly.

---

## 4. Decoupled external and cloud-sync handoff

Use these tips when the owner mirrors finished transcripts into a second folder (Google Drive, OneDrive, Syncthing, NAS, or an AI-accessible folder):

- **Local completion first:** Finish writing the transcript locally first so an offline sync folder or disconnected drive never stalls ingestion or transcription.
- **Honest sync language:** Copying a file into a desktop-sync folder means `handed_off_to_sync_folder`, not `verified_in_cloud` — desktop sync clients upload asynchronously.
- **Per-file retry queue & conflict isolation:** Retry offline destinations with backoff while local processing keeps going. If a different file already exists at the destination path, hold only that file (offering safe choices: keep destination, write side-by-side copy, or replace) while other transcripts keep flowing.
- **Keep sync folders clean:** Mirror only finished Markdown transcripts (and the optional index if enabled) — leave SQLite files, temp files, and bulky raw audio out of desktop sync folders unless the owner explicitly wants them synced.

---

## 5. Conservative voice identification

Use this recipe only when the owner asked for familiar-voice recognition. Prioritize **zero false attribution** over aggressive guessing:

- **Clear abstention rules:** Require an absolute similarity threshold, a margin over the second-best enrolled speaker (when `>= 2` profiles exist), and enough clean non-overlapping speech (`>= 3 s`). Whenever uncertain, short, noisy, or overlapping, fall back to recording-scoped generic labels (`Speaker 1`, `Speaker 2`) and never assign the same enrolled name to two simultaneously overlapping speakers.
- **Separate enrollment intake:** Keep voice-setup clips outside the daily inbox, and store hashes of setup clips (plus same-stem companions) in a skip-set so daily scans never transcribe enrollment audio.
- **Frictionless onboarding & resumable review:**
  - Support quick own-voice onboarding from a short solo clip (via a native OS file picker or simple browser/prompt).
  - Support guided review on real recordings (surface recurring unnamed speakers with their cleanest solo clips; play -> assign to existing person, create new person, or skip).
  - Save review progress incrementally and key submissions by `(recording_id, segment_span_or_hash)` so retries never double-count samples.
  - Keep an optional playable sample per person so the owner can replay who a profile belongs to, remove a noisy sample, recompute the centroid, or forget a profile cleanly.

---

## 6. Durability and everyday usability

Use the pieces here that match whether the owner chose an always-on background setup or a simpler on-demand tool:

- **Keep SQLite out of cloud-synced folders:** On Windows/macOS, `~/Desktop` and `~/Documents` are often redirected to OneDrive or iCloud. Syncing live SQLite WAL files can corrupt databases. Put runtime state, databases, models, and logs in normal local app folders (e.g., `%LOCALAPPDATA%\Eave`, `~/Library/Application Support/Eave`, `~/.local/share/eave`) while letting finished Markdown transcripts go wherever the owner's AI reads them.
- **Helpful durability primitives (for background/automated setups):**
  - *SQLite in WAL mode* with explicit migrations.
  - *Single-instance lock* (`fcntl` on Unix, `msvcrt`/mutex on Windows) so overlapping runs don't collide.
  - *Per-stage checkpoints* so a crash or reboot after transcription resumes without repeating completed work.
  - *Durable pause* persisted on disk so a pause survives restarts/reboots and isn't cleared by automatic recovery.
- **Calm status & practical recovery:** Keep status plain and readable (`running`, `paused`, `waiting / idle`, `retrying`, `needs attention`). Retry transient glitches (locked files, offline destination, brief API hiccups) quietly with backoff; surface one clear next action only when human help is genuinely needed.
- **Non-admin background startup & disk guard:** Use user-scoped startup when always-on mode is chosen (Windows Startup / `HKCU` Run with `pythonw.exe`, macOS LaunchAgent, Linux `systemd --user` or XDG autostart). Rotate logs, clean temp files, and pause intake cleanly if disk space runs low without ever deleting user data.
- **Simple everyday controls:** Give the owner an easy way to check status or open their transcript folder (a small desktop/webview window, tray icon, Start Menu shortcut, or simple CLI command — whatever fits their setup best).

---

## 7. Backup, restore, updates, and playbook issue reporting

- **Safe SQLite backups (if using SQLite):** Back up SQLite using its online backup API (`sqlite3.Connection.backup`), not by raw-copying an open database alongside `-wal`/`-shm`. Include config, device approvals, voice profiles, and `RUNBOOK.md`, and note whether retained audio is backed up separately.
- **Quick restore check:** If setting up backups, test restoring into a temporary folder to confirm the database and settings load cleanly.
- **Safe updates & uninstall:** Pause -> back up -> update -> smoke-test before resuming. Default uninstall should remove startup hooks and app files while leaving retained audio, transcripts, voice profiles, and backups untouched.
- **Playbook issue template:** When reporting a playbook problem or improvement back to `https://github.com/ZackHanson/eave-playbook/issues`, use these fields (matching `.github/ISSUE_TEMPLATE/problem_report.md`), leave out API keys/secrets and personal recordings/transcripts, and get a quick OK from the owner before submitting:

```text
Title: [Playbook] Brief description of what broke or was unclear

Playbook version: e.g. 2026-12-12.2
Playbook section or step: which section or instruction caused trouble
What went wrong: what happened vs. what the playbook expected
Environment: OS, hardware/recorder, transcription tool/model
Workaround used: how you got past it (if you did)
Suggested playbook improvement: what should change in AGENT-PLAYBOOK.md or FIELD-GUIDE.md
```
