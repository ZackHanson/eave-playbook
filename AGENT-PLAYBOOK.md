# Build and install the user's Eave voice-transcript appliance

**Playbook version: 2026-12-08.15**

> **If reading from a URL:** Download this raw file to a temporary local file (outside any Git repo
> or synced folder) and read it in full without summarizing so nothing is truncated.

Set up Eave on a fresh computer (assume no runtime, package manager,
codecs, models, or deps—missing software is setup work). Deliver a local-first voice-transcript
appliance: plug in an approved mic or drop audio into a folder, and Eave copies/verifies audio
untouched, runs transcription, diarization, and optional voice matching **strictly offline**, and
writes timestamped, speaker-labelled Markdown transcripts for **downstream AI access**.

**Honest limitations:** Local models can mishear, hallucinate on noise, or confuse voices; sync
folders do not prove cloud backup. Keep features off when controls/verification are missing, mark
transcripts `status: unreviewed`, and explain caveats before activation.

## How to work with the user

1. **Keep the user in charge of big-picture decisions.** Let them choose arrival, destinations,
   speaker names, day-to-day running, live activation, and tradeoffs (speed-vs-accuracy, disk, gated
   tokens, OS permissions). Use plain language with defaults; never silently change choices or
   enable live USB, handoff, startup, or alerts.
2. **Do not bother the user with technical details.** Own stack, packages, decoders, models,
   quantization, VAD, schemas, retries, disk margins, and tests. Never quiz on trivia or dump
   terminal output, stack traces, hashes, or logs into chat. Ask initial questions in one short
   message; surface technical details only when user-visible or approval-gated.
3. **Hold the user's hand and keep them in the loop.** Share a brief overview before building and
   warm stage updates (flag multi-minute downloads/tests and idle waits); assume no tech
   background. Walk manual steps/OS prompts **one small step at a time** (why, action, expected
   result, wait while doing independent work). Reassure them mic files stay untouched, nothing goes
   live unapproved, and pause works anytime.

**Role separation:** **You** inspect the host, build Eave, and test on synthetic audio only—never
put real audio, transcripts, voice prints, or speaker names in prompts, tool outputs, screenshots,
or chat; keep expanded OS usernames out of chat, logs, alerts, external archives, and reports. **The
user** approves hardware, enters secrets, enrolls voices, and checks real transcripts locally.

## Non-negotiable rules

- **Strictly offline speech:** After weights install, decode, VAD, ASR, diarization, and voice
  matching make **zero outbound calls**. Zero cloud fallback; disable telemetry, analytics, crash
  uploads, and runtime lookups.
- **Strict local-only boundary:** Raw/retained audio, failed inputs, temp WAVs, voice profiles/
  embeddings, setup clips, samples, review drafts, DBs/WALs, device IDs, local paths, credentials,
  logs, backups **never leave the machine**. Only completed Markdown transcripts (and optional
  `index.jsonl`) may copy to an approved external folder.
- **Content-free diagnostics:** `eave status`, logs, `setup-state.json`, and alerts use fixed
  categories, counts, and opaque IDs—never transcript text, speaker names, sensitive filenames, raw
  configs, or credentials (UI conflict cards/Voice Review render filenames/labels as inert text).
- **Non-admin runtime, OS security intact:** Run non-admin via user-scoped installs/isolated deps;
  elevate only a required installer step with approval. Never disable AV, firewall, TLS/signature
  checks, OS protections, updates, or execution policy, loosen perms, add broad exclusions, or open
  LAN listeners/tunnels.
- **Supply-chain & loader safety:** Pin official deps/models, verifying upstream signatures/
  checksums where published and local manifest SHA-256 hashes; download/inspect scripts before
  running (never pipe URLs to a shell). Treat metadata, filenames, transcripts, model outputs, and
  errors as untrusted. Prefer `safetensors`, `ONNX`, `GGML/GGUF`; never enable `trust_remote_code`
  or untrusted pickle weights (`.pt`/`.ckpt`/`.pkl`/`.nemo`; if unavoidable, inspect pinned
  revision and get approval first).
