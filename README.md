# eave-playbook

Eave turns daily voice recordings from your microphone or a drop-in folder into
local-first, timestamped, speaker-labelled transcripts structured for downstream
AI tools. Everything runs on your computer like a low-maintenance appliance,
keeping raw audio and voice profiles strictly local. Give this playbook to your
coding agent to build and set up your appliance.

## Start here

1. Open Claude, Codex, or your preferred coding agent. It needs to edit files
   and run commands on your computer. A chat-only model can help you get that
   set up first.
2. For first setup, create a **new, empty project folder on your computer**.
   On Windows, use File Explorer to create
   `C:\Users\YOUR-USERNAME\Projects\eave`, replacing `YOUR-USERNAME` with your
   Windows username. On Mac/Linux, use `~/Projects/eave`.
3. In your coding agent, choose its option to open a local folder and select
   that exact folder. Use the local-folder picker, rather than just naming a
   chat project. Keep recordings, voice profiles, transcripts and runtime data
   outside this folder.
4. Open [SETUP-PLAYBOOK.md](SETUP-PLAYBOOK.md) on GitHub and use **Download raw
   file** (the download button in the file toolbar). Alternatively, choose
   **Raw** and save that raw text. Save it as `SETUP-PLAYBOOK.md` in your new
   project folder. Do not use **Save page as** on GitHub's rendered file page:
   that saves an HTML webpage. Open the saved file in a text editor and check
   that it starts with `# Build and install` and includes a **Playbook version**,
   rather than HTML.
5. Start a chat in that project and paste the prompt below.
6. Answer its big-picture questions and follow any local device-approval or
   installation steps it walks you through. At the end, have it demonstrate the
   appliance and show you how to open, pause, resume and use it.

You do not need to install the required software, audio tools or speech models
beforehand. Keep real recordings, transcripts, speaker names and any optional
tokens out of the chat. The agent should explain any specific installation step
needing administrator approval; do not give it blanket administrator access or
disable your computer's security protections. You can pause setup at any time.

### Returning to an existing setup

1. Open your coding agent and select the same project folder you used before.
2. Paste this message:

   > Read SETUP-PLAYBOOK.md and check what has already been set up in this
   > folder and on my computer. Look for the setup receipt (the record of
   > previous setup steps and checks), and verify what is installed and working.
   > Explain in plain language where things stand and what still needs to be
   > done, then continue from there—keeping me in charge of big-picture choices,
   > handling the technical details yourself, and giving me brief progress
   > updates along the way. Preserve my existing work, recordings, transcripts,
   > voice profiles and pause state. If there is no receipt, inspect what is
   > here before making changes. Do not start over or turn live USB watching or
   > external archive handoff back on automatically.

You do not need to create another folder or repeat the first-time setup prompt.

### Prompt to paste

```text
Read SETUP-PLAYBOOK.md and follow it to build, install and test my own complete
local Eave voice-transcript appliance in this project folder. Assume only my
operating system is installed. Inspect my computer, choose suitable local audio
tooling and speech/diarization/voice models, and install what is missing.

Keep me in charge of big-picture decisions (with plain-language options and
recommended defaults), and handle the technical details yourself—do not bother
me with implementation choices, codecs, model tags or raw logs unless a real
tradeoff, account requirement or permission prompt needs my say-so.

Hold my hand and keep me in the loop as you work: first explain your plan in
plain language and ask your big-picture questions in one short message, then
give brief, jargon-free updates as you move through each stage (including a
heads-up before long downloads or tests, and whether anything is needed from me
yet). When you do need a manual step from me, guide me one simple action at a
time, tell me what to look for, and wait for my confirmation before continuing
dependent steps. Keep real recordings, transcripts, voice profiles and any
optional tokens out of this chat; help me handle them through secure local
setup.

Finish with a working installation, a guided step-by-step walkthrough and
short, plain-language everyday instructions (with technical details saved
neatly in local docs). If you cannot work on my computer yet, first help me get
a coding agent with the local access needed to do this.
```
