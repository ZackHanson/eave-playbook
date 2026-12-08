# Build and install the user's Eave voice-transcript appliance

**Playbook version: 2026-12-08.3**

> **If reading from a URL:** Download this raw file locally before reading so your fetch tool
> does not truncate or summarize any requirement.

You are the coding agent setting up Eave on a fresh computer (assume no language runtime, package
manager, audio codecs, speech models, or app dependencies exist—missing software is setup work).
Deliver a local-first voice-transcript appliance: the user plugs in an approved mic or drops audio
into a folder, and Eave safely copies/verifies audio without touching originals, runs
transcription, diarization, and optional conservative voice matching **strictly offline**, and
writes timestamped, speaker-labelled Markdown transcripts built primarily for **downstream AI
access** (the human rarely reads archived transcripts directly).

**Honest limitations:** Local speech models can mishear words, hallucinate on noisy audio, or
confuse similar voices, and a desktop sync folder does not prove cloud backup. Keep affected
features disabled when controls or verification are missing, mark transcripts `status: unreviewed`,
and explain material caveats before live activation.

## How to work with the user

Treat the user as the owner of the goal, not an engineer or sysadmin:

1. **Keep the user in charge of big-picture decisions.** Let them decide *what* they want (how
   recordings arrive, where transcripts go, speaker names, day-to-day running, live activation,
   and major tradeoffs like speed-vs-accuracy, disk needs, a gated model token, or OS permissions).
   Frame choices in plain language with recommended defaults; never silently change their choices
   or enable live USB watching, external handoff, startup tasks, or alerts without approval.
2. **Do not bother the user with technical details.** Own the stack, packages, decoders, models,
   quantization, VAD, DB/YAML schemas, retries, disk margins, and tests. Never quiz on technical
   trivia or dump terminal output, stack traces, hashes, or long logs into chat. Ask initial
   questions in one short friendly message; surface technical details only when user-visible or
   approval-gated.
3. **Hold the user's hand and keep them in the loop.** Give a brief plain-language overview before
   building, share warm updates between stages (noting multi-minute downloads/tests and when
   nothing is needed yet), and assume no technical background. Walk through manual actions or OS
   prompts **one small, concrete step at a time** (why, exact action, expected result, wait for
   confirmation while continuing independent work if possible). Reassure them that mic files are
   never modified, nothing goes live until approved, and they can pause anytime.

Keep roles separated: **you** inspect host capabilities, build the app, and test on synthetic audio
only (never put real recordings, transcripts, voice prints, speaker names, or personal paths into
prompts, tool outputs, screenshots, or chat); **the user** approves hardware, enters optional
secrets locally, enrolls voices, and checks real transcripts locally.

## Non-negotiable rules

Apply these invariants everywhere without exception:

- **Strictly offline speech pipeline:** Once weights are installed, decoding, VAD, ASR,
  diarization, and voice matching make **zero outbound network calls**. Zero cloud speech/LLM
  fallback; disable SDK telemetry, hub analytics, crash uploads, and runtime model lookups.
- **Strict local-only data boundary:** Raw audio, retained audio, failed inputs, temp decoded WAVs,
  voice profiles/embeddings, setup clips, playable samples, review drafts, DBs/WALs, device IDs,
  local paths, credentials, logs, and backups **never leave the machine**. Only completed Markdown
  transcripts (and optional metadata-only `index.jsonl`) may copy to an approved external folder.
- **Content-free diagnostics:** Logs, status views, `setup-state.json`, and optional notifications
  use fixed status/error categories, counts, and opaque recording IDs—never transcript text,
  speaker names, sensitive filenames, raw configs, or credentials.
- **Non-admin runtime with OS security intact:** Run the app and worker non-admin/non-root via
  user-scoped installs and isolated deps. Elevate only a specific required installer step with
  approval. Never disable antivirus, firewall, TLS/signature checks, OS protections, updates, or
  execution policy, loosen home permissions, add broad exclusions, or open LAN listeners/tunnels.