- **Safe paths & non-synced storage:** Keep project, local archive, drop-in inbox, voice-setup
  intake, private state, retained audio, temp, DB/WAL, voice profiles, models, logs, and backups
  **outside *existing* Git repos and cloud sync**—never in OneDrive/iCloud `Desktop`/`Documents`.
  Enforce user-only permissions (POSIX `0700`/`0600`; Windows ACLs: `/inheritance:r`, current-user
  SID + `*S-1-5-18`/`*S-1-5-32-544`, never `Users`/`Everyone` or `os.chmod`; warn-not-fail in
  startup/`eave doctor` on approved external FAT/exFAT drives lacking ACLs—recommend NTFS/APFS/ext4
  for private audio and backups), validate resolved paths at startup, and refuse symlink/junction/
  traversal escapes and unsafe extraction before writing/deleting.
- **OS credential store for secrets:** Store optional secrets (gated token, alert link/token) only
  in Windows Credential Manager/DPAPI, macOS Keychain, or Linux Secret Service with opaque config
  refs—never in configs, CLI args, scheduled tasks, chat, or logs.
- **Hardened local UI:** Prefer native desktop/webview for one-click shortcuts. For a browser UI,
  bind `127.0.0.1`, enforce exact `Host`/`Origin` allowlist, auth via one-time code/PIN (shown in a
  small local launcher window, stored in `HttpOnly; SameSite=Strict` cookie—never URL tokens, raw
  terminals, or `file://` bounces), CSRF on state changes, no wildcard CORS/third-party assets, and
  inert-text XSS-safe rendering. Apply equivalent webview isolation.
- **Read-only devices, no silent overwrites, explicit identity, non-destructive defaults:** Never
  write, rename, move, delete, or add markers on mic/USB volumes. Never silently overwrite
  transcripts or archive copies; regenerate only on explicit command. Speaker names come solely
  from user confirmation (never inferred from transcript text like `"Hi Sarah"`, never auto-
  learned/auto-promoted). Corrupt files stay intact; low-disk pauses never delete data; `repair`,
  updates, rollbacks, and default `uninstall` keep audio, transcripts, profiles, state, backups.

### Profiles, `setup-state.json`, optional scopes, and honest verification
- **Three profiles:** (1) **Build/synthetic** (synthetic audio, isolated temp roots/devices);
  (2) **Shadow/dry-run** (config/folder check, no live writes/handoff/alerts); (3) **Live (section 7
  only)** (live USB/handoff/startup/alerts). Keep live off until section 7.
- **One state file (`setup-state.json`):** Content-free local JSON in the standard OS state root
  (use portable `~`/`%LOCALAPPDATA%`/`$XDG_DATA_HOME` paths; never echo expanded paths to chat/
  logs/reports): `playbook_version`, `project_root`, `state_root`, `paths` (relocated `models/`/
  `audio/`/`archive/`/`inbox/`/`backups/`), `completed_stages` (`1..7`), `user_decisions`,
  `installed_versions` (OS/hardware, runtime, codecs, models/revisions/quantization, app),
  `features` (`passed`, `blocked` + dependency, `not_selected`), `active_scope` (section 7).
- **Honest verification & resume:** Mocks test faults only—never real models; installed codecs and
  ASR/diarization/embedding models must run on synthetic audio. Unverified hardware/user checks
  stay `blocked`. Update `setup-state.json` and checkpoint per stage so fresh sessions resume at the
  first incomplete stage. Preserve work, audio, transcripts, profiles, and pauses; inventory
  nonempty folders lacking `setup-state.json`.
- **Optional scopes:** Build USB (section 3), handoff (section 5), voice ID (section 5), and remote
  alerts (section 6) only if selected; mark omitted `not_selected` and disabled. Inspect supplied
  source before extending (section 2).

---

## 1. Inspect the host and ask big-picture questions

**Step 0 (resume):** Check the OS state root (`%LOCALAPPDATA%\Eave`, `~/Library/Application
Support/Eave`, `$XDG_DATA_HOME/eave` or `~/.local/share/eave`) and `~/Eave*` folders for
`setup-state.json` or an interrupted run; if found, resume at the first incomplete stage in
`completed_stages` (checking `features` for partial stage 7 progress) without re-asking choices.

Inspect host (read-only): OS/arch, CPU/GPU, RAM/VRAM, free disk, runtimes/codecs, power/sleep,
permissions, OneDrive/iCloud `Desktop`/`Documents` redirection. Keep hostnames, usernames, serials,
and dumps out of chat.

