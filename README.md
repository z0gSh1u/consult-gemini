# Consult Gemini

<img src="assets/consult-gemini-banner.jpg" alt="consult gemini wordmark in ivory over a cobalt-blue ribbon" width="600">

I like working in the Codex app. GPT sometimes misses the mark for me on creative work, UI design and refinement, or writing that sounds natural. This skill brings Gemini into Codex for a second opinion on those tasks.

## Setup

Install uv and make sure `uvx` is available in the shell Codex uses. The skill runs in an isolated environment with uv-managed Python 3.12 and installs its dependencies automatically. [Install uv](https://docs.astral.sh/uv/getting-started/installation/)

Codex discovers the skill when you open this repository. To use it across projects, copy it into your Codex user skills directory from the repository root. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

```sh
mkdir -p "$HOME/.agents/skills"
cp -R .agents/skills/consult-gemini "$HOME/.agents/skills/"
```

Create an API key and set it in the shell Codex uses. To keep it across sessions, add the export to your shell startup file, such as `~/.zshrc` or `~/.bashrc`. [Google AI Studio](https://aistudio.google.com/apikey)

```sh
export GEMINI_API_KEY="YOUR_KEY"
```

In the Codex app, type `$consult-gemini` with your request.

The default model is `gemini-4-hydrogen`. Set `GEMINI_MODEL` to choose a different primary model. If the primary model returns HTTP 503 or 504, the script retries once. If the retry fails, it falls back to `gemini-3.5-flash-lite`.