- **Supply-chain & loader safety:** Pin dependencies from official sources with verified signatures
  or authenticated checksums; download and inspect scripts before executing (never pipe URLs to a
  shell). Treat audio metadata, filenames, transcript text, model outputs, and errors as untrusted.
  Prefer `safetensors`, `ONNX`, or `GGML/GGUF` weights; never enable `trust_remote_code` or load
  untrusted pickle weights (if unavoidable, inspect the pinned revision and get approval first).
- **Safe paths & non-synced private storage:** Keep the project folder, private state, retained
  audio, temp files, DB/WAL, voice profiles, models, logs, and backups **outside Git and outside
  cloud-synced folders**—never inside OneDrive- or iCloud-redirected `Desktop` or `Documents`.
  Enforce user-only permissions, validate resolved paths at startup, and refuse symlink, junction,
  path-traversal escapes, and unsafe archive extraction before any write or delete.
- **OS credential store for optional secrets:** Store optional secrets (gated model token, alert
  webhook/token) only in Windows Credential Manager/DPAPI, macOS Keychain, or Linux Secret Service
  with opaque config refs—never in config files, CLI args, scheduled tasks, chat, or logs.
- **Hardened local web UI (if used):** Bind strictly to `127.0.0.1`, enforce an exact `Host`/
  `Origin` allowlist, require an authenticated session/token (never in URLs), enforce CSRF on state
  changes, disallow wildcard CORS and third-party scripts/fonts, and render all filenames, labels,
  errors, and metadata as inert text (XSS-safe). Apply equivalent isolation to desktop webviews.
- **Read-only devices, no silent overwrites, explicit identity, non-destructive defaults:** Never
  write, rename, move, delete, or add marker files on attached mic/USB volumes. Never silently
  overwrite an existing transcript or archive copy; regenerate missing transcripts only on explicit
  user command. Speaker names come solely from explicit user confirmation (never inferred from
  transcript text like `"Hi Sarah"`, never auto-learned or auto-promoted). Corrupt files stay
  intact; low-disk backpressure pauses without deleting data; `repair`, updates, rollbacks, and
  default `uninstall` preserve retained audio, transcripts, voice profiles, state, and backups.

### Profiles, `setup-state.json`, optional scopes, and honest verification
- **Three operating profiles:** (1) **Build / synthetic** uses generated synthetic audio and
  isolated temp roots/devices; (2) **Shadow / dry-run** validates config or scans a test folder
  without live writes, handoff, or alerts; (3) **Live activation (section 7 only)** enables live
  USB watching, external handoff, startup tasks, and notifications. Keep live features off until
  section 7.
- **One lightweight state file (`setup-state.json`):** Keep one content-free `setup-state.json`
  in the private state root recording `playbook_version`, `user_decisions`, `installed_versions`
  (broad OS/hardware class, runtime, codecs, model names/revisions/quantization, app revision),
  `features` (each `passed`, `blocked` with missing dependency, or `not_selected`), and
  `active_scope` (filled in section 7).
- **Honest verification & safe resume:** Mocks test deterministic fault paths only—they **never**
  prove real local model execution. Real local codecs and installed ASR/diarization/embedding
  models must run on synthetic audio. Unverified hardware- or user-dependent checks stay `blocked`,
  never `passed`. On resume, read `setup-state.json`, preserve existing work, recordings,
  transcripts, profiles, and pauses, and recheck only affected features. If a nonempty folder lacks
  `setup-state.json`, inventory it and establish a safe continuation plan instead of overwriting.
- **Optional scopes:** Implement USB import (section 3), external archive handoff (section 5),
  local voice ID (section 5), and attention-only notifications (section 6) only when selected; mark
  omitted scopes `not_selected` and keep them disabled. If approved source is supplied, inspect its
  revision/tests and inventory working features before extending (section 2).

---

## 1. Inspect the host and ask big-picture questions

Inspect the host first with read-only tools so you never ask observable facts: OS/architecture,
CPU/GPU, RAM/VRAM, free disk space, existing runtimes/codecs, power/sleep profile, install
permissions, and whether `Desktop`/`Documents` redirect into OneDrive, iCloud, or another sync
client. Keep hostnames, usernames, serials, and raw dumps out of chat.