Ask **only these questions** in one short message with defaults (if <25 GB free, note ~3–10 GB disk
needs and offer another drive—default: main drive if >=10 GB free, else ask which; show plain
names/`~`, never expanded usernames; never ask for real audio, transcripts, names, or secrets in
chat):

| Decision | Plain-language question & recommended default |
| --- | --- |
| How recordings arrive | Auto-import from approved USB mics (like DJI Mic 3), drop-in folder, or both? *(Default: both.)* |
| Languages & volume | Main spoken language(s) and rough daily length? *(Default: English, ~30–60 min/day.)* |
| Where transcripts go | Local `Eave-Transcripts` (for AI tools), plus optional copy to a second folder (Google Drive, OneDrive, AI folder)? *(Default: local `Eave-Transcripts` only.)* |
| Speaker names | Recognize enrolled voices *(default: yes, quick setup at end)* or generic (`Speaker 1`, `Speaker 2`)? |
| Auto-start & alerts | Start at sign-in and show quiet alerts on `needs attention` (local, or remote alerts too)? *(Default: auto-start on; local notifications only.)* |
| Settings & voice backups | Where to save **settings & voice-profile backups** (never cloud sync; raw audio stays local)? *(Default: `~/Eave-Backups`; external drive supported.)* |

**Storage path guard:** Keep project, local archive, drop-in inbox, voice-setup intake, private
state, and backups outside synced folders (OneDrive/iCloud `Desktop`/`Documents`) and existing Git
repos. From any CWD, create `~/Eave`, `~/Eave-Transcripts`, `~/Eave-Inbox` (if drop-in selected),
`~/Eave-Backups` (or chosen backup drive), and the OS state root (voice-setup intake, DB, audio,
profiles, models, logs, `setup-state.json`). If heavy data (`models/`, `audio/`, `archive/`,
`inbox/`, `backups/`) moves to another drive, keep `setup-state.json` in the OS state root for Step
0. Share an overview and save `setup-state.json`.

**Done when:** `setup-state.json` records host facts, choices/blockers, verified non-synced paths,
optional scopes, and `completed_stages: [1]`.

## 2. Bootstrap the stack and prove the vertical slice

Create (or extend) the standalone project folder on a maintained stack (e.g., Python + SQLite +
native desktop/webview or hardened loopback UI) with pinned isolated deps and clean modules:
`ingest`, `audio`, `speech`, `voices`, `archive`, `store`, `worker`, `ui`, `setup`.

### Bootstrap prerequisites and default stack
1. **Install in order:** Bootstrap runtime (wheel-supported Python 3.11/3.12), venv, pinned deps,
   codecs (wheel-bundled `soundfile`/PyAV/`imageio-ffmpeg` or user static FFmpeg—no `sudo`—for
   32-bit float WAV), and acceleration libs from official sources; verify versions/absolute paths in
   a **fresh process**.
2. **Pick one strong, ungated, pickle-free stack:** Match host (GPU/CPU, RAM/VRAM) and language(s):
   32-bit float decoder + VAD + local ASR (`faster-whisper`/`whisper.cpp`, or ONNX/GGUF Parakeet/
   Canary) + ungated ONNX diarization & embeddings (`sherpa-onnx` ONNX segmentation + ONNX
   WeSpeaker; avoid `.pt`/`.ckpt`/`.pkl`/`.nemo` unless approved). Sequential load is fine; use
   gated models (`pyannote` hub) only with approval (token in OS credential store for download;
   verify offline without it). Warn before large downloads, cache non-synced, lock config.
3. **Verify on 4 offline synthetic checks (swap only on misses):** Generate 2-voice spoken WAVs
   **offline** in the primary language (if available; else note caveat) via OS TTS (Windows SAPI
   `System.Speech`, macOS `say` with >=2 voices) or user ONNX TTS (`sherpa-onnx` VITS/Piper ONNX
   voices reusing the wheel—downloaded once, never `sudo`, sine waves alone, or web samples):
   - **32-bit float WAV (>0 dBFS / >1.0 peaks):** zero decode errors; peaks `>1.0` preserved on
     decode and gain-normalized (not clipped) before ASR.
   - **>=15 s silence & room/rustle noise:** `0` words on pure silence, `<=2` words on noise.
   - **Short 2-speaker clip (brief overlap):** key phrases recovered, `>=2` speakers separated,
     accurate timestamps, same-speaker > cross-speaker embedding similarity (if voice ID enabled).
   - **End-to-end steady-state RTF & memory:** full-pipeline speed (decode+VAD+ASR+diarization,
     plus embeddings if enabled, excluding cold load); target `RTF <= 1.0x` (or agreed CPU
     tradeoff) with headroom.
   Tune/swap only on misses; consult user only on a real speed-vs-accuracy tradeoff.

