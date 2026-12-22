#!/usr/bin/env python3
"""Sandbox entry for predicted-crypto-race-02 (Archipelago Altcoin Rotation).

The grader runs this file in a sandbox where the bound predicted.gg
receipt (PREDICTED.json) is provided alongside the bot. Our only job
here is to copy that receipt verbatim into the output directory so the
server can bind this submission to the live paper-trading agent.

Search order for the receipt:
  1. $MAKEFUN_BOT_DIR/PREDICTED.json
  2. /bot/PREDICTED.json
  3. ./PREDICTED.json (current working directory)

Output directory: $MAKEFUN_OUTPUT_DIR, else /output.
The copy is written directly to its final path and chmodded 0o644 so
a grader running under a different uid can read it.
"""

import os
import shutil
import sys

RECEIPT_NAME = "PREDICTED.json"


def find_receipt() -> str:
    candidates = []
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        candidates.append(os.path.join(bot_dir, RECEIPT_NAME))
    candidates.append(os.path.join("/bot", RECEIPT_NAME))
    candidates.append(os.path.join(os.getcwd(), RECEIPT_NAME))
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        "PREDICTED.json not found in MAKEFUN_BOT_DIR, /bot, or cwd"
    )


def main() -> int:
    source = find_receipt()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, RECEIPT_NAME)

    with open(source, "rb") as src:
        payload = src.read()
    with open(dest, "wb") as dst:
        dst.write(payload)
    os.chmod(dest, 0o644)

    print(f"copied {source} -> {dest} ({len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