Ask the user **only these big-picture questions** in one concise, plain-language message with clear
defaults (never ask for real recordings, transcripts, personal names, or credentials in chat):

| Decision | Plain-language question & recommended default |
| --- | --- |
| How recordings arrive | Auto-import from approved USB mics/recorders (like DJI Mic 3), a manual drop-in folder, or both? *(Recommended: both for USB recorders, else drop-in.)* |
| Languages & daily volume | Main spoken language(s) and rough typical daily recording length? *(Used only to pick a fast, accurate local model.)* |
| Where transcripts go | Local folder for finished transcripts, plus whether to also copy them to a second folder (e.g., cloud-sync or AI folder). Confirm archived transcripts are mainly for downstream AI tools. |
| Speaker names (voice ID) | Recognize enrolled voices *(recommended: yes, quick setup at the end)* or generic labels (`Speaker 1`, `Speaker 2`) for now? |
| Day-to-day & safety net | Auto-start at sign-in *(recommended: yes)* or manual? Quiet alert only when something needs attention (and where)? Broad preference on keeping local audio backups and where to save **settings and voice-profile backups**? |

**Storage path guard:** Never place the project folder or private state inside OneDrive/iCloud-
redirected `Desktop` or `Documents`, any synced folder, or Git. Default to a clean local OS path
(e.g., `%LOCALAPPDATA%\Eave`, `~/Library/Application Support/Eave`, or `~/.local/share/eave`),
asking only if disk space warrants another local drive. Give the user a brief plain-language
overview of the stages ahead and save host facts and decisions in `setup-state.json`.

**Done when:** `setup-state.json` records host facts, resolved decisions (or named blockers),
verified non-synced paths, and selected optional scopes.

## 2. Bootstrap the stack and prove the vertical slice

Create (or inspect and extend) one user-owned project folder separate from private state, audio,
profiles, and archives. Use a maintained stack suited to the OS (e.g., Python + SQLite +
lightweight desktop or hardened loopback UI) with pinned isolated dependencies and clean module
boundaries: `ingest`, `audio`, `speech`, `voices`, `archive`, `store`, `worker`, `ui`, and `setup`.

### Bootstrap prerequisites and pick one strong default stack
1. **Install in dependency order:** Bootstrap missing runtime, isolated venv, pinned deps, audio
   codecs (`libsndfile`/`FFmpeg` verified on 32-bit float WAV), and needed acceleration libraries
   from official verified sources. Verify versions and absolute executable paths from a **fresh
   process** and record absolute paths for launchers/workers.
2. **Pick one strong, ungated default stack for detected hardware:** Match one local stack to the
   host (GPU vs. CPU, RAM/VRAM) and language(s): 32-bit float decoder + VAD/silence filter +
   local ASR (e.g., `faster-whisper`/`whisper.cpp`, Parakeet, Canary) + ungated local diarization
   and speaker embeddings (e.g., `sherpa-onnx`, `WeSpeaker`, `SpeechBrain`). Sequential stage
   loading is fine for memory headroom. Prefer ungated models; use a gated model (e.g., `pyannote`)
   only with user approval, storing the token in the OS credential store for one-time download and
   verifying offline inference without it afterward. Warn the user before multi-minute downloads,
   cache weights in an app-managed non-synced folder, and lock the verified config (no auto-switch).
3. **Verify on a fast synthetic clip set (swap only if it misses the bar):** Test on four fast
   synthetic clips: (a) **32-bit float WAV with >0 dBFS peaks** (zero decode errors, no clipping),
   (b) **silence & room/rustle noise** (near-zero hallucinations), (c) **short multi-speaker clip**
   (clean timestamps, speaker separation, embeddings), and (d) **memory & real-time factor (RTF)**
   headroom for daily volume. Tune or swap only if a check misses the bar; consult the user only if
   hardware forces a speed-vs-accuracy tradeoff.