### Vertical slice and non-admin offline egress
Run one synthetic 32-bit float WAV end-to-end: drop-in -> decode -> offline ASR + diarization ->
atomic Markdown. Verify zero outbound calls **non-admin without disabling host networking** via:
(1) offline flags (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `local_files_only`, telemetry off),
(2) dead loopback proxies in both cases (`HTTP_PROXY`/`HTTPS_PROXY`/`http_proxy`/`https_proxy=http://127.0.0.1:9`,
`NO_PROXY`/`no_proxy=`) scoped to speech pipeline/worker (or UI test clients bypass env proxies),
and (3) an in-process socket guard allowing `AF_UNIX` IPC, loopback (`127.0.0.1`/`::1`), and
loopback-literal `getaddrinfo` while failing on non-loopback `socket.connect`, `socket.connect_ex`,
UDP `sendto`, or `socket.getaddrinfo` (DNS).

**Done when:** fresh-process prereqs/weights, 4-check TTS, 32-bit float vertical slice, and
non-admin offline egress pass; stage `2` recorded.

## 3. Build private storage, safe ingestion, and eject readiness

- **Private storage & durability:** Keep user-visible **local archive** and **drop-in inbox** at
  their section 1 folders (outside sync/Git). Under the hidden non-synced **private state root**
  (with test-only path override), create distinct stores: transactional DB (SQLite WAL +
  migrations), retained audio (never auto-deleted; governed by `low_disk_space`), size-bounded
  quarantine/temp/logs, voice-setup & profile store, and `setup-state.json`.

Enforce three durability primitives:
- **Single-instance lock:** OS exclusive lock + heartbeat preventing concurrent corruption.
- **Durable checkpoints:** Atomic transitions with content hashes + model versions so crashes after
  ASR never redo finished work.
- **Durable pause & independent stop reasons:** Persist pause and stop reasons independently
  (`user_paused`, `low_disk_space`, `model_unavailable`, `worker_crash_loop`, `config_invalid`);
  clearing one never clears another and user pause survives restarts/reboots.

### Decoupled safe ingestion
Run ingestion decoupled from speech processing so transcription never delays mic detection, copying,
or eject updates:
- **Approved USB (if selected; else `not_selected`):** Key approvals by stable volume ID (serial,
  UUID, hardware ID) across mount changes; ignore unapproved drives; open read-only. Never show
  "safe to eject" from stale timestamps or mid-copy; require a **fresh complete scan** confirming:
  (1) no new/unprocessed audio remains (every readable file is verified locally, skipped via voice-
  setup skip set, or permanently quarantined/recorded with alert), (2) every copied file passed
  byte-length + SHA-256 locally, (3) no file disappeared/changed mid-scan, (4) no active read/I/O
  error, and (5) uninterrupted connection. Else show importing/verifying/waiting or retry/
  attention. After unplug, transcription finishes locally.
- **Drop-in inbox:** Accept files/nested folders (separate from voice-setup), refusing symlink/
  junction escapes outside inbox root.
- **Settle, atomic copy, 32-bit float, paired files & dedup:** Wait for stable size/mtime + unlock
  (plus `~2–3 s` batch-settle before grouping); stage-copy and verify byte count + SHA-256 before
  commit; support PCM WAV, **32-bit float WAV**, and configured formats; group redundant single-mic
  companions sharing a stem/timestamp (`DJI_<YYYYMMDD>_<HHMMSS>_<seq>.WAV` + `_safety`, `_orig`,
  `_edit`, or float32+PCM pair) *before* checking the voice-setup skip set (skip group if any member
  matches), **preferring primary 32-bit float** (else best non-clipped track) and recording
  companion names, roles, and SHA-256s (keep distinct `TX1`/`TX2` tracks separate—never drop a
  speaker); deduplicate globally by SHA-256 (including paired companions; DB provenance only, never
  rewriting transcripts); ignore OS/AppleDouble metadata (`._*`, `.DS_Store`, `Thumbs.db`,
  `desktop.ini`, `System Volume Information/`, `.Spotlight-V100/`, `.Trashes/`, `.fseventsd/`) and
  non-audio USB system files; leave corrupt/zero-byte/truncated audio (and unsupported `Eave-Inbox`
  drops) untouched in place (bounded quarantine copy or metadata record) with an alert while others
  proceed.

