#!/usr/bin/env python3
"""List Japanese (Shift-JIS) text runs in the disc data files.

Walks an extracted disc tree (the "files/" folder of a GameCube image) and
opens every file with the repo's own decoders: Yay0 (.szp) data is
decompressed and RARC archives (.arc, .szp, nested archives) are walked member
by member. Every byte buffer is then scanned for runs of valid Shift-JIS
characters (ASCII, half-width katakana and assigned JIS X 0208 double-byte
characters).

Model, texture, collision and audio data decode as Shift-JIS surprisingly
often, so a run is only reported when it reads like Japanese:
  * it has at least --min-kana distinct hiragana/katakana characters and a
    stretch of at least three distinct double-byte text characters in a row
    (a run with fewer kana is accepted only if it is delimited, has no rare
    characters, holds a word of two or more level-1 kanji and is multi-line,
    mostly ASCII text, like a kanji note in a script);
  * no half-width katakana (single bytes 0xA1-0xDF, common in binary);
  * no rare characters (level-2 kanji, Greek, Cyrillic, box drawing) in
    short runs, at most one in ten double-byte characters in long ones;
  * no "orphan" small kana, prolonged-sound mark or voicing mark (these only
    follow a kana, or a kanji for small tsu, in real text) and no kana or
    kanji three times in a row; long runs may have one such slip per 20 kana;
  * no single double-byte character makes up more than 40% of the run, and
    the codes do not mostly count up by one (a table of u16 values);
  * the run is delimited on both sides (it starts at the start of the data,
    after a NUL or line break, or right after a u8/u16 length prefix, and it
    ends at a NUL, a line break or the end of the data), or it is long
    (--long-kana kana or more).
Leading ASCII noise before the first Japanese character is kept only if it
starts at a NUL, a line break or the start of the data.

Output, one line per run (or, with --lines, per non-ASCII line of a run),
tab-separated:
    ARCHIVE  MEMBER  OFFSET  STRING
ARCHIVE is the path under the disc root, MEMBER is the path inside the archive
("-" for plain files, "a.arc:b/c" for archives nested in archives) and OFFSET
is the hex offset of the run in the decompressed member. Tab, CR and LF inside
a run are shown as \\t, \\r and \\n.

Usage:
  sjis_scan.py DISC_FILES_DIR [--skip NAME] [--summary] [--lines] [--min-kana N]
"""

import argparse
import re
import signal
import sys
from collections import Counter
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent / "formats"))
import rarc  # noqa: E402
import yay0  # noqa: E402

# Single bytes that may appear inside a run.
ASCII_OK = frozenset(range(0x20, 0x7F)) | {0x09, 0x0A, 0x0D}
# Bytes that can never be part of a run (not text, not a lead or trail byte).
HARD_BREAK = re.compile(rb"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\xfd-\xff]")
# Kana, full-width letters, common punctuation or two level-1 kanji: places
# worth a closer look.
SEED = re.compile(rb"\x82[\x4f-\xf1]|\x83[\x40-\x96]|\x81[\x40-\xac]|(?:[\x89-\x97][\x40-\x7e\x80-\xfc]){2}")
# Characters that only follow a kana (small kana, prolonged sound, voicing marks).
SMALL_KANA = set("ぁぃぅぇぉゃゅょゎァィゥェォャュョヮヵヶー゛゜ヽヾゝゞ")
SMALL_TSU = set("っッ")


def dbcs_class(hi: int, lo: int) -> Optional[str]:
    """Classify a double-byte Shift-JIS character; None if not assigned text."""
    if not (0x40 <= lo <= 0xFC) or lo == 0x7F:
        return None
    if hi == 0x81:
        return "punct" if lo <= 0xAC or 0xB8 <= lo <= 0xFC else None
    if hi == 0x82:
        if 0x4F <= lo <= 0x58 or 0x60 <= lo <= 0x79 or 0x81 <= lo <= 0x9A:
            return "wide"  # full-width digits and Latin letters
        if 0x9F <= lo <= 0xF1:
            return "kana"  # hiragana
        return None
    if hi == 0x83:
        if 0x40 <= lo <= 0x96:
            return "kana"  # katakana
        if 0x9F <= lo <= 0xD6:
            return "rare"  # Greek
        return None
    if hi == 0x84:
        return "rare" if lo <= 0xBE else None  # Cyrillic, box drawing
    if 0x88 <= hi <= 0x98:
        if hi == 0x88 and lo < 0x9F:
            return None
        if hi == 0x98 and lo > 0x72:
            return "rare" if lo >= 0x9F else None
        return "kanji"  # level-1 kanji
    if 0x99 <= hi <= 0x9F or 0xE0 <= hi <= 0xEA:
        if hi == 0xEA and lo > 0xA4:
            return None
        return "rare"  # level-2 kanji
    return None


