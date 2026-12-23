#!/usr/bin/env python3
"""Disassembly progress tracker.

Reads only the committed config (symbols.txt / splits.txt), so it works
without the game disc. Three metrics, all measured in bytes:

  Code     bytes of .init/.text functions that have a real name
           (anything other than the auto-generated `fn_XXXXXXXX`).
  Data     bytes of data objects (.rodata, .data, .bss, .sdata, ...) that
           have a real name. Objects that need no name are counted as
           done: string literals typed by the analyser, switch jump tables,
           exception-table entries (@etb_/@eti_), and the number constants
           of .sdata2 (a literal such as 0.5 in the source has no name).
  Splits   bytes of all sections that sit inside a named translation unit
           in splits.txt (dtk's own `auto_*` splits do not count). Units
           named `auto/core_*` are the certain middle part of a file whose
           exact ends are unknown (tools/tu_cores.py); they count too, and
           the README states their share.

Overall = 50% Code + 30% Data + 20% Splits.

Usage:
  python3 tools/progress.py              # print a summary
  python3 tools/progress.py --readme     # also rewrite the README block
  python3 tools/progress.py --json out.json
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent

CODE_SECTIONS = {".init", ".text"}
CORE_PREFIX = "auto/core_"
DATA_PREFIX = "auto/data_"  # one file by its data alone, no code of it known
WEIGHTS = {"code": 0.5, "data": 0.3, "splits": 0.2}
OTHER_VERSIONS = ("GLMJ01",)  # listed under the main version in README.md

SYMBOL_RE = re.compile(
    r"^(?P<name>\S+) = (?P<section>[^:]+):0x(?P<addr>[0-9A-Fa-f]+); // (?P<attrs>.*)$"
)
SPLIT_FILE_RE = re.compile(r"^(?P<path>\S.*):\s*(?:\S.*)?$")
SPLIT_SECTION_RE = re.compile(
    r"^\s+(?P<section>\S+)\s+start:0x(?P<start>[0-9A-Fa-f]+)\s+end:0x(?P<end>[0-9A-Fa-f]+)"
)


def parse_symbols(path: Path) -> List[dict]:
    symbols = []
    for line in path.read_text().splitlines():
        m = SYMBOL_RE.match(line)
        if not m:
            continue
        attrs = m.group("attrs")
        size_m = re.search(r"size:0x([0-9A-Fa-f]+)", attrs)
        type_m = re.search(r"type:(\w+)", attrs)
        data_m = re.search(r"data:(\w+)", attrs)
        symbols.append(
            {
                "name": m.group("name"),
                "section": m.group("section"),
                "addr": int(m.group("addr"), 16),
                "size": int(size_m.group(1), 16) if size_m else 0,
                "type": type_m.group(1) if type_m else "",
                "data": data_m.group(1) if data_m else "",
            }
        )
    return symbols


def parse_splits(path: Path) -> List[Tuple[str, int, int]]:
    """Return (unit, start, end) ranges for named (non-auto) units."""
    ranges = []
    unit = None
    for line in path.read_text().splitlines():
        if not line.strip() or line.startswith("Sections:"):
            if line.startswith("Sections:"):
                unit = None
            continue
        if not line[0].isspace():
            m = SPLIT_FILE_RE.match(line)
            unit = m.group("path") if m else None
            continue
        if unit is None:
            continue
        m = SPLIT_SECTION_RE.match(line)
        if m:
            ranges.append((unit, int(m.group("start"), 16), int(m.group("end"), 16)))
    return [r for r in ranges if not Path(r[0]).name.startswith("auto_")]


def is_auto_function(name: str) -> bool:
    return name.startswith("fn_")


def needs_no_name(sym: dict) -> bool:
    n = sym["name"]
    return (
        n.startswith("@etb_")
        or n.startswith("@eti_")
        or n.startswith("jumptable_")
        or n == "@wstringBase0"
        or sym["data"] in ("string", "wstring", "string_table", "wstring_table")
        # Compiler-made pool of numbers of at most 8 bytes, only ever read.
        or (sym["section"] == ".sdata2" and is_auto_data(n) and sym["size"] <= 8)
    )


def is_auto_data(name: str) -> bool:
    return name.startswith("lbl_") or name.startswith("@")


def calculate(version: str) -> Dict:
    cfg = ROOT / "config" / version
    symbols = parse_symbols(cfg / "symbols.txt")
    splits = parse_splits(cfg / "splits.txt")

    code_total = code_done = 0
    fn_total = fn_done = 0
    data_total = data_done = 0
    obj_total = obj_done = 0
    all_total = split_done = core_done = data_unit_done = 0

    def split_of(addr: int):
        return next((name for name, start, end in splits if start <= addr < end), None)

    for sym in symbols:
        size = sym["size"]
        if size == 0 or sym["type"] == "label" or sym["name"].startswith("gap_"):
            continue
        all_total += size
        unit = split_of(sym["addr"])
        if unit is not None:
            split_done += size
            if unit.startswith(CORE_PREFIX):
                core_done += size
            elif unit.startswith(DATA_PREFIX):
                data_unit_done += size
        if sym["section"] in CODE_SECTIONS:
            if sym["type"] != "function":
                continue
            code_total += size
            fn_total += 1
            if not is_auto_function(sym["name"]):
                code_done += size
                fn_done += 1
        else:
            data_total += size
            obj_total += 1
            if needs_no_name(sym) or not is_auto_data(sym["name"]):
                data_done += size
                obj_done += 1

    def pct(a: int, b: int) -> float:
        return 100.0 * a / b if b else 100.0

    result = {
        "version": version,
        "code": {"done": code_done, "total": code_total, "functions_done": fn_done,
                 "functions_total": fn_total, "percent": pct(code_done, code_total)},
        "data": {"done": data_done, "total": data_total, "objects_done": obj_done,
                 "objects_total": obj_total, "percent": pct(data_done, data_total)},
        "splits": {"done": split_done, "total": all_total, "units": len({u for u, _, _ in splits}),
                   "cores": len({u for u, _, _ in splits if u.startswith(CORE_PREFIX)}), "core_percent": pct(core_done, all_total),
                   "data_units": len({u for u, _, _ in splits if u.startswith(DATA_PREFIX)}),
                   "data_unit_percent": pct(data_unit_done, all_total),
                   "percent": pct(split_done, all_total)},
    }
    result["overall"] = sum(result[k]["percent"] * w for k, w in WEIGHTS.items())
    return result


def badge(label: str, percent: float) -> str:
    color = (
        "brightgreen" if percent >= 90 else
        "green" if percent >= 60 else
        "yellow" if percent >= 30 else
        "orange" if percent >= 10 else "red"
    )
    text = f"{percent:.2f}%25"
    return f"![{label}](https://img.shields.io/badge/{label.replace(' ', '%20')}-{text}-{color})"


def bar(percent: float, width: int = 30) -> str:
    filled = round(width * percent / 100)
    return "█" * filled + "░" * (width - filled)


def render_markdown(r: Dict) -> str:
    c, d, s = r["code"], r["data"], r["splits"]
    lines = [
        " ".join([
            badge("Overall", r["overall"]),
            badge("Code", c["percent"]),
            badge("Data", d["percent"]),
            badge("Splits", s["percent"]),
        ]),
        "",
        f"**Overall: {r['overall']:.2f}%** `{bar(r['overall'])}`",
        "",
        "| Metric | Progress | Detail |",
        "|---|---|---|",
        f"| Code (functions named) | {c['percent']:.2f}% | {c['functions_done']:,} / {c['functions_total']:,} functions, "
        f"{c['done']:,} / {c['total']:,} bytes |",
        f"| Data (objects named or typed) | {d['percent']:.2f}% | {d['objects_done']:,} / {d['objects_total']:,} objects, "
        f"{d['done']:,} / {d['total']:,} bytes |",
        f"| Splits (in a named source file) | {s['percent']:.2f}% | {s['units']:,} units, "
        f"{s['done']:,} / {s['total']:,} bytes |",
        "",
        "_Overall = 50% Code + 30% Data + 20% Splits. Generated by `tools/progress.py`._",
        "",
        "Text strings, jump tables, exception tables and plain number constants count as",
        "done, because they have no name to find. Number constants count since December",
        "2026; before that, Data for `GLME01` stood at 99.46%. Most names are our own",
        "descriptions, not the original ones.",
        "",
        f"Of the {s['units']} units, {s['units'] - s['cores'] - s['data_units']} have both ends of their code placed; they make up "
        f"{s['percent'] - s['core_percent'] - s['data_unit_percent']:.2f} points of Splits. "
        f"Another {s['cores']}",
        f"are \"cores\" ({s['core_percent']:.2f} points), counted since December 2026: the certain middle "
        "part of a file",
        f"whose exact ends are unknown. The last {s['data_units']} ({s['data_unit_percent']:.2f} points) hold only data that is provably one",
        "file; whether that file also has code is not known. A unit can still hold more than one source file. See",
        "[docs/tu_data_ranges.md](docs/tu_data_ranges.md) and",
        "[docs/tu_boundaries.md](docs/tu_boundaries.md).",
    ]
    return "\n".join(lines)


def render_others(results) -> str:
    lines = ["", "Other versions:", "", "| Version | Overall | Code | Data | Splits |", "|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| `{r['version']}` | {r['overall']:.2f}% | " + " | ".join(
            f"{r[k]['percent']:.2f}%" for k in ("code", "data", "splits")) + " |")
    return "\n".join(lines) if results else ""


def update_readme(markdown: str) -> None:
    readme = ROOT / "README.md"
    text = readme.read_text()
    start, end = "<!-- progress:start -->", "<!-- progress:end -->"
    if start not in text or end not in text:
        sys.exit("README.md is missing the progress markers")
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    readme.write_text(f"{before}{start}\n{markdown}\n{end}{after}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Disassembly progress tracker")
    parser.add_argument("--version", default="GLME01")
    parser.add_argument("--readme", action="store_true", help="rewrite the progress block in README.md")
    parser.add_argument("--json", type=Path, help="write the raw numbers to this JSON file")
    args = parser.parse_args()

    r = calculate(args.version)
    c, d, s = r["code"], r["data"], r["splits"]
    print(f"{args.version} disassembly progress")
    print(f"  Overall: {r['overall']:6.2f}%  {bar(r['overall'])}")
    print(f"  Code:    {c['percent']:6.2f}%  {c['functions_done']}/{c['functions_total']} functions named")
    print(f"  Data:    {d['percent']:6.2f}%  {d['objects_done']}/{d['objects_total']} objects named or typed")
    print(f"  Splits:  {s['percent']:6.2f}%  {s['units']} named units")
    if args.json:
        args.json.write_text(json.dumps(r, indent=2) + "\n")
    if args.readme:
        others = [calculate(v) for v in OTHER_VERSIONS if v != args.version]
        update_readme(render_markdown(r) + "\n" + render_others(others))
        print("README.md updated")


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    main()
