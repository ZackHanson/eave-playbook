# eave-playbook

Eave turns daily voice recordings on your computer into timestamped, speaker-labelled
transcripts structured for downstream AI tools. It runs locally like a low-maintenance
appliance and keeps raw audio and voice profiles on your machine. Give this playbook to
your coding agent to build and set up your appliance.

## Start here

1. Open Claude or your preferred coding agent. It needs to edit files and run
   commands on your computer. A chat-only model can help you get that set up first.
2. For first setup, create a **new, empty project folder on your computer**.
   On Windows, use File Explorer to create
   `C:\Users\YOUR-USERNAME\Projects\eave`, replacing `YOUR-USERNAME`
   with your Windows username. On Mac/Linux, use `~/Projects/eave`.
3. In your coding agent, choose its option to open a local folder and select that
   exact folder. Use the local-folder picker, rather than just naming a chat project.
   Keep private recordings, transcripts and runtime data outside this folder.
4. Open [SETUP-PLAYBOOK.md](SETUP-PLAYBOOK.md) on GitHub and use **Download raw
   file** (the download button in the file toolbar). Alternatively, choose **Raw**
   and save that raw text. Save it as `SETUP-PLAYBOOK.md` in your new project folder.
   Do not use **Save page as** on GitHub's rendered file page: that saves an HTML
   webpage. Open the saved file in a text editor and check that it starts with
   `# Build and install` and includes a **Playbook version**, rather than HTML.
5. Start a chat in that project and paste the prompt below.
6. Answer its questions and follow the local device or installation steps it
   explains. At the end, have it demonstrate the appliance and show you how to
   start, pause and use it.

You do not need to install the required software or models beforehand. Keep
real recordings, transcripts, voice profiles and any tokens out of the chat.
The agent should explain any specific installation step needing administrator approval;
do not give it blanket administrator access or disable your computer's security protections.
You can pause setup at any time.

### Returning to an existing setup

1. Open your coding agent and select the same project folder you used before.
2. Paste this message:

   > Read SETUP-PLAYBOOK.md and check what has already been set up in this folder
   > and on my computer. Look for the setup receipt (the record of previous setup
   > steps and checks), and verify what is installed and working. Explain what
   > still needs to be done, then continue from there. Preserve my existing work.
   > If there is no receipt, inspect what is here before making changes. Do not
   > start over or turn live microphone watching or archive handoff back on automatically.

You do not need to create another folder or repeat the first-time setup prompt.

### Prompt to paste

```text
Read SETUP-PLAYBOOK.md and follow it to build, install and test my own complete
local Eave voice-transcript appliance in this project folder. Assume only my
operating system is installed. Inspect my computer, choose suitable local models
and software, and install what is missing.

Keep me in charge of big-picture decisions, handle the technical details yourself,
and keep me in the loop in plain language as you go. When you need my input or a
manual step, explain one action at a time, tell me how to check that it worked,
and wait for that result before continuing dependent steps. Keep real recordings,
transcripts and any credentials out of this chat; help me handle them through
secure local setup.

Finish with a working appliance, a demonstration and simple operating instructions.
If you cannot work on my computer yet, first help me get a coding agent with the
local access needed to do this.
```