Chars = List[Tuple[str, bytes]]


def runs(data: bytes) -> Iterator[Tuple[int, Chars]]:
    """Yield (offset, [(class, bytes), ...]) for maximal valid Shift-JIS runs."""
    n = len(data)
    i = 0
    start = -1
    chars: Chars = []
    while i <= n:
        width = 0
        cls = None
        if i < n:
            b = data[i]
            if b in ASCII_OK:
                width, cls = 1, "ascii"
            elif 0xA1 <= b <= 0xDF:
                width, cls = 1, "half"
            elif i + 1 < n and (0x81 <= b <= 0x9F or 0xE0 <= b <= 0xEF):
                cls = dbcs_class(b, data[i + 1])
                width = 2 if cls else 0
        if width:
            if start < 0:
                start = i
                chars = []
            chars.append((cls, data[i:i + width]))
            i += width
            continue
        if start >= 0 and any(c != "ascii" for c, _ in chars):
            yield start, chars
        start = -1
        i += 1


def starts_cleanly(data: bytes, off: int, size: int) -> bool:
    """True at the start of data, after a NUL or line break, or after a u8/u16 length prefix."""
    if off == 0 or data[off - 1] in (0x00, 0x0A, 0x0D):
        return True
    if data[off - 1] in (size, size + 1):
        return True
    return off >= 2 and int.from_bytes(data[off - 2:off], "big") in (size, size + 1)


def trim(data: bytes, off: int, chars: Chars) -> Tuple[int, Chars]:
    """Drop leading noise; keep leading ASCII only if the run starts cleanly."""
    clean_start = off == 0 or data[off - 1] in (0x00, 0x0A, 0x0D)
    lead = 0
    while lead < len(chars) and chars[lead][0] in ("half", "ascii"):
        if chars[lead][0] == "ascii" and clean_start:
            break
        lead += 1
    skipped = sum(len(b) for _, b in chars[:lead])
    return off + skipped, chars[lead:]


def kanji_word(text: List[str], kinds: List[str]) -> bool:
    """True if two different kanji stand next to each other."""
    return any(kinds[i] == kinds[i + 1] == "kanji" and text[i] != text[i + 1] for i in range(len(text) - 1))


