---
name: consult-gemini
description: Consult Gemini for a second opinion, especially on creative work, UI design and refinement, or editing writing for a natural, human voice. Use when explicitly invoked as $consult-gemini or when another perspective would help explore ideas, compare options, or review work in progress.
---

# Consult Gemini

1. Frame the prompt around the question or decision at hand. Give Gemini the context it needs and ask for feedback that serves the user's goal.
2. Use the directory containing this `SKILL.md` as `<skill_dir>` and run the script with uvx.

   ```sh
   uvx --managed-python --python 3.12 --from google-genai --with pillow python "<skill_dir>/scripts/ask_gemini.py" "<review_prompt>" [file ...]
   ```

   Attach relevant text, code, or images when they help, and share only material that can be sent to Gemini.
3. Assess the response against the user's goals and constraints. Use the relevant feedback to guide the work or summarize it when the user asks for a review.
4. If `GEMINI_API_KEY` is missing, relay the script's setup instructions and continue the work you can complete. For other errors, explain what the script reported.
