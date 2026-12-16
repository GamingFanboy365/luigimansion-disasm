"""CodeWarrior (GameCube) C++ name mangling helpers.

Only what the naming tools need: class names (including namespaces and
template arguments) and simple builtin/pointer types. Output is verified
against `dtk demangle` by tools/rtti_names.py.
"""

import re
from typing import List

BUILTIN = {
    "void": "v", "bool": "b", "char": "c", "signed char": "Sc", "unsigned char": "Uc",
    "short": "s", "unsigned short": "Us", "int": "i", "unsigned int": "Ui",
    "long": "l", "unsigned long": "Ul", "long long": "x", "unsigned long long": "Ux",
    "float": "f", "double": "d", "wchar_t": "w",
}


def split_top(s: str, sep: str) -> List[str]:
    """Split on `sep` outside of template brackets."""
    out, depth, cur, i = [], 0, "", 0
    while i < len(s):
        c = s[i]
        if c == "<":
            depth += 1
        elif c == ">":
            depth -= 1
        if depth == 0 and s.startswith(sep, i):
            out.append(cur)
            cur = ""
            i += len(sep)
            continue
        cur += c
        i += 1
    out.append(cur)
    return out


def mangle_type(t: str) -> str:
    t = t.strip()
    if t in BUILTIN:
        return BUILTIN[t]
    ptr = ""
    while t.endswith("*") or t.endswith("&"):
        ptr = ("P" if t[-1] == "*" else "R") + ptr
        t = t[:-1].strip()
    if t.startswith("const "):
        return ptr + "C" + mangle_type(t[6:])
    if t in BUILTIN:
        return ptr + BUILTIN[t]
    return ptr + mangle_class(t)


def _component(c: str) -> str:
    m = re.match(r"^([^<]+)<(.*)>$", c)
    if m:
        args = ",".join(mangle_type(a) for a in split_top(m.group(2), ","))
        c = f"{m.group(1)}<{args}>"
    return f"{len(c)}{c}"


def mangle_class(name: str) -> str:
    """`Koga::EnManager` -> `Q24Koga9EnManager`, `TParamT<long>` -> `10TParamT<l>`."""
    parts = split_top(name, "::")
    if len(parts) == 1:
        return _component(parts[0])
    return f"Q{len(parts)}" + "".join(_component(p) for p in parts)