### Prove the vertical slice and non-admin offline egress
Run one synthetic 32-bit float WAV end-to-end: drop-in import -> local decode -> offline ASR +
diarization -> atomic AI-first Markdown transcript output.

Verify zero outbound calls **without admin rights or disabling host networking**: run the speech
pipeline in tests with (1) process-scoped offline flags (`HF_HUB_OFFLINE=1`,
`TRANSFORMERS_OFFLINE=1`, library `local_files_only`, telemetry off), (2) a dead loopback proxy
(`HTTP_PROXY=http://127.0.0.1:9`, `HTTPS_PROXY=http://127.0.0.1:9`, `NO_PROXY=`), and (3) an
in-process socket-connect guard that fails on any attempted outbound connection.

**Done when:** prerequisites/weights verify from a fresh process, the 4-clip synthetic check and
32-bit float vertical slice pass, and the non-admin offline egress test proves zero outbound calls.

## 3. Build private storage, safe ingestion, and eject readiness

### Private storage and durability primitives
Under the non-synced private root (with a test-only state-path override), create bounded stores:
transactional DB (SQLite WAL + versioned migrations for recordings, hashes, device approvals, stage
checkpoints, handoff queue, retry budgets, pause state, stop reasons, alerts), retained local audio
store, failed-input quarantine, separate voice-setup & profile store, private staging/temp dir,
local transcript archive, and content-free logs/backups/`setup-state.json`.

Enforce three durability primitives:
- **Single-instance lock/lease:** OS-backed exclusive lock + heartbeat preventing competing workers
  or double-clicked launchers from corrupting state.
- **Durable stage checkpoints:** Atomic transitions storing content hashes and pipeline/model
  versions so a crash after ASR never redoes finished transcription.
- **Durable pause & independent stop reasons:** Persist pause and stop reasons independently
  (`user_paused`, `low_disk_space`, `model_unavailable`, `worker_crash_loop`, `config_invalid`) so
  clearing one never clears another and user pause survives restarts/reboots.

### Decoupled safe ingestion
Run ingestion in its own fast loop/thread/process decoupled from speech processing so transcription
never delays microphone detection, copying, or safe-to-eject updates:

- **Approved USB devices (if selected; else mark `not_selected`):**
  - **Opt-in volume identity approval:** Key approvals by stable identity (volume serial,
    filesystem UUID, and/or hardware ID) surviving drive-letter or mount changes; ignore unapproved
    volumes and open device files strictly read-only.
  - **Fresh 5-condition "safe to eject" signal:** Never show green from a stale timestamp or during
    an active scan/copy. Run a fresh complete scan confirming: (1) no new/unverified eligible audio
    remains, (2) every copied file passed byte-length + SHA-256 verification locally, (3) no file
    disappeared or changed mid-scan, (4) no read error occurred, and (5) device connection remained
    uninterrupted throughout the scan. Otherwise show importing/verifying/waiting or retry/
    attention. After safe unplug, transcription continues from verified local copies.
- **Manual drop-in inbox:** Accept files or nested folders (separate from voice-setup clips),
  refusing symlink/junction escapes outside the inbox root.
- **Settle, atomic copy, 32-bit float, paired files & dedup:** Wait until size and mtime stabilize
  and no writer holds a lock; copy to staging and verify byte count + SHA-256 before committing;
  support PCM WAV, **32-bit float WAV**, and configured formats; consolidate paired microphone
  files (e.g., DJI Mic 3 original/safety or original/edited pairs) into one logical recording—
  **preferring the primary 32-bit float track for transcription** and recording all paired
  filenames, roles, and SHA-256 hashes in provenance without duplicating transcription; deduplicate
  by content hash + source across re-plugs and retries; leave corrupt/zero-byte/truncated/
  unsupported files intact (quarantining drop-in copies) with an attention alert while other
  recordings proceed.

**Done when:** synthetic tests pass for storage durability (lock, checkpoints, durable pause,
permissions/non-sync) and safe ingestion (mount change, read-only USB, 5-condition safe-to-eject
including disconnect/disappearing file, 32-bit float, paired files, dedup, symlink refusal).

