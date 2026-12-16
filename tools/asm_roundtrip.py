#!/usr/bin/env python3
"""Rebuild main.dol purely from the generated disassembly.

The normal `ninja` build links objects that decomp-toolkit splits directly out
of the original DOL. This script proves the *disassembly itself* is complete:
it assembles every build/<VERSION>/asm/*.s file with GNU as, links the results
with the original linker script, converts to a DOL and checks the SHA-1.

Run `ninja` first so the asm, tools and linker script exist.
"""

import argparse
import hashlib
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="GLME01")
    parser.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 4)
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    os.chdir(root)
    build = Path("build") / args.version
    asm_dir = build / "asm"
    out_dir = build / "asm_obj"
    out_dir.mkdir(parents=True, exist_ok=True)

    ninja = Path("build.ninja").read_text()
    m = re.search(
        rf"build {re.escape(str(build))}/main\.elf: link \$\n(.*?)\n\s*ldflags",
        ninja,
        re.S,
    )
    if not m:
        sys.exit("Could not find the link step in build.ninja; run configure.py and ninja first.")
    objs = re.findall(r"(\S+\.o)", m.group(1))

    gnu_as = Path("build/binutils/powerpc-eabi-as")
    dtk = Path("build/tools/dtk")
    asflags = [
        "-mgekko",
        "--strip-local-absolute",
        "-I", "include",
        "-I", str(build / "include"),
        "--defsym", "BUILD_VERSION=0",
    ]

    def unit_path(obj: str) -> Path:
        # Units can live in subfolders (e.g. obj/auto/tu_X.o); keep that layout.
        p = Path(obj)
        try:
            return p.relative_to(build / "obj").with_suffix("")
        except ValueError:
            return Path(p.stem)

    def assemble(obj: str) -> str:
        rel = unit_path(obj)
        src = asm_dir / f"{rel}.s"
        dst = out_dir / f"{rel}.o"
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not src.exists():
            return f"missing asm for {obj}"
        r = subprocess.run([str(gnu_as), *asflags, "-o", str(dst), str(src)], capture_output=True, text=True)
        if r.returncode:
            return f"{src}: {r.stderr.strip()[:500]}"
        r = subprocess.run([str(dtk), "elf", "fixup", str(dst), str(dst)], capture_output=True, text=True)
        if r.returncode:
            return f"fixup {dst}: {r.stderr.strip()[:500]}"
        return ""

    with ThreadPoolExecutor(args.jobs) as pool:
        errors = [e for e in pool.map(assemble, objs) if e]
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Assembled {len(objs)} files")

    elf = build / "asm_main.elf"
    dol = build / "asm_main.dol"
    new_objs = [str(out_dir / f"{unit_path(o)}.o") for o in objs]
    rsp = build / "asm_main.elf.rsp"
    rsp.write_text(" ".join(new_objs))
    link = [
        "build/tools/wibo", "build/compilers/GC/1.3.2/mwldeppc.exe",
        "-fp", "hardware", "-nodefaults",
        "-lcf", str(build / "ldscript.lcf"),
        "-o", str(elf), f"@{rsp}",
    ]
    r = subprocess.run(link, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        return 1
    subprocess.run([str(dtk), "elf2dol", str(elf), str(dol)], check=True)

    expected = Path(f"config/{args.version}/build.sha1").read_text().split()[0]
    actual = hashlib.sha1(dol.read_bytes()).hexdigest()
    if actual == expected:
        print(f"{dol}: OK (matches {expected})")
        return 0
    print(f"{dol}: MISMATCH (got {actual}, expected {expected})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
