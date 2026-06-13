#!/usr/bin/env python3
"""
sort_cards.py — Sorts sports card images into subfolders using Ollama (llava).

Usage:
    python3 sort_cards.py

Requirements:
    pip3 install ollama
    ollama pull llava
"""

import shutil
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Tuple, List
import ollama

# ── Configuration ─────────────────────────────────────────────────────────────

CARD_PICS_DIR = Path.home() / "Desktop" / "Card Pics"
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic", ".heif"}
MODEL = "llava"

# ── Helpers ───────────────────────────────────────────────────────────────────

def get_existing_sport_folders(base_dir: Path) -> List[str]:
    return [f.name for f in base_dir.iterdir() if f.is_dir()]

def convert_to_jpeg(image_path: Path, tmp_dir: str) -> Path:
    """Convert any image (including HEIC) to JPEG using Mac's built-in sips."""
    out_path = Path(tmp_dir) / (image_path.stem + ".jpg")
    subprocess.run(
        ["sips", "-s", "format", "jpeg", str(image_path), "--out", str(out_path)],
        check=True,
        capture_output=True,
    )
    return out_path

def identify_sport(image_path: Path, folders: List[str]) -> Tuple[Optional[str], str, str]:
    """Ask Ollama which sport folder this card belongs in."""
    folder_list = ", ".join(f'"{f}"' for f in folders)

    prompt = f"""You are sorting sports trading cards into folders.
The available folders are: {folder_list}

Look at this card image and respond with ONLY a JSON object like:
{{"folder": "<folder name>", "confidence": "high|medium|low", "reason": "<one short sentence>"}}

Rules:
- "folder" must exactly match one of the available folder names.
- If you cannot determine the sport with at least medium confidence, set "folder" to null.
- Do not include any text outside the JSON."""

    with tempfile.TemporaryDirectory() as tmp_dir:
        # Convert to JPEG first so LLaVA can read it
        jpeg_path = convert_to_jpeg(image_path, tmp_dir)

        response = ollama.chat(
            model=MODEL,
            format="json",
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [str(jpeg_path)],
                }
            ],
        )

    raw = response.message.content.strip()
    data = json.loads(raw)
    return data.get("folder"), data.get("confidence", "?"), data.get("reason", "")

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    if not CARD_PICS_DIR.exists():
        print(f"❌  Folder not found: {CARD_PICS_DIR}")
        return

    sport_folders = get_existing_sport_folders(CARD_PICS_DIR)
    if not sport_folders:
        print("❌  No subfolders found inside 'Card Pics'. Please create sport folders first.")
        return

    print(f"📂  Card Pics folder: {CARD_PICS_DIR}")
    print(f"🗂   Sport folders found: {', '.join(sport_folders)}\n")

    images = [
        p for p in CARD_PICS_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    ]

    if not images:
        print("⚠️   No image files found directly inside 'Card Pics'.")
        return

    print(f"🃏  Found {len(images)} card image(s) to sort.\n")

    moved, skipped, errors = 0, 0, 0

    for image_path in sorted(images):
        print(f"🔍  Analyzing: {image_path.name}")
        try:
            folder, confidence, reason = identify_sport(image_path, sport_folders)
        except Exception as e:
            print(f"    ⚠️  Error: {e}\n")
            errors += 1
            continue

        if not folder or folder not in sport_folders:
            print(f"    ❓  Could not determine sport — skipping. ({reason})\n")
            skipped += 1
            continue

        destination = CARD_PICS_DIR / folder / image_path.name
        # Avoid overwriting files with the same name
        if destination.exists():
            counter = 1
            while destination.exists():
                destination = CARD_PICS_DIR / folder / f"{image_path.stem}_{counter}{image_path.suffix}"
                counter += 1

        shutil.move(str(image_path), str(destination))
        print(f"    ✅  Moved to '{folder}/' [{confidence} confidence] — {reason}\n")
        moved += 1

    print("─" * 50)
    print(f"✅  Done!  Moved: {moved}  |  Skipped: {skipped}  |  Errors: {errors}")

if __name__ == "__main__":
    main()