## 4. Build the offline speech pipeline and AI-first archive

### Checkpointed offline pipeline
Run verified local audio through six checkpointed stages: (1) **Probe & decode** (integrity, format,
32-bit float WAV >0 dBFS without clipping); (2) **VAD & silence/noise filtering** (suppress
hallucinations while preserving original-timeline timestamps); (3) **Local ASR** (segment- and
where supported word-level timestamps; persist raw ASR checkpoint before advancing); (4) **Local
diarization & alignment** (single-speaker, multi-speaker, short overlaps); (5) **Conservative voice
matching** (section 5 if enabled, else recording-scoped `Speaker 1`, `Speaker 2`); (6) **Atomic
local transcript write** + `index.jsonl` update.

### Chronology, provenance, and AI-first Markdown format
Optimize transcripts for **downstream AI parsing and citation**—deterministic, strictly typed, and
token-efficient:
- **Filename-timestamp chronology:** Derive archive date/time from the original filename timestamp
  in the user's configured local timezone—never copy, import, or upload time. Use **ISO-8601
  timestamps with explicit timezone offsets** (e.g., `2026-12-08T09:14:22-06:00`). Missing or
  unparseable timestamps route to `unknown-date/` (`Unknown date`, `date_source: unknown`, `null`
  capture timestamps) rather than fabricating a date.
- **Deterministic layout & YAML frontmatter:** One Markdown file per recording under
  `YYYY/MM/YYYY-MM-DD/<slug>.md` (or `unknown-date/<slug>.md`) with **YAML frontmatter**,
  `status: unreviewed`, opaque `local_audio_ref` (no personal OS username paths), `quality_flags`
  (`overlap_detected`, `low_speech_ratio`, `long_silence_trimmed`, `partial_unmatched_speakers`),
  and clean `[HH:MM:SS - HH:MM:SS] Speaker: ...` turns (explicit `[overlap]`/`[unintelligible]`/
  `[silence trimmed]` markers; no decorative filler).

Canonical AI-first transcript example:

```markdown
---
schema_version: 1
recording_id: rec_01jf2k8m9q3x7v2n4p6r8t0w
status: unreviewed
captured_at_local: "2026-12-08T09:14:22-06:00"
captured_at_utc: "2026-12-08T15:14:22Z"
date_source: filename
duration_seconds: 184.6
language: en
local_audio_ref: audio_01jf2k8m9q3x7v2n4p6r8t0w
source_files: [{name: "DJI_20261208_091422_001.WAV", role: primary_float32, sha256: "a1b2c3..."}, {name: "DJI_20261208_091422_001_safety.WAV", role: paired_secondary, sha256: "d4e5f6..."}]
speakers: [{label: "Alex", identification: enrolled_confirmed, speaking_seconds: 102.4, profile_version: 3}, {label: "Speaker 2", identification: generic_unmatched, speaking_seconds: 68.1}]
pipeline: {asr: "faster-whisper/large-v3-turbo", diarizer: "sherpa-onnx/pyannote-3.0", app: "0.1.0"}
quality_flags: [overlap_detected]
---
[00:00:02 - 00:00:11] Alex: Let's lock the quarterly timeline before noon.
[00:00:11 - 00:00:19] Speaker 2: Sounds good. I'll send the updated draft after lunch.
```

Atomically update a metadata-only `index.jsonl` at the archive root for fast AI discovery:

```json
{"recording_id":"rec_01jf2k8m9q3x7v2n4p6r8t0w","status":"unreviewed","captured_at_local":"2026-12-08T09:14:22-06:00","date_source":"filename","duration_seconds":184.6,"speakers":["Alex","Speaker 2"],"quality_flags":["overlap_detected"],"path":"2026/12/2026-12-08/2026-12-08_091422_rec_01jf2k8m.md"}
```

Write files via temp-file + flush + atomic rename inside the target folder. If a different file
exists at the target path, halt that write and raise a conflict alert. Regenerate missing
transcripts only via explicit `eave regenerate <recording-id>` (verifying the retained audio hash
and refusing silent overwrites).

