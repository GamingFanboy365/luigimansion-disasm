#!/usr/bin/env python3
"""Name C++ constructors and destructors from vtable stores.

Works on the generated asm (run `ninja` first) after tools/rtti_names.py has
named the vtables.

Destructor (`__dt__<Class>Fv`): CodeWarrior destructors take (this, short
flag). They null-check `this`, store the class's own vtable first, then
the vtables of each base in turn, and finally test the flag with `extsh.`
and call operator delete. A function is named only if
  * it has that shape,
  * the vtables it stores at the vptr offset are the class followed by
    its RTTI ancestors, and
  * the function appears in that class's own vtable (virtual dtor).

Constructor (`__ct__<Class>Fv`): stores base vtables first and its own
vtable last, into the incoming `this`, and returns `this`. Since the mangled
name includes the parameter list, only constructors that read none of
r4-r10/f1-f8 before writing them are named, and only when exactly one
such function exists for the class.

Usage: python3 tools/ctor_dtor_names.py [--version GLME01] [--dry-run] [-v]
"""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asmparse import load_functions  # noqa: E402
from dol import Dol  # noqa: E402
from symtab import SymbolTable, is_auto  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

NO_WRITE = re.compile(r"^(st|cmp|b|mt|tw|dcb|icb|sync|isync|eieio|crclr|crset|crxor|mtfsf)")
REG = re.compile(r"\b([rf]\d{1,2})\b")
ARG_REGS = {f"r{i}" for i in range(4, 11)} | {f"f{i}" for i in range(1, 9)}
VOLATILE = {f"r{i}" for i in [0] + list(range(3, 13))} | {f"f{i}" for i in range(0, 14)}


def written_reg(insn):
    if NO_WRITE.match(insn.mn) or not insn.ops:
        return None
    m = REG.fullmatch(insn.ops[0])
    return m.group(1) if m else None


def read_regs(insn):
    ops = insn.ops if NO_WRITE.match(insn.mn) else insn.ops[1:]
    out = []
    for o in ops:
        out += REG.findall(o.split("@")[0])
    return out


def analyse(fn):
    """Return (vt_stores, info) where vt_stores is [(class_symbol, offset)] into `this`."""
    this = {"r3"}
    flag_regs = {"r4"}
    vtregs = {}
    stores = []
    seen_call = False
    extsh_flag = False
    call_after_extsh = False
    read_before_write = set()
    written = set()
    call_sites = []
    for ins in fn.insns:
        # Argument usage (linear approximation).
        for r in read_regs(ins):
            if r not in written:
                read_before_write.add(r)
        if ins.mn == "bl":
            call_sites.append((ins.ops[0], ARG_REGS - written))
            if extsh_flag:
                call_after_extsh = True
            seen_call = True
            this.discard("r3")
            flag_regs.discard("r4")
            for r in VOLATILE:
                vtregs.pop(r, None)
            written |= VOLATILE
            continue
        w = written_reg(ins)
        # Track copies of incoming this / flag.
        if ins.mn in ("mr", "mr.") or (ins.mn in ("or", "or.") and len(ins.ops) == 3 and ins.ops[1] == ins.ops[2]) \
                or (ins.mn == "addi" and len(ins.ops) == 3 and ins.ops[2] in ("0x0", "0")):
            src = ins.ops[1]
            if src in this:
                this.add(w)
            elif w in this:
                this.discard(w)
            if src in flag_regs:
                flag_regs.add(w)
            elif w in flag_regs:
                flag_regs.discard(w)
            vtregs.pop(w, None)
            written.add(w)
            continue
        if ins.mn == "extsh." and len(ins.ops) == 2 and ins.ops[1] in flag_regs:
            extsh_flag = True
        if ins.mn == "addi" and len(ins.ops) == 3 and ins.ops[2].startswith("__vt__") and ins.ops[2].endswith("@l"):
            vtregs[w] = ins.ops[2][:-2]
            if w in this:
                this.discard(w)
            written.add(w)
            continue
        if ins.mn == "stw" and len(ins.ops) == 2:
            m = re.match(r"^(-?0x[0-9a-fA-F]+|\d+)\((r\d+)\)$", ins.ops[1])
            if m and m.group(2) in this and ins.ops[0] in vtregs:
                stores.append((vtregs[ins.ops[0]], int(m.group(1), 0)))
        if w:
            vtregs.pop(w, None)
            if w in this and ins.mn not in ("mr", "mr."):
                this.discard(w)
            flag_regs.discard(w)
            written.add(w)
    returns_this = False
    for ins in reversed(fn.insns[:-1]):
        if written_reg(ins) == "r3":
            returns_this = ins.mn in ("mr", "or", "addi") and ins.ops[1] in this
            break
    else:
        returns_this = "r3" in this
    return stores, {
        "dtor_shape": extsh_flag and call_after_extsh,
        "live_in": read_before_write & ARG_REGS,
        "call_sites": call_sites,
        "returns_this": returns_this,
        "called": seen_call,
    }


