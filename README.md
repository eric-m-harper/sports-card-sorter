# 🃏 Sports Card Sorter

Automatically sorts sports card images into folders by sport using local AI vision — no API key or internet connection required.

## How It Works

The script scans a folder of card images, sends each one to a locally running [LLaVA](https://llava-vl.github.io/) vision model via [Ollama](https://ollama.com), and moves each card into the matching sport subfolder based on what the AI sees in the image.

## Requirements

- macOS (uses built-in `sips` for image conversion)
- [Ollama](https://ollama.com) installed
- Python 3.8+

## Setup

**1. Install Ollama**

Download and install from [ollama.com](https://ollama.com).

**2. Pull the LLaVA vision model**

```bash
ollama pull llava
```

**3. Install the Python dependency**

```bash
pip3 install ollama
```

## Folder Structure

Your card folder should look like this before running the script:

```
Card Pics/
├── card1.heic
├── card2.heic
├── card3.heic
├── Basketball/
├── Baseball/
├── Football/
└── Hockey/
```

- Card images sit directly inside `Card Pics/`
- Sport subfolders must already exist — the script will not create them
- Supported formats: HEIC, HEIF, JPG, JPEG, PNG, WEBP, GIF

## Usage

Update the `CARD_PICS_DIR` path in the script if your folder is not on the Desktop, then run:

```bash
python3 sort_cards.py
```

The script will print a log as it goes:

```
📂  Card Pics folder: /Users/you/Desktop/Card Pics
🗂   Sport folders found: Basketball, Baseball, Football, Hockey

🃏  Found 97 card image(s) to sort.

🔍  Analyzing: card1.heic
    ✅  Moved to 'Basketball/' [high confidence] — Player is holding a basketball.

🔍  Analyzing: card2.heic
    ✅  Moved to 'Baseball/' [high confidence] — Player is wearing a baseball uniform.
...
──────────────────────────────────────────────────
✅  Done!  Moved: 95  |  Skipped: 1  |  Errors: 1
```

## Notes

- The LLaVA model (~4GB) loads into memory while running and is released when the script finishes
- HEIC images are automatically converted to JPEG temporarily for analysis — originals are not modified
- If a card can't be identified with medium or higher confidence, it is skipped and left in place
- If two cards share a filename, the script renames the duplicate automatically to avoid overwriting
