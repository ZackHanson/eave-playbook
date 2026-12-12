# Eave Field Guide: Battle-Tested Recipes & Gotchas

Companion engineering reference for [AGENT-PLAYBOOK.md](AGENT-PLAYBOOK.md). Use only the sections relevant to the owner's choices and hardware — this is a cookbook of hard-won pitfalls and proven patterns, not a mandatory checklist.

## Contents

1. [Hardware, USB, and real-world audio traps](#1-hardware-usb-and-real-world-audio-traps)
2. [Local offline speech and voice stacks](#2-local-offline-speech-and-voice-stacks)
3. [AI-first Markdown transcript format and chronology](#3-ai-first-markdown-transcript-format-and-chronology)
4. [Decoupled external and cloud-sync handoff](#4-decoupled-external-and-cloud-sync-handoff)
5. [Conservative voice identification](#5-conservative-voice-identification)
6. [Appliance durability, calm UI, and host security](#6-appliance-durability-calm-ui-and-host-security)
7. [Backup, restore, updates, and problem reporting](#7-backup-restore-updates-and-problem-reporting)

---

## 1. Hardware, USB, and real-world audio traps

- **32-bit float (IEEE float32) WAVs:** Modern clip-on recorders (DJI Mic 3, Rode, Zoom) record 32-bit float WAVs that can exceed `0 dBFS` (`|sample| > 1.0`). Python's built-in `wave` module cannot decode them, and naive float-to-int16 conversion hard-clips loud speech. Decode with `soundfile` (`libsndfile`), PyAV, or FFmpeg, and peak-normalize peaks `> 1.0` cleanly before feeding ASR/VAD.
- **Paired recorder files vs. separate transmitters:**
  - *Redundant single-mic companions* sharing a stem/timestamp (e.g., `DJI_YYYYMMDD_HHMMSS_001.WAV` + `_safety`, `_orig`, `_edit`, or a float32+PCM pair): wait ~2–3 seconds for batch settle, group them as **one logical recording**, prefer the primary 32-bit float (or best non-clipped) track for transcription, and record companion filenames/hashes in provenance so you never transcribe the same recording twice.
  - *Distinct transmitter tracks* (e.g., `TX1` and `TX2` in a dual-mic kit): keep them distinct (or intentionally mixed/aligned) — never drop a transmitter as a "duplicate" or you lose a speaker.
- **Ignore OS & device junk silently:** Skip AppleDouble and OS metadata files (`._*`, `.DS_Store`, `Thumbs.db`, `desktop.ini`, `System Volume Information/`, `.Spotlight-V100/`, `.Trashes/`, `.fseventsd/`) and non-audio recorder system files without raising alerts.
- **Stable USB volume identity:** Identify approved drives by volume serial number, filesystem UUID, or hardware ID — not by drive letter (`E:\`) or mount path, which change between plug-ins. Ignore unapproved removable drives.
- **5-condition honest "safe to eject":** Run intake in a loop/worker decoupled from slow transcription. Show "safe to eject" only after a **fresh, complete scan** confirming:
  1. No uncopied eligible audio remains (every readable file is locally verified, in the skipped-existing/voice-setup skip set, or quarantined with an alert).
  2. Every copied file passed exact byte-length and SHA-256 verification on local disk.
  3. No file disappeared or changed size/mtime mid-scan (wait for file settle + unlock before copying).
  4. No read or I/O error occurred during the scan.
  5. The device stayed connected throughout the scan.
- **Global SHA-256 deduplication:** Deduplicate by content hash so recordings left on a mic across multiple plug-ins, re-dropped under another path, or retried after an interruption are never re-transcribed.
- **External archive mount guard:** If the archive lives on an external drive or network mount, require an existing initialized marker before scheduled/unattended runs so an unmounted drive fails cleanly instead of silently creating a brand-new empty archive on the mount point.

---

## 2. Local offline speech and voice stacks

- **Prefer ungated, pickle-free models:** Choose maintained runtimes and safe weight formats (`safetensors`, `ONNX`, `GGML/GGUF`) so reinstalls need no account tokens and never execute untrusted pickled code (`.pt`, `.ckpt`, `.pkl`, `.nemo`). Never enable `trust_remote_code`. If a gated model (e.g., `pyannote` hub) or legacy checkpoint is truly needed, explain the tradeoff and get owner approval first, store any download token in the OS credential store for one-time download only, and verify offline inference without it.
- **Strong cross-platform defaults:**
  - *Audio decode:* `soundfile` / PyAV / user-scoped static FFmpeg (no admin install needed).
  - *VAD:* Silero VAD (ONNX) or built-in engine VAD to strip long silence/rustle while mapping timestamps back to the original timeline.
  - *ASR:* `faster-whisper` (CTranslate2), `whisper.cpp`, or ONNX/GGUF Parakeet/Canary sized to host RAM/VRAM and spoken language(s).
  - *Diarization & embeddings (if enabled):* Ungated ONNX diarization + WeSpeaker / TitaNet ONNX via `sherpa-onnx` (or `pyannote-segmentation-3.0` + `nemo_en_titanet_small` when explicitly approved).
  - *Memory hygiene:* Sequential stage loading (unload ASR before loading diarizer/embedder) is often cleaner and safer than keeping every model resident in VRAM on everyday laptops.
- **4 fast synthetic checks before building the rest:** Generate realistic 2-voice speech **offline** (Windows SAPI `System.Speech`, macOS `say` with 2+ voices, or local `sherpa-onnx` Piper/VITS ONNX — not pure sine waves alone):
  1. **32-bit float WAV (>0 dBFS peaks):** decodes with zero errors and no clipping distortion.
  2. **15+ seconds of silence & room/rustle noise:** `0` words on pure silence, `<= 2` words on noise (eliminates classic Whisper `"Thank you for watching"` hallucinations).
  3. **Short 2-speaker clip with brief overlap:** key words accurate, `>= 2` speakers separated, timestamps aligned, and same-speaker embedding similarity > cross-speaker similarity (if voice ID enabled).
  4. **Steady-state speed (RTF) & memory:** measure full pipeline speed excluding cold load; aim for `RTF <= 1.0x` (or confirm an acceptable overnight/CPU tradeoff with the owner).
- **Verify offline mode without admin privileges:** Set offline flags (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `local_files_only`, telemetry off), then test speech processing under dead loopback proxies (`HTTP_PROXY`/`HTTPS_PROXY=http://127.0.0.1:9`) and/or a lightweight test-only socket guard rejecting non-loopback `connect`/`connect_ex`/`sendto`/`getaddrinfo` — proves zero outbound calls without disabling the user's Wi-Fi.

---

## 3. AI-first Markdown transcript format and chronology

Archived transcripts are primarily consumed by **downstream AI tools**; optimize for reliable parsing, accurate dates, and low token overhead while staying cleanly human-readable.

- **Original capture time (never copy time):** Parse capture date/time from the original filename (`YYYYMMDD_HHMMSS`, `YYYY-MM-DD_HH-MM-SS`, ISO-8601 stems) or embedded audio container metadata in the user's local timezone. Convert explicit-offset timestamps cleanly to local time while preserving UTC. If no capture timestamp exists (or only a date without time), file under `unknown-date/` (shown as `"Unknown date"` in UI, with `date_source: unknown` and null timestamps) — never fabricate a date from the import clock.
- **Deterministic layout:** One Markdown file per recording, e.g. `YYYY/MM/YYYY-MM-DD/YYYY-MM-DD_HHMMSS_<short_id>.md` (or `unknown-date/<short_id>.md`), where `<short_id>` is a collision-safe random ID prefix (e.g., `rec_9f4b2c8e`).
- **Clean YAML frontmatter & timestamped turns:** Emit frontmatter with a real YAML serializer (never string interpolation), always marking `status: unreviewed` and surfacing honest `quality_flags` so downstream AI knows when to tread carefully.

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

- **Optional archive index (only if requested):** If the owner opted into a master index for a large archive, keep an atomically updated, metadata-only `index.jsonl` (POSIX `/` relative paths) or `INDEX.md` at the archive root:

```json
{"recording_id":"rec_9f4b2c8e7a1d6035","status":"unreviewed","captured_at_local":"2026-12-08T09:14:22-06:00","date_source":"filename","duration_seconds":21.0,"speakers":["Alex","Speaker 2"],"quality_flags":["overlap_detected","partial_unmatched_speakers"],"path":"2026/12/2026-12-08/2026-12-08_091422_rec_9f4b2c8e.md"}
```

- **Atomic writes & no silent overwrites:** Write via temp-file + flush + atomic rename in the target folder. If a different file already exists at the target path, halt that write and flag a conflict rather than overwriting. Only regenerate missing or re-labeled transcripts on an explicit user action.
- **Word-aligned speaker splits (bonus):** When ASR produces word-level timestamps, align diarization at the word level so quick back-and-forth turns inside one ASR segment split cleanly.

---

## 4. Decoupled external and cloud-sync handoff

When the owner chooses to mirror finished transcripts into a second folder (Google Drive, OneDrive, Syncthing, NAS, or an AI-accessible folder):

- **Local completion first:** Commit the transcript locally first so an offline sync folder or disconnected drive never stalls ingestion or transcription.
- **Honest sync language:** Copying a file into a desktop-sync folder means `handed_off_to_sync_folder`, **not** `verified_in_cloud` — desktop sync clients upload asynchronously.
- **Per-file retry queue & conflict isolation:** Retry offline destinations with backoff while local processing keeps going. If a different file already exists at the destination path, hold **only** that single file (showing safe choices: keep destination, write side-by-side copy, or confirmed replace) while every other transcript keeps flowing.
- **Strict payload boundary:** Copy only finished Markdown transcripts (and the optional index if enabled) — never raw audio, voice profiles, review drafts, SQLite files, or logs.

---

## 5. Conservative voice identification

Prioritize **zero false attribution** over aggressive guessing:

- **Strict abstention rules:** Require an absolute similarity threshold, a clear margin over the second-best enrolled speaker (when `>= 2` profiles exist), and enough clean non-overlapping speech (`>= 3 s`). Whenever uncertain, short, noisy, or overlapping, fall back to recording-scoped generic labels (`Speaker 1`, `Speaker 2`) and record an explicit abstention reason (`below_threshold`, `ambiguous_margin`, `mixed_cluster`, `overlap_conflict`, `insufficient_speech`) in local diagnostics. Never assign the same enrolled name to two simultaneously overlapping speakers.
- **Separate enrollment intake:** Keep voice-setup clips outside the daily inbox, and store SHA-256 hashes of every setup clip (plus same-stem companions in its source folder) in a skip-set so daily USB/inbox scans never transcribe enrollment audio.
- **Frictionless onboarding & resumable review:**
  - Support quick own-voice onboarding from a short solo clip (via a native OS file picker or approved-mic browser so users never dig through hidden folders).
  - Support guided turn review on real recordings (surface recurring unnamed speakers with their cleanest solo clips; play locally -> assign to existing person, create new person, or skip).
  - Save review progress incrementally and key submissions by `(recording_id, segment_span_or_hash)` so retries or double-clicks never double-count samples.
  - Keep an optional local playable sample library per person so the owner can replay who a profile belongs to, remove a noisy sample, recompute the centroid, or `forget` a profile cleanly.

---

## 6. Appliance durability, calm UI, and host security

- **Stay out of cloud-synced folders for private data:** On Windows/macOS, `~/Desktop` and `~/Documents` are frequently redirected to OneDrive or iCloud. Syncing SQLite WAL files corrupts databases and leaks private audio/voiceprints. Place private state, DB, retained audio, models, logs, and local backups in non-synced OS-appropriate locations (e.g., `%LOCALAPPDATA%\Eave`, `~/Library/Application Support/Eave`, `~/.local/share/eave`, and `~/Eave*` after checking sync redirection) with user-only permissions (`0700`/`0600` on Unix; explicit user/SYSTEM/Administrators ACLs on Windows — never `Everyone`/`Users`; warn rather than fail on external FAT/exFAT backup drives).
- **Durability primitives:**
  - *SQLite in WAL mode* with explicit migrations.
  - *OS-backed single-instance lock* (`fcntl` on Unix, `msvcrt`/mutex on Windows) so competing launches never corrupt state.
  - *Per-stage checkpoints* so a crash or power loss after transcription resumes without repeating completed GPU/CPU work.
  - *Durable pause & independent stop reasons* (`user_paused`, `low_disk_space`, `model_unavailable`, `worker_crash_loop`) persisted on disk — pause survives reboots, and fixing disk space never clears a user pause.
- **Calm status & 3-tier recovery:** Keep everyday status immediately understandable (`running` with current stage, `pausing`/`paused`, `waiting / idle`, `recovering automatically`, `archive handoff waiting`, `needs attention`). Retry transient glitches (file locks, offline sync) quietly with backoff; escalate persistent background failures after a threshold while still retrying politely; halt retries on permanent/conflict errors with one clear next action. Auto-clear stale alerts when a bad drop-in file is removed or fixed.
- **Non-admin background startup & resource guards:** Use user-scoped OS startup (Windows Startup / `HKCU` Run launching a windowless supervisor wrapper via `pythonw.exe`, macOS LaunchAgent with `KeepAlive` on non-zero exit, Linux `systemd --user` or XDG autostart). Supervise worker crashes with a crash-loop circuit breaker, rotate logs, clean temp files, and pause intake cleanly before disk exhaustion (`low_disk_space`) without ever deleting user data.
- **Hardened local UI:** Prefer a native desktop/webview window with simple OS shortcuts (**Status**, **Archive**, and selected **Drop-in Inbox** / **Voice Review** — put Windows shortcuts in Start Menu, not OneDrive Desktop). If using a local web UI, bind strictly to `127.0.0.1`, check `Host`/`Origin`, require a local session cookie (never tokens in URLs), enforce CSRF on state changes, avoid third-party scripts/fonts, and render filenames/speaker names/errors as inert text (XSS-safe). Refuse symlink/junction/path-traversal escapes everywhere.

---

## 7. Backup, restore, updates, and problem reporting

- **Safe SQLite backups:** Back up SQLite using its consistent online backup API (`sqlite3.Connection.backup`), never by raw-copying an open database file alongside `-wal`/`-shm`. Include config, device approvals, voice profiles/samples, and `RUNBOOK.md`, and state clearly whether multi-gigabyte retained audio is covered or backed up separately.
- **Isolated restore check:** Verify backups by restoring into a temporary isolated directory (with live watching/handoff off), confirming DB integrity, voice profile loading, and zero references pointing back to the live state path.
- **Safe updates & uninstall:** Pause cleanly -> backup -> update/migrate -> smoke-test before resuming. Default uninstall stops and removes startup hooks and app binaries while keeping retained audio, transcripts, voice profiles, and backups intact.
- **Sanitized problem reporting:** When helping the owner report a playbook bug or share a `setup-finding` to `https://github.com/ZackHanson/eave-playbook/issues`, build the preview strictly from safe, allowlisted fields (never real audio, transcripts, speaker names, personal paths, device serials, secrets, DBs, or raw logs) and get owner approval before posting:

```text
Title: [Setup or usage] Brief description of the problem

Problem occurs during: setup / ongoing use
Component and revision: playbook version / custom implementation revision
Environment: broad OS/architecture, broad CPU/GPU/RAM class, relevant public software/codec/model versions
Expected behavior:
Actual behavior: fixed error category or safe description
Steps to reproduce: made-up/synthetic audio inputs only
Reproduced with synthetic data: yes / no / not tried
Workaround or repairs attempted:
```
