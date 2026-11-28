#!/usr/bin/env python3

import argparse
import os
import sys
import time
from io import BytesIO
from pathlib import Path


DEFAULT_MODEL = "gemini-4-hydrogen"
FALLBACK_MODEL = "gemini-3.5-flash-lite"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
SENSITIVE_NAME_FRAGMENTS = (".env", "secret", "credential")


def is_sensitive(path: Path) -> bool:
    name = path.name.casefold()
    return any(fragment in name for fragment in SENSITIVE_NAME_FRAGMENTS)


def main() -> int:
    parser = argparse.ArgumentParser(
        usage='%(prog)s "<review_prompt>" [file1] [file2] ...',
        description="Ask Gemini for feedback on a prompt and optional text, code, or images.",
    )
    parser.add_argument("review_prompt", help="Review prompt and context")
    parser.add_argument("files", nargs="*", type=Path, help="Local images or UTF-8 text files")
    args = parser.parse_args()

    if not args.review_prompt.strip():
        parser.error("The review prompt cannot be empty.")

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print(
            'GEMINI_API_KEY is unset or empty.\n'
            '1. Sign in to Google AI Studio with your Google account and create a free API key.\n'
            '   https://aistudio.google.com/apikey\n'
            '2. Add export GEMINI_API_KEY="YOUR_KEY" to ~/.zshrc for zsh or ~/.bashrc for Bash. '
            'Replace YOUR_KEY with your actual key.\n'
            '3. Run source ~/.zshrc or source ~/.bashrc, then retry from the same terminal.',
            file=sys.stderr,
        )
        return 1

    try:
        from google import genai
        from google.genai import errors, types
        from PIL import Image
    except ImportError:
        print(
            "Could not import google-genai or Pillow. Use Python 3.11 or later and install "
            "the dependencies in the same Python environment you use to run this script.\n"
            "  python3 -m pip install -U google-genai pillow",
            file=sys.stderr,
        )
        return 1

    parts = [types.Part.from_text(text=args.review_prompt)]
    for path in args.files:
        try:
            if is_sensitive(path) or is_sensitive(path.resolve()):
                print(f"Skipping potentially sensitive file {path}.", file=sys.stderr)
                continue

            if not path.is_file():
                print(f"Could not find a regular file at {path}.", file=sys.stderr)
                return 1

            if path.suffix.lower() in IMAGE_SUFFIXES:
                data = path.read_bytes()
                with BytesIO(data) as buffer, Image.open(
                    buffer, formats=("PNG", "JPEG", "WEBP")
                ) as image:
                    mime_type = Image.MIME[image.format]
                    image.verify()
                parts.append(types.Part.from_text(text=f"Screenshot {path.name}"))
                parts.append(types.Part.from_bytes(data=data, mime_type=mime_type))
            else:
                source = path.read_text(encoding="utf-8-sig")
                parts.append(types.Part.from_text(text=f"File {path.name}\n\n{source}"))
        except (OSError, RuntimeError, SyntaxError, ValueError, Image.DecompressionBombError) as exc:
            print(f"Could not read {path} ({exc}).", file=sys.stderr)
            return 1

    model = os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
    try:
        # Count each generate_content call as a single HTTP attempt.
        http_options = types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=1))
        with genai.Client(api_key=api_key, http_options=http_options) as client:
            try:
                response = client.models.generate_content(model=model, contents=parts)
            except errors.APIError as exc:
                if exc.code not in (503, 504):
                    raise

                print(f"Model {model} returned HTTP {exc.code}. Retrying in 1 second.", file=sys.stderr)
                time.sleep(1)
                try:
                    response = client.models.generate_content(model=model, contents=parts)
                except errors.APIError as retry_error:
                    if model == FALLBACK_MODEL:
                        raise

                    print(
                        f"Retry for {model} failed with HTTP {retry_error.code}. "
                        f"Switching to {FALLBACK_MODEL}.",
                        file=sys.stderr,
                    )
                    model = FALLBACK_MODEL
                    response = client.models.generate_content(model=model, contents=parts)
            review = response.text
    except errors.APIError as exc:
        print(f"Gemini API request for {model} failed with HTTP {exc.code}.", file=sys.stderr)
        if exc.code in (401, 403):
            print("Check your API key and model access permissions.", file=sys.stderr)
        elif exc.code == 404:
            print("Check the model name or set GEMINI_MODEL to an available model.", file=sys.stderr)
        elif exc.code == 429:
            print("Check your Gemini API quota or try again later.", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Gemini request failed ({type(exc).__name__}). Check your network and SDK settings.", file=sys.stderr)
        return 1

    if not review or not review.strip():
        print("Gemini returned no review text.", file=sys.stderr)
        return 1

    print(review)
    return 0


if __name__ == "__main__":
    sys.exit(main())
