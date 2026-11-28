# Install or update Consult Gemini for Codex

Install or update `consult-gemini` as a global Codex skill so it is available across the user's projects. [Source repository](https://github.com/z0gSh1u/consult-gemini)

1. Fetch the latest `main` from the source repository using the current GitHub login if needed. Work from a clean checkout of that revision.
2. Stage a fresh copy of `.agents/skills/consult-gemini` and check that it contains `SKILL.md` and `scripts/ask_gemini.sh`.
3. Install the staged folder at `~/.agents/skills/consult-gemini`. If that path already exists, first move the existing directory or symlink to a unique backup outside the skill search path, such as `~/.agents/skill-backups/consult-gemini-<timestamp>`. Replace the entire directory so files removed upstream are cleared from the installation. Verify that the installed directory matches the staged version. Restore the backup if installation or verification fails.
4. Check whether `gemini-api` is on the `PATH` used by Codex. If it is missing, direct the user to Google's setup instructions. [Install the Gemini API CLI](https://aistudio.google.com/docs/cli#install)
5. Report the installed path. Explain that the skill uses `GEMINI_API_KEY` or the CLI's configured authentication and that the user can invoke it with `$consult-gemini`. [Gemini API keys](https://aistudio.google.com/apikey)
