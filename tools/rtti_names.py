#!/usr/bin/env python3
"""Name C++ vtables and RTTI records from the class names stored in main.dol.

CodeWarrior lays out a primary vtable as

    { &__RTTI__Class, 0 /* this-offset */, virtual function pointers... }

and the RTTI record as { const char* class_name, base_list_or_0 }. This scans
the initialised data sections for that shape and renames the matching
auto-generated symbols to `__vt__<mangled>` and `__RTTI__<mangled>`.
Each mangled name is checked by round-tripping it through `dtk demangle`.

Usage: python3 tools/rtti_names.py [--version GLME01] [--dry-run]
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cwmangle import mangle_class  # noqa: E402
from dol import Dol  # noqa: E402
from symtab import SymbolTable  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CLASS_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_:<>, *&]*$")


def find_vtables(dol: Dol):
    found = {}
    for start, size in dol.data_ranges():
        for addr in range(start, start + size - 12, 4):
            rtti = dol.u32(addr)
            if dol.u32(addr + 4) != 0 or not rtti:
                continue
            first = dol.u32(addr + 8)
            if not first or not dol.is_text(first):
                continue
            name_ptr = dol.u32(rtti)
            if name_ptr is None:
                continue
            name = dol.cstring(name_ptr)
            if not name or not CLASS_RE.match(name):
                continue
            found[addr] = (rtti, name)
    return found


def demangles_to(dtk: Path, mangled: str, name: str) -> bool:
    out = subprocess.run([str(dtk), "demangle", mangled], capture_output=True, text=True).stdout.strip()
    return out in (f"{name}::__vtable", f"{name.replace('>>', '> >')}::__vtable")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="GLME01")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    dol = Dol(ROOT / "orig" / args.version / "sys" / "main.dol")
    table = SymbolTable(ROOT / "config" / args.version / "symbols.txt")
    dtk = ROOT / "build" / "tools" / "dtk"

    vtables = find_vtables(dol)
    names_seen = {}
    for addr, (rtti, name) in vtables.items():
        names_seen.setdefault(name, []).append(addr)

    renamed = skipped = 0
    for addr, (rtti, name) in sorted(vtables.items()):
        if len(names_seen[name]) > 1:
            print(f"skip duplicate class name {name}")
            skipped += 1
            continue
        mangled = mangle_class(name)
        if not demangles_to(dtk, f"__vt__{mangled}", name):
            print(f"skip {name}: mangling check failed ({mangled})")
            skipped += 1
            continue
        a = table.rename(addr, f"__vt__{mangled}")
        b = table.rename(rtti, f"__RTTI__{mangled}")
        renamed += a + b
    print(f"{len(vtables)} vtables found, {renamed} symbols renamed, {skipped} skipped")
    if not args.dry_run:
        table.save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
