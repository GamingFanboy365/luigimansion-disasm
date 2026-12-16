#!/usr/bin/env python3
"""List Japanese (Shift-JIS) strings in main.dol's data sections.

A candidate is a NUL-delimited run of printable ASCII and Shift-JIS double-byte
characters. Floats and pointers often decode as kanji by accident, so a run is
kept only if it contains at least two kana / full-width characters, or at
least six CJK characters and no stray ASCII letters.

Translations of the results live in docs/japanese_text.md.

Usage:
  python3 tools/dol_sjis.py [--version GLME01]
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RUN_RE = re.compile(rb"(?:[\x20-\x7e]|[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc])+")


def is_japanese(text: str) -> bool:
    kana = sum(1 for c in text if 0x3040 <= ord(c) <= 0x30FF or 0xFF01 <= ord(c) <= 0xFF9F)
    cjk = sum(1 for c in text if 0x4E00 <= ord(c) <= 0x9FFF or 0x3000 <= ord(c) <= 0x303F)
    if kana >= 2:
        return True
    return cjk >= 6 and not re.search(r"[A-Za-z]", text)


def scan(dol: Dol):
    for start, size in dol.data_ranges():
        blob = dol.read(start, size)
        for m in RUN_RE.finditer(blob):
            if m.start() and blob[m.start() - 1] != 0 and (start + m.start()) % 4:
                continue
            if m.end() < len(blob) and blob[m.end()] != 0:
                continue
            try:
                text = m.group().decode("shift_jis")
            except UnicodeDecodeError:
                continue
            if is_japanese(text):
                yield start + m.start(), text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", default="GLME01")
    args = ap.parse_args()
    for addr, text in scan(Dol(ROOT / f"orig/{args.version}/sys/main.dol")):
        print(f"{addr:08X}\t{text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