**Done when:** durability & ingestion tests (lock, checkpoints, pause, mount change, read-only USB,
5-condition eject + disconnect/disappearing file, 32-bit float, paired + settle, global dedup,
symlink refusal) pass; stage `3` recorded.

## 4. Build the offline speech pipeline and AI-first archive

### Checkpointed offline pipeline
Run verified audio through six checkpointed stages: (1) **Probe & decode** (integrity, 32-bit float
>0 dBFS without clipping); (2) **VAD & noise filtering** (suppress hallucinations, keep timeline
timestamps); (3) **Local ASR** (segment/word timestamps; persist raw checkpoint); (4) **Diarization
& alignment** (single, multi-speaker, short overlaps); (5) **Conservative voice matching** (section
5 if enabled, else `Speaker 1`, `Speaker 2`); (6) **Atomic transcript write** + `index.jsonl`.

### Chronology, provenance, and AI-first Markdown format
Optimize transcripts for **AI parsing/citation**—deterministic, typed, concise:
- **Filename chronology:** Parse capture date/time from original filenames (`YYYYMMDD_HHMMSS`,
  `YYYY-MM-DD_HH-MM-SS`, `YYYYMMDD-HHMMSS`, or ISO-8601 stems like `2026-12-08T15-14-22Z`,
  `20261208T151422Z`, or colon ISO on macOS/Linux) in local TZ—never copy/import/upload time.
  Convert explicit-offset stems to `captured_at_local`, keeping `captured_at_utc`. Emit **ISO-8601
  with explicit offsets** (`2026-12-08T09:14:22-06:00`). Missing, unparseable, or date-only
  filenames go to `unknown-date/` (UI `"Unknown date"`, `date_source: unknown`, null timestamps).
- **Layout & YAML frontmatter:** Emit via strict YAML serializer (never string templating). Use
  random `recording_id` (`rec_` + 16–24 random lowercase hex/alnum, not timestamp-prefixed ULID) so
  `<short_id>` = first 12 chars (`rec_9f4b2c8e`, >=32 random bits—no `TX1`/`TX2` or `unknown-date/`
  collisions). Path uses `captured_at_local`:
  `YYYY/MM/YYYY-MM-DD/YYYY-MM-DD_HHMMSS_<short_id>.md` (or `unknown-date/<short_id>.md`). Fields:
  `status: unreviewed` (stays `unreviewed`), opaque `local_audio_ref`, basename-only
  `source_files[].name` + `role` (`primary_float32` | `primary_audio` | `paired_secondary`),
  `speakers[]` (`identification`: `enrolled_confirmed` | `generic_unmatched`, or `user_assigned`
  via `--apply-review`; omit `profile_version` unless `enrolled_confirmed`; zero-speech emits
  `speakers: []`, `language: unknown`), `language` (ISO-639-1 or `unknown`), `pipeline.embedder`
  (voice-ID embedder; `null` if `not_selected`), `quality_flags` (`overlap_detected`,
  `low_speech_ratio`, `long_silence_trimmed`, plus `partial_unmatched_speakers` when voice ID is
  enabled and any speaker is `generic_unmatched`). Turns: `[HH:MM:SS - HH:MM:SS] Speaker: ...` (inline `[overlap]`/`[unintelligible]`,
  standalone `[HH:MM:SS - HH:MM:SS] [silence trimmed]`, zero filler).

Canonical example:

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

Atomically update metadata-only `index.jsonl` at archive root (POSIX `/` paths; replace
`recording_id` on regeneration):

```json
{"recording_id":"rec_9f4b2c8e7a1d6035","status":"unreviewed","captured_at_local":"2026-12-08T09:14:22-06:00","date_source":"filename","duration_seconds":21.0,"speakers":["Alex","Speaker 2"],"quality_flags":["overlap_detected","partial_unmatched_speakers"],"path":"2026/12/2026-12-08/2026-12-08_091422_rec_9f4b2c8e.md"}
```

