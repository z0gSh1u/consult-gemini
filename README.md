# Consult Gemini

<img src="assets/consult-gemini-banner.jpg" alt="consult gemini with a white-haired GPT dragon girl holding a draft and a blue-purple Gemini cat girl holding a pencil" width="600">
<!-- Character motifs inspired by ZipZipPipe's AI gijinka series https://www.bilibili.com/video/BV1tE9XBbErS/ -->

Stay in the Codex app and ask Gemini for a second opinion when GPT's creative ideas or UI designs need another pass, or when a draft could sound more natural.

## Setup

### Install with Codex

Paste this prompt into Codex.

```text
Install or update Consult Gemini for Codex by following https://github.com/z0gSh1u/consult-gemini/blob/main/INSTALL.md
```

### Manual setup

Install the Gemini API CLI and make `gemini-api` available on the `PATH` used by Codex. The skill runs through Bash and has been tested with `gemini-api` v0.5.0. [Install the Gemini API CLI](https://aistudio.google.com/docs/cli#install)

Codex discovers the skill when you open this repository. To use it across projects, copy it into your Codex user skills directory from the repository root. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

```sh
mkdir -p "$HOME/.agents/skills"
cp -R .agents/skills/consult-gemini "$HOME/.agents/skills/"
```

Use your existing Gemini API key or create one in Google AI Studio. Set it in the shell Codex uses, or configure authentication with `gemini-api configure --interactive`. [Google AI Studio](https://aistudio.google.com/apikey)

```sh
export GEMINI_API_KEY="YOUR_KEY"
```

In the Codex app, type `$consult-gemini` with your request.

The default model is `gemini-4-hydrogen`. Set `GEMINI_MODEL` to choose a different primary model. If the primary model returns HTTP 503 or 504, the script retries once. If the retry fails, it falls back to `gemini-3.5-flash-lite`.