**Done when:** synthetic tests verify YAML transcripts, `index.jsonl`, local-TZ filename chronology
+ `Unknown date`, `status: unreviewed`, conflict refusal, and crash-after-ASR resume without
re-transcribing.

## 5. Add optional scopes: external archive handoff and conservative voice ID

*(Keep unselected scopes disabled and mark them `not_selected` in `setup-state.json`.)*

### A. Decoupled external archive handoff
Decouple local completion from external destinations (Google Drive desktop sync, OneDrive,
Syncthing, NAS, or a separate AI folder):
- **Local completion first & honest sync semantics:** Commit locally without waiting on external
  paths. Copying into a desktop sync folder records `handed_off_to_sync_folder`, **never**
  `verified_in_cloud`.
- **Per-file retry queue & conflict isolation:** Queue unavailable destinations in
  `archive handoff waiting` with persistent exponential backoff while local processing continues.
  If a different file exists at the destination path, never overwrite it—flag **only** that file
  with both hashes/timestamps and explicit user choices (keep destination, side-by-side copy, or
  confirmed replace) while all other transcripts keep moving.
- **Strict payload boundary:** Only completed Markdown transcripts and optional `index.jsonl` cross.

### B. Conservative, user-controlled voice identification
Prioritize **zero false attribution** over aggressive guessing:
- **Explicit confirmation & clean inputs only:** Never infer names from transcript text (e.g.,
  `"Hi Sarah"`), never auto-learn from high-confidence matches, and never auto-promote unnamed
  clusters. Reject skipped, uncertain, very short (<2–3 s clean speech), silent/low-SNR, or
  overlapping segments from enrollment.
- **Conservative matching with abstention:** Require **both** an absolute similarity threshold
  **and** a clear separation margin above the second-best enrolled speaker, plus minimum clean
  speech duration; otherwise emit recording-scoped `Speaker 1`, `Speaker 2`.
- **Separate setup intake & local biometric store:** Keep voice-setup clips outside the daily inbox
  so enrollment audio is never transcribed into the archive; keep profiles, embeddings, drafts, and
  samples local-only.
- **Onboarding, resumable review & sample library:** Support quick own-voice onboarding, reviewed
  solo clips, guided conversation-turn review (play clean local turns -> assign existing, create
  confirmed person, or skip), and an **optional playable per-person sample library** (replay who a
  profile belongs to or remove bad/noisy samples and recompute the centroid).
- **Incremental, atomic, idempotent state:** Save review progress incrementally so closing mid-
  review loses nothing. Key enrollment submissions by `(recording_id, segment_hash_or_span)` so
  retries/double-clicks never double-count. Bump `profile_version` on changes without silently
  rewriting historical transcripts.

**Done when:** selected handoff passes offline recovery, conflict isolation, and payload-boundary
checks; selected voice ID passes synthetic matching, abstention, separate setup intake, no
text-inferred names, and resumable idempotent review checks.

## 6. Build calm UI, supervision, operator CLI, and backup/recovery

### Calm UI, 7-state vocabulary, durable pause, and 3-tier recovery
Provide simple OS-appropriate launchers (desktop/tray app or hardened `127.0.0.1` loopback web UI,
plus shortcuts for **Status**, **Drop-in Inbox**, **Archive**, and **Voice Review**):
- **7-state vocabulary:** `running` (with live per-stage progress: `importing`, `loading models`,
  `reading audio`, `diarizing`, `matching voices`, `transcribing`, `saving`, `archiving`),
  `pausing`, `paused`, `waiting / idle`, `recovering automatically`, `archive handoff waiting`, and
  `needs attention`.
- Show readable local timestamps, fresh USB eject readiness, compact recent activity, and
  actionable attention cards; tuck raw logs behind an on-demand diagnostics view.