Write via temp-file + flush + atomic rename in target folder; halt/alert if a different file exists
at target path. `eave regenerate <recording-id>` regenerates missing transcripts only (verifying
audio hash, never overwriting). `eave regenerate <recording-id> --apply-review` (or confirmed
**"Apply to this transcript"** in Voice Review) applies Voice Review turn assignments as
`user_assigned`, recomputing `speakers[]` (preferring `enrolled_confirmed` + `profile_version` if
mixed) and `quality_flags`, replacing only if SHA-256 matches Eave's last written copy (else
conflict), and re-queuing external handoff (section 5A).

**Done when:** YAML transcripts, POSIX `index.jsonl`, chronology + `Unknown date`, `status:
unreviewed`, conflict refusal, and crash-after-ASR resume pass; stage `4` recorded.

## 5. Add optional scopes: external archive handoff and conservative voice ID

*(Keep unselected scopes disabled and `not_selected` in `setup-state.json`.)*

### A. Decoupled external archive handoff
Decouple local completion from external folders (Google Drive, OneDrive, Syncthing, NAS, AI folder):
commit locally first; record sync copies as `handed_off_to_sync_folder` (**never**
`verified_in_cloud`); queue offline targets per-file in `archive handoff waiting` with backoff while
local work continues; never overwrite a different transcript—isolate **only** that file with hashes/
timestamps and choices (keep destination, side-by-side copy, confirmed replace) while others proceed
(`--apply-review` replaces only when matching Eave's last handed-off SHA-256, else conflict);
external `index.jsonl` includes only handed-off transcripts (update `path` on side-by-side copies;
`keep destination` keeps existing entry/omits uncopied transcript), tracks last-written SHA-256, and
updates atomically when matching (if externally modified, isolate with keep/confirmed rebuild
choices); copy only transcripts and `index.jsonl`.

### B. Conservative, user-controlled voice identification
Prioritize **zero false attribution**:
- **Explicit confirmation & clean inputs:** Never infer names from transcript text (`"Hi Sarah"`),
  auto-learn, or auto-promote clusters. Reject skipped, uncertain, short (<3 s clean speech),
  silent/low-SNR, or overlapping segments.
- **Conservative matching & abstention:** Require absolute similarity threshold, plus margin over
  second-best speaker when `>=2` profiles exist, plus `>=3 s` clean speech; else `Speaker 1`,
  `Speaker 2`.
- **Separate intake & local store:** Keep voice-setup clips outside daily inbox and store SHA-256
  hashes of each clip plus any same-stem paired companions in its source folder so daily USB/inbox
  ingestion skips them (never transcribed); keep profiles, embeddings, drafts, samples local-only.
- **Onboarding, review & sample library:** For own-voice onboarding, prefer a short solo clip on
  the user's mic via an **"Add solo clip"** picker in Voice Review using a native OS file dialog or
  approved-mic browser (not `<input type="file">` alone, so same-stem companions hash cleanly and
  users never browse hidden folders; optional capture). Support solo clips, guided turn review
  (play turns -> assign existing, create person, skip), and per-sample embeddings with a
  **user-optional playable clip library** (remove bad samples/recompute centroid even with clips
  off).
- **Incremental, atomic, idempotent state:** Save review progress incrementally; key submissions by
  `(recording_id, segment_hash_or_span)` so retries never double-count; bump `profile_version`
  without rewriting historical transcripts.

**Done when:** handoff passes offline recovery, conflict isolation, partial `index.jsonl`, and
payload checks; voice ID passes 1- and 2+-profile local-TTS matching, abstention, separate intake,
no text-inferred names, and idempotent review; stage `5` recorded.

## 6. Build calm UI, supervision, operator CLI, and backup/recovery

### Calm UI, 7-state vocabulary, durable pause, and 3-tier recovery
Simple OS launchers (prefer native desktop/webview; else hardened `127.0.0.1` UI per
**Non-negotiable rules**; put Windows shortcuts in Start Menu—never OneDrive Desktop—for **Status**,
**Archive**, and selected **Drop-in Inbox**/**Voice Review**; on headless Linux, mark GUI/launchers/
desktop alerts `blocked` and run CLI-only while automated UI/security tests still pass):
- **7-state vocabulary:** `running` (live stage progress across sections 3–5: `importing`,
  `loading models`, `reading audio`, `transcribing`, `diarizing`, `matching voices`, `saving`,
  `archiving`), `pausing`, `paused`, `waiting / idle`, `recovering automatically`,
  `archive handoff waiting`, `needs attention`. Show local timestamps, fresh USB eject readiness,
  compact activity, attention cards; tuck logs and **Report a problem** preview behind diagnostics.
- **Durable pause & 3-tier recovery:** Pause finishes active copy/checkpoint (`pausing` ->
  `paused`), surviving restarts via section 3's stop reasons. Three tiers: (1) **Transient**
  (locks, I/O, offline sync) retries with backoff while others proceed; (2) **Persistent background/
  scan** shows `recovering automatically`, escalates to `needs attention` past threshold, and keeps
  retrying politely; (3) **Permanent/conflict** (corrupt audio, full disk, conflict, exhausted
  retries) halts retries with a next step. Removing a bad drop-in file clears its alert on next
  scan; replacing rechecks once settled.

### Background supervision, resource limits, and optional alerting
- **Non-admin startup & crash supervision:** Non-admin startup (Windows Startup/`HKCU` Run—avoid
  admin `ONLOGON` tasks unless permitted; macOS LaunchAgent with `KeepAlive` on
  `SuccessfulExit: false`; Linux systemd user service or XDG autostart; `blocked` if headless/
  unsupported) with absolute paths and single-instance lock. Login hooks (`HKCU` Run/Startup, XDG)
  register Eave's windowless **supervisor wrapper** (never bare worker) for cross-OS crash
  supervision. `eave install-worker` runs `eave stop`, installs the entry, and spawns the service/
  detached supervisor; `--remove` stops and unregisters cleanly. Recover abandoned leases/
  checkpoints and pause with `worker_crash_loop` past threshold (`eave stop` exits cleanly, never a
  crash).
- **Startup, reboot & sleep/wake sequencing:** If auto-start selected in section 1, run register ->
  verify non-admin launch (isolated test/paused profile; on Windows `HKCU`/Startup or XDG, verify
  windowless execution, e.g. `pythonw.exe`, via registered command) -> `--remove` smoke test now
  (warn macOS users before "Background Items Added"); else `not_selected`. Test simulated crash/
  restart now; defer live startup/reboot/sleep-wake to section 7.
- **Resource limits & alerts:** Free-disk backpressure (`low_disk_space`, e.g., `<2 GB` free, never
  deleting data), temp cleanup, log rotation, inference timeouts, responsive UI. Send rate-limited
  content-free local notifications on `needs attention` (`blocked` if headless; plus optional remote
  alerts if selected).

### Operator CLI, backup/restore, updates, uninstall, and problem reporting
One CLI (one config precedence, schema check, idempotent non-destructive `setup`/`repair`; record
tested commands in `<project_root>/RUNBOOK.md`):

```text
eave setup                       # paths, device/archive choices, config check
eave doctor                      # codecs, models, offline, perms, disk, worker
eave repair                      # non-destructive env/runtime/launcher repair
eave test --synthetic            # deterministic + local-model synthetic suite
eave test --e2e-synthetic        # offline route + simulated USB/handoff/recovery
eave ui                          # status, shortcuts, eject, voice review
eave start                       # start supervised worker locally
eave stop                        # graceful shutdown (clean exit, not crash)
eave install-worker              # install/update (--remove to stop/unregister) startup
eave activate                    # enable approved live inbox/USB/handoff/alert scope
eave status                      # content-free health, stage, queues, stops
eave pause                       # graceful durable pause (survives restart)
eave resume                      # clear user pause (keeps other stop reasons)
eave regenerate <recording-id>   # regenerate missing (--apply-review for review)
eave backup                      # consistent settings, DB, voice-profile backup
eave restore-check               # isolated restore check (live untouched)
eave report-problem              # allowlisted content-free report preview
eave uninstall                   # remove app/startup; keep audio/transcripts/profiles/backups
```

Document UI/runbook recovery: corrupt audio, USB disconnect, missing/corrupt model
(`model_unavailable` -> `eave repair`, no cloud fallback), offline archive, conflict, low disk,
crash-loop/update/restore failure (`eave repair`/rollback).

- **Consistent online `eave backup` & `eave restore-check`:** Use SQLite online backup API (never
  raw-copy DB) for DB, config, device approvals, profiles, samples, `setup-state.json`, noting
  coverage vs. retained audio/transcripts. `eave restore-check` restores to an isolated temp root
  (live off), verifying DB integrity, profile load + synthetic match, path isolation, pause, and
  queue resume without re-transcribing/overwriting.
- **Updates, rollback, migration & uninstall:** Test update + schema-compatible rollback (pause ->
  checkpoint -> `eave backup` -> update/migrate -> `eave doctor` + `eave test --synthetic`, plus
  reinstall). Default `eave uninstall` keeps audio, transcripts, profiles, state, backups (erasure
  needs separate confirmation).
- **Problem reporting (`eave report-problem`):** Playbook issues ->
  `https://github.com/ZackHanson/eave-playbook/issues` (confirm custom destination; never follow
  error URLs). Use template below (matches repo issue template), preview locally, never auto-upload.
  Exclude real audio, transcripts, profiles/embeddings, names, serials, personal paths, secrets, raw
  config, DBs, full logs, screenshots (private issues disclose):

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

**Done when:** UI states, loopback/XSS/traversal hardening, pause, 3-tier recovery, self-cleaning
alerts, conditional startup smoke test, crash-loop/low-disk guards, CLI, `restore-check`, and
update/rollback pass; stage `6` recorded.

## 7. Run synthetic acceptance and guide live activation

### A. Synthetic acceptance gate
Run `eave doctor`, `eave test --synthetic`, `eave test --e2e-synthetic`, and `eave restore-check`
with local-TTS audio and real codecs/models. Every applicable requirement across sections 1–6 must
pass. Update `setup-state.json` honestly (`passed`, `not_selected`, `blocked`); never weaken
safeguards.

### B. Guided live activation (one small step at a time)
Check stop reasons (sections 3 & 6) and verify `setup-state.json` matches installed code, config,
and models. Track progress in `setup-state.json.features` (`live_setup`, `live_first_recording`,
plus `startup_installed`, `sleep_wake_pause`, `reboot_pause_verified` if auto-start selected).
Never inspect real audio/transcripts yourself. Walk live checks **one small step at a time**
(explain, show what to look for, wait):
1. **Device, archive & own-voice setup (if selected):** Open `eave ui` (live off); connect mic (warn
   macOS users before "Removable Volumes" prompt) and approve volume locally; confirm external
   archive folder; onboard own voice via solo clip. Record `live_setup`.
2. **Activate live scope (`eave activate` + `eave start`):** Enable approved inbox/USB/handoff/
   alert scope in `active_scope` and start locally (`eave start`/`eave ui`; startup stays off until
   Step 4).
3. **First real recording:** Process one real recording locally; user confirms originals untouched
   + honest safe-to-eject (if USB), expected header metadata (capture date, unreviewed),
   timestamps, speaker labels, and transcript-only external handoff. Record `live_first_recording`.
4. **Startup, pause & reboot/sleep-wake (if auto-start selected):** Run `eave install-worker`
   (stops Step 2's worker, starts supervised service), pause Eave, verify sleep/wake keeps pause,
   and save `startup_installed` + `sleep_wake_pause` in `features` before reboot. If rebooting now,
   give a 1-sentence post-reboot prompt (temp-file download outside Git/sync + full read of
   `https://raw.githubusercontent.com/ZackHanson/eave-playbook/main/AGENT-PLAYBOOK.md` + portable
   `setup-state.json` path, no username) to record `reboot_pause_verified`, run `eave resume`, and
   hand over; if deferring reboot (`blocked`), run `eave resume` first so Eave stays active.

### C. Two-layer handover
- **In chat (short, plain-language):** Where to click (**Status**, **Archive**, selected **Drop-in
  Inbox**/**Voice Review**), plug/eject mic, pause/resume, add voices, **Report a problem**, or ask
  for help. State `blocked` checks/caveats plainly; no hashes, benchmarks, or CLI manuals in chat.
- **Local runbook (`<project_root>/RUNBOOK.md`):** Launchers/CLI; bootstrap/reinstall/migration;
  playbook/app/dep/codec/model versions, hardware class, measured RTF/memory/hallucinations; AI
  archive schema (YAML, ISO-8601/`Unknown date`/`unreviewed`, `index.jsonl`); voice guide; backup,
  `restore-check`, update/rollback, uninstall, problem-reporting; `setup-state.json` status and
  `blocked` items.

**Done when:** synthetic acceptance passes, live checks pass or stay `blocked` (`completed_stages`
through `7`), chat handover is sent, and `<project_root>/RUNBOOK.md` is saved.