def rtti_ancestors(dol: Dol, table: SymbolTable):
    """Map vtable symbol -> set of ancestor vtable symbols (via RTTI base lists)."""
    by_addr = {s.addr: s.name for s in table.symbols}
    rtti_to_vt = {}
    vt_to_rtti = {}
    for s in table.symbols:
        if s.name.startswith("__vt__"):
            rtti = dol.u32(s.addr)
            vt_to_rtti[s.name] = rtti
            rtti_to_vt[rtti] = s.name
    parents = {}
    for vt, rtti in vt_to_rtti.items():
        bases = dol.u32(rtti + 4) if rtti else 0
        ps = []
        while bases:
            b = dol.u32(bases)
            if not b:
                break
            if b in rtti_to_vt:
                ps.append(rtti_to_vt[b])
            bases += 8
        parents[vt] = ps
    del by_addr
    return parents


def vtable_entries(dol: Dol, table: SymbolTable, vt_name: str):
    sym = next(s for s in table.symbols if s.name == vt_name)
    return {dol.u32(sym.addr + off) for off in range(8, max(sym.size, 12), 4)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="GLME01")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    dol = Dol(ROOT / "orig" / args.version / "sys" / "main.dol")
    table = SymbolTable(ROOT / "config" / args.version / "symbols.txt")
    fns = load_functions(ROOT / "build" / args.version / "asm")
    parents = rtti_ancestors(dol, table)

    def ancestors(vt):
        out, todo = set(), list(parents.get(vt, []))
        while todo:
            p = todo.pop()
            if p not in out:
                out.add(p)
                todo += parents.get(p, [])
        return out

    results = {addr: analyse(fn) for addr, fn in fns.items()}
    name_to_addr = {fn.name: addr for addr, fn in fns.items()}

    # Propagate argument registers through calls: a register passed through
    # untouched to a callee that reads it is an argument of the caller too.
    live_in = {addr: set(info["live_in"]) for addr, (_, info) in results.items()}
    changed = True
    while changed:
        changed = False
        for addr, (_, info) in results.items():
            for callee, unwritten in info["call_sites"]:
                c = name_to_addr.get(callee)
                if c is None:
                    continue
                extra = (live_in[c] & unwritten) - live_in[addr]
                if extra:
                    live_in[addr] |= extra
                    changed = True

    dtors = defaultdict(list)
    ctors = defaultdict(list)
    for addr, fn in fns.items():
        if not is_auto(fn.name):
            continue
        stores, info = results[addr]
        info["uses_args"] = bool(live_in[addr])
        if not stores:
            continue
        vptr_off = stores[0][1]
        chain = [vt for vt, off in stores if off == vptr_off]
        if info["dtor_shape"]:
            cls = chain[0]
            if all(v in ancestors(cls) for v in chain[1:]) and addr in vtable_entries(dol, table, cls):
                dtors[cls].append(addr)
        elif not info["uses_args"] and info["returns_this"]:
            cls = chain[-1]
            if all(v in ancestors(cls) for v in chain[:-1]):
                ctors[cls].append(addr)

    renamed = 0
    for kind, found in (("dt", dtors), ("ct", ctors)):
        for vt, addrs in sorted(found.items()):
            mangled = vt[len("__vt__"):]
            if len(addrs) != 1:
                if args.verbose:
                    print(f"skip {kind} {mangled}: {len(addrs)} candidates")
                continue
            name = f"__{kind}__{mangled}Fv"
            if table.rename(addrs[0], name, types=("function",)):
                renamed += 1
                if args.verbose:
                    print(f"{addrs[0]:08X} {name}")
    print(f"destructor candidates: {len(dtors)}, constructor candidates: {len(ctors)}, renamed: {renamed}")
    if not args.dry_run:
        table.save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