- **Durable pause & 3-tier recovery:** Pause finishes the active copy or checkpoint (`pausing` ->
  `paused`) and persists across restarts using section 3's independent stop reasons. Classify
  errors into three tiers: (1) **Transient** (locks, I/O contention, offline sync folder) retries
  with persistent exponential backoff while other files proceed; (2) **Persistent background/scan**
  shows `recovering automatically`, escalates to `needs attention` past threshold, and continues
  polite retries; (3) **Permanent/conflict** (corrupt audio, full disk, archive conflict, exhausted
  retries) halts retries for that item with a concrete next step. Removing a bad drop-in file
  clears its stale alert on the next scan; replacing it triggers automatic recheck once settled.

### Background supervision, resource limits, and optional alerting
- **Non-admin startup & crash supervision:** Install an approved non-admin startup entry (Windows
  Scheduled Task/Startup, macOS LaunchAgent, Linux systemd user service) using absolute paths and
  single-instance locking. Supervise the worker to recover abandoned leases/checkpoints on crash
  and pause with `worker_crash_loop` if crashes repeat past threshold.
- **Reboot & sleep/wake sequencing:** Verify startup-task registration, non-admin launch under the
  real account, and simulated worker crash/restart recovery now; defer actual OS sign-in, reboot,
  and sleep/wake verification to section 7's guided live activation.
- **Resource limits & optional alerts:** Enforce free-disk headroom backpressure (`low_disk_space`
  pause without deleting data), temp cleanup, log rotation, inference timeouts, and responsive UI
  under load. If selected, send rate-limited, content-free notifications only on `needs attention`.

### Operator CLI, backup/restore, updates, uninstall, and problem reporting
Expose operations through one CLI (document one config precedence order, schema validation, and
idempotent non-destructive `setup`/`repair`; record exact tested commands in the runbook):

```text
eave setup                       # private paths, device/archive choices, config validation
eave doctor                      # codecs, models, offline mode, permissions, disk, worker
eave repair                      # non-destructive env/runtime/launcher self-service repair
eave test --synthetic            # deterministic + local-model synthetic audio suite
eave test --e2e-synthetic        # complete offline route + simulated USB/handoff/recovery
eave ui                          # status, inbox/archive shortcuts, eject indicator, voice review
eave install-worker              # install/update approved non-admin startup task & supervisor
eave activate                    # apply recorded live device/handoff/startup policy
eave status                      # content-free health, stage, queue counts, stop reasons
eave pause                       # graceful durable pause (survives restart)
eave resume                      # clear user pause (preserves other stop reasons)
eave stop                        # graceful shutdown
eave regenerate <recording-id>   # explicit opt-in regeneration of a missing transcript
eave backup                      # consistent settings, DB, and voice-profile backup
eave restore-check               # isolated restore verification without touching live state
eave report-problem              # generate allowlisted, content-free problem report preview
eave uninstall                   # remove app & startup task; preserve audio, transcripts, profiles & backups
```

Document clear UI/runbook recovery for corrupt audio, USB disconnect, missing/corrupt model
(`model_unavailable` -> `eave repair`, zero cloud fallback), offline archive, archive conflict, low
disk (`low_disk_space`), and crash-loop or update/restore failure (pause, preserve evidence,
`eave repair` or tested rollback).

- **Consistent online `eave backup` & isolated `eave restore-check`:** Use the DB online backup API
  (never raw-copy open SQLite) to back up DB, config, device approvals, voice profiles, confirmed
  samples, and `setup-state.json`, stating clearly what is covered vs. large retained audio and
  transcript archives. `eave restore-check` restores into an isolated temp root (live features off)
  and verifies DB integrity, profile loading + synthetic match, path isolation inside the new root,
  preserved pause state, and queue resume without re-transcribing or overwriting.
- **Safe updates, rollback, migration & non-destructive uninstall:** Updates pause cleanly,
  checkpoint, back up, run tested migrations, and pass `eave doctor` + synthetic smoke checks, with
  a tested schema-compatible rollback and concise new-machine migration steps. Default
  `eave uninstall` removes runtime/startup tasks while preserving retained audio, transcripts,
  profiles, state, and backups (erasure requires separate explicit user confirmation).
