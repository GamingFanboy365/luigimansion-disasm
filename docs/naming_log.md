# Naming log

Evidence for names assigned by hand (not by a tool). Automated passes are
documented in the tool's own docstring:

- `tools/rtti_names.py` — `__vt__*` / `__RTTI__*` from in-binary class names
- `tools/ctor_dtor_names.py` — `__dt__*Fv` / argument-less `__ct__*Fv`

| Address | Name | Evidence |
|---|---|---|
| `801CE904` | `__dl__FPv` | Called after the `extsh.` flag test in 188 destructors of unrelated classes. Looks up the owning heap from the root heap and calls its virtual free. |
| `801CE704` | `__nw__FUl` | Called as `li r3, sizeof(T); bl; mr. rX, r3` in 284 places before vtables are stored into the result. Takes only a size, allocates from the current heap with alignment 4. |
| `801CE74C` | `__nw__FUli` | Same as above but forwards `r4` as alignment. |
| `801CE798` | `__nw__FUlP7JKRHeapi` | Takes (size, heap, alignment); uses `heap` if non-null, otherwise the current heap. |
| `804D94F4` | `sCurrentHeap__7JKRHeap` | Heap used by the default `operator new` overloads. |
| `804D94F8` | `sRootHeap__7JKRHeap` | Heap searched by `operator delete` to find a pointer's owner. |