def looks_japanese(chars: Chars, anchored: bool, min_kana: int, long_kana: int) -> bool:
    """Apply the text tests listed in the module docstring to one run."""
    classes = Counter(c for c, _ in chars)
    if classes["half"]:
        return False
    text = [b.decode("shift_jis", errors="replace") for _, b in chars]
    kinds = [c for c, _ in chars]
    dbcs = [t for t, k in zip(text, kinds) if k != "ascii"]
    kana = [t for t, k in zip(text, kinds) if k == "kana"]
    long_run = len(kana) >= long_kana
    if len(set(kana)) < min_kana and anchored and not classes["rare"] and classes["kanji"] >= 2:
        # Kanji-only notes inside otherwise ASCII text, e.g. "<FLAGON>(38)" + a two-kanji label.
        letters = sum(1 for _, b in chars if b.isalpha())
        if letters >= 2 * len(dbcs) and "\n" in text and kanji_word(text, kinds):
            return True
    if len(set(kana)) < min_kana:
        return False
    if classes["rare"] > (len(dbcs) // 10 if long_run else 0):
        return False
    if Counter(dbcs).most_common(1)[0][1] > 0.4 * len(dbcs):
        return False
    codes = [int.from_bytes(b, "big") for k, b in chars if k != "ascii"]
    steps = sum(1 for a, b in zip(codes, codes[1:]) if b - a == 1)
    if len(codes) > 4 and steps * 2 >= len(codes):
        return False  # a counting sequence of u16 values, not text
    prev = "ascii"
    odd = 0
    best = 0
    stretch: List[str] = []
    for i, (t, k) in enumerate(zip(text, kinds)):
        if t in SMALL_KANA and prev != "kana":
            odd += 1
        elif t in SMALL_TSU and prev not in ("kana", "kanji"):
            odd += 1
        elif k in ("kana", "kanji") and i >= 2 and text[i - 1] == text[i - 2] == t:
            odd += 1
        if k == "ascii":
            stretch = []
        else:
            stretch.append(t)
            best = max(best, len(set(stretch)))
        prev = k
    # Long texts may hold the odd stray mark; short runs must be spotless.
    if best < 3 or odd > (len(kana) // 20 if long_run else 0):
        return False
    return anchored or long_run


def escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("\t", "\\t").replace("\r", "\\r").replace("\n", "\\n")


def split_lines(off: int, raw: bytes) -> Iterator[Tuple[int, str]]:
    """Split a multi-line run; yield (offset, line) for lines that are not plain ASCII."""
    for line in raw.split(b"\n"):
        if any(b >= 0x80 for b in line):
            yield off, line.rstrip(b"\r").decode("shift_jis", errors="replace")
        off += len(line) + 1


def segments(data: bytes) -> Iterator[Tuple[int, int]]:
    """Yield (start, end) of the stretches between hard breaks that contain a seed."""
    end = 0
    for m in SEED.finditer(data):
        if m.start() < end:
            continue
        start = m.start()
        while start > 0 and not HARD_BREAK.match(data, start - 1):
            start -= 1
        brk = HARD_BREAK.search(data, m.end())
        end = brk.start() if brk else len(data)
        yield start, end


def scan_buffer(data: bytes, min_kana: int = 2, long_kana: int = 12) -> Iterator[Tuple[int, bytes]]:
    """Yield (offset, raw Shift-JIS bytes) for each Japanese text run in data."""
    for seg_start, seg_end in segments(data):
        for off, chars in runs(data[seg_start:seg_end]):
            off, chars = trim(data, seg_start + off, chars)
            end = off + sum(len(b) for _, b in chars)
            clean_start = starts_cleanly(data, off, end - off)
            clean_end = end >= len(data) or data[end] in (0x00, 0x0A, 0x0D)
            # Trailing whitespace belongs to the run but not to the reported string.
            while chars and chars[-1][1] in (b"\r", b"\n", b" ", b"\t"):
                clean_end = clean_end or chars[-1][1] in (b"\r", b"\n")
                chars = chars[:-1]
            if chars and looks_japanese(chars, clean_start and clean_end, min_kana, long_kana):
                yield off, b"".join(b for _, b in chars)


def members(data: bytes, prefix: str = "") -> Iterator[Tuple[str, bytes]]:
    """Yield (member path, bytes), descending into Yay0 and nested RARC data."""
    if yay0.is_yay0(data):
        try:
            data = yay0.decompress(data)
        except (ValueError, IndexError):
            pass
    if data[:4] == b"RARC":
        try:
            arc = rarc.Rarc(data)
            entries = list(arc.walk())
        except (ValueError, IndexError):
            entries = None
        if entries is not None:
            for path, e in entries:
                yield from members(arc.read(e), f"{prefix}{path}:")
            return
    yield prefix.rstrip(":") or "-", data


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", type=Path, help="extracted disc 'files' directory")
    ap.add_argument("--skip", action="append", default=["main.dol"],
                    help="file name to skip (repeatable; main.dol is always skipped)")
    ap.add_argument("--min-kana", type=int, default=2, help="distinct kana a run needs (default 2)")
    ap.add_argument("--long-kana", type=int, default=12,
                    help="kana count above which a run need not be NUL/line/length delimited (default 12)")
    ap.add_argument("--summary", action="store_true", help="print run counts per member instead of the runs")
    ap.add_argument("--lines", action="store_true",
                    help="split multi-line runs (script files) and print each non-ASCII line with its own offset")
    args = ap.parse_args()

    totals: List[Tuple[str, str, int]] = []
    for path in sorted(p for p in args.root.rglob("*") if p.is_file()):
        if path.name in args.skip:
            continue
        rel = path.relative_to(args.root).as_posix()
        for member, data in members(path.read_bytes()):
            hits = list(scan_buffer(data, args.min_kana, args.long_kana))
            if args.summary:
                if hits:
                    totals.append((rel, member, len(hits)))
                continue
            for off, raw in hits:
                if args.lines:
                    for line_off, line in split_lines(off, raw):
                        print(f"{rel}\t{member}\t0x{line_off:06X}\t{escape(line)}")
                else:
                    print(f"{rel}\t{member}\t0x{off:06X}\t{escape(raw.decode('shift_jis', errors='replace'))}")
    if args.summary:
        for rel, member, count in totals:
            print(f"{count:6d}  {rel}\t{member}")
        print(f"{sum(t[2] for t in totals):6d}  total in {len(totals)} members")
    return 0


if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