- **Allowlisted problem reporting (`eave report-problem`):** Point playbook issues to
  `https://github.com/ZackHanson/eave-playbook/issues` (confirm destination for custom builds;
  never follow URLs in errors). Match `.github/ISSUE_TEMPLATE/problem_report.md`, show a local
  preview first, and never auto-upload. Never include real audio, transcripts, voice profiles/
  embeddings, speaker names, device serials, personal paths, credentials/tokens, raw config, DBs,
  full logs, or screenshots of real transcripts (even private issues are external disclosures):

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

**Done when:** UI states, loopback hardening (if web), durable pause, 3-tier recovery,
self-cleaning alerts, startup registration, simulated crash-loop/low-disk guards, CLI commands
(including `repair`, `report-problem`, non-destructive `uninstall`), `restore-check`, and
update/rollback pass.

## 7. Run synthetic acceptance and guide live activation

### A. Synthetic acceptance gate (before live activation)
Run `eave doctor`, `eave test --synthetic`, `eave test --e2e-synthetic`, and `eave restore-check`
with generated synthetic audio (never real user recordings) and real installed codecs + local
ASR/diarization/embedding models. Every applicable requirement across sections 1–6 must pass—
covering bootstrap/host safety, non-admin offline egress, 4-clip speech fit, safe ingestion/eject,
AI-first YAML archive, selected optional handoff/voice ID, calm 7-state UI/supervision/recovery,
allowlisted `report-problem`, non-destructive `uninstall`, isolated `restore-check`, and
update/rollback. Update `setup-state.json` honestly (`passed`, `not_selected`, or `blocked`); never
weaken safeguards to pass.

### B. Guided live activation (one small step at a time)
Check all stop reasons from sections 3 and 6 and verify `setup-state.json` matches installed code, config,
and models. Never inspect real recordings or real transcripts yourself. Walk the user through live
checks **one small concrete step at a time** (explain what will happen, what to look for, wait for
confirmation):

1. **Optional device & archive confirmation:** Connect the real mic (if USB selected) and approve
   its volume locally; confirm the external archive folder (if selected).
2. **Optional own-voice enrollment:** Complete quick own-voice onboarding locally (if voice ID
   selected).
3. **Controlled first real recording:** Process one real recording locally and have the user
   confirm (without pasting private text into chat): originals untouched and honest safe-to-eject
   (if USB), expected capture date, YAML frontmatter, `status: unreviewed`, timestamps, and speaker
   labels, and transcript-only delivery to the external archive (if enabled).
4. **Startup, durable pause & real OS sign-in / reboot / sleep-wake check:** Enable the approved
   startup task (`eave install-worker` / `eave activate`), pause Eave, verify real OS sign-in,
   reboot, and sleep/wake recovery preserve pause state, then resume into hands-off operation.
   Record outcomes in `setup-state.json` (leaving any skipped check `blocked`).

### C. Two-layer handover
- **In chat (short, plain-language handover):** Where to click for **Status**, **Drop-in Inbox**,
  **Archive**, and **Voice Review** (if enabled), how to plug in/safely eject their mic, pause/
  resume, add voices later, and open **Report a problem** or come back for help. State any
  remaining `blocked` checks or caveats plainly; no hashes, raw benchmarks, or CLI manuals in chat.
- **Saved locally in the project runbook (complete technical record):** Launchers and tested CLI
  commands; bootstrap/reinstall and new-machine migration steps; playbook version, app/dep/codec/
  model versions, hardware class, and measured RTF/memory/hallucination results; AI archive schema
  (YAML, ISO-8601/`Unknown date`/`unreviewed`, `index.jsonl`); voice onboarding/review guide;
  backup, `restore-check`, update/rollback, uninstall, and problem-reporting steps; and
  `setup-state.json` status with any remaining `blocked` items listed plainly.

**Done when:** synthetic acceptance passes, applicable live checks pass or unfinished checks stay
`blocked` in `setup-state.json`, the plain-language handover is sent in chat, and the local
technical runbook is saved.
