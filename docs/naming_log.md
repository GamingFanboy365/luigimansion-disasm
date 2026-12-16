# Naming log

Evidence for names assigned by hand (not by a tool). Automated passes are
documented in the tool's own docstring:

- `tools/rtti_names.py` — `__vt__*` / `__RTTI__*` from in-binary class names
- `tools/ctor_dtor_names.py` — `__dt__*Fv` / argument-less `__ct__*Fv`

**Sources kept out.** This repo is CC0 and clean-room. Names never come from
other Luigi's Mansion decompilations, or from GPL sources such as the Dolphin
emulator's signature database (`totaldb.dsy`) or its code. Running Dolphin to
watch the game is fine; copying its data or code into the repo is not.

| Address | Name | Evidence |
|---|---|---|
| `801CE904` | `__dl__FPv` | Called after the `extsh.` flag test in 188 destructors of unrelated classes. Looks up the owning heap from the root heap and calls its virtual free. |
| `801CE704` | `__nw__FUl` | Called as `li r3, sizeof(T); bl; mr. rX, r3` in 284 places before vtables are stored into the result. Takes only a size, allocates from the current heap with alignment 4. |
| `801CE74C` | `__nw__FUli` | Same as above but forwards `r4` as alignment. |
| `801CE798` | `__nw__FUlP7JKRHeapi` | Takes (size, heap, alignment); uses `heap` if non-null, otherwise the current heap. |
| `804D94F4` | `sCurrentHeap__7JKRHeap` | Heap used by the default `operator new` overloads. |
| `804D94F8` | `sRootHeap__7JKRHeap` | Heap searched by `operator delete` to find a pointer's owner. |
| `801E3F90` | `DVDReadAsyncPrio` | Panics with "DVDReadAsync(): specified area is out of the file" and `__FILE__` "dvdfs.c"; takes six arguments (reads `r8`), i.e. the priority variant behind the `DVDReadAsync` macro. |
| `801E4080` | `DVDReadPrio` | Panics with "DVDRead(): specified area is out of the file"; takes five arguments (reads `r7`, the priority). |
| `801E39A0` | `DVDConvertPathToEntrynum` | Takes a path string and returns an index into the FST (`lbl_804D9664`, 12-byte entries), or a negative value; `DVDOpen` uses the result as that index. Shares `dvdfs.c` assert strings. |
| `801E3C80` | `DVDOpen` | Takes (path, file info): on a negative entry number prints "Warning: DVDOpen(): file '%s' was not found under %s." and returns 0; rejects directories; otherwise stores the file's disc offset and length at +0x30/+0x34 and returns 1. Called by game file loaders. |

## GX graphics functions, by registers and arguments

Each was identified from the hardware registers it writes (CP registers through
the FIFO at `0xCC008000`, BP registers through command `0x61`), the GX state
fields it touches, and its argument shapes, then matched against the public
GX API declarations and enum values in the MIT-licensed aurora headers
([GXGeometry.h](https://github.com/encounter/aurora/blob/main/include/dolphin/gx/GXGeometry.h),
[GXGet.h](https://github.com/encounter/aurora/blob/main/include/dolphin/gx/GXGet.h),
[GXEnum.h](https://github.com/encounter/aurora/blob/main/include/dolphin/gx/GXEnum.h),
[GXStruct.h](https://github.com/encounter/aurora/blob/main/include/dolphin/gx/GXStruct.h),
and the other headers in that folder). For example GX_VA_POS = 9, GX_VA_NBT = 25 and
GX_VA_NULL = 0xFF there match the loop bounds and terminators in the code.
Internal helpers (dirty-state flushes, interrupt handlers, register-cache
writers) are left unnamed because their names are not in public headers.

| Address | Name | Evidence |
|---|---|---|
| `801F3240` | `GXSetVtxDesc` | (attr, type): switch over 26 attributes updating the vertex descriptor in GX state. |
| `801F3578` | `GXSetVtxDescv` | Same per-attribute switch, looping over an {attr, type} list until attr 0xFF (GX_VA_NULL). |
| `801F3A3C` | `GXGetVtxDesc` | (attr, *type); called once per attribute by GXGetVtxDescv. |
| `801F3BF0` | `GXGetVtxDescv` | Fills 26 {attr, type} entries, then writes the 0xFF terminator. |
| `801F3CAC` | `GXSetVtxAttrFmt` | (vtxfmt, attr, cnt, type, frac): updates the vertex attribute format tables for one format. |
| `801F4008` | `GXSetVtxAttrFmtv` | (vtxfmt, list): same, over 16-byte {attr, cnt, type, frac} entries until 0xFF. |
| `801F4420` | `GXGetVtxAttrFmt` | (vtxfmt, attr, *cnt, *type, *frac); called by GXGetVtxAttrFmtv. |
| `801F4668` | `GXGetVtxAttrFmtv` | Loops attributes 9..25 (POS..NBT) writing 16-byte entries, then the 0xFF terminator. |
| `801F46DC` | `GXSetArray` | (attr, base, stride): writes CP registers 0xA0+n (physical base) and 0xB0+n (stride); attr 25 (NBT) maps to the normal array. |
| `801F4A90` | `GXSetMisc` | (token, val): token 1 stores the XF flush count, token 2 a display-list save-context flag. |
| `801F4AE8` | `GXFlush` | Flushes dirty state if any, writes 32 zero bytes to the FIFO, then syncs. |
| `801F4B50` | `GXDrawDone` | Writes BP 0x45 (draw done) = 2, flushes, then waits until the finish interrupt handler sets its flag. |
| `801F4F4C` | `GXBegin` | (type, vtxfmt, nverts): flushes dirty state, then writes (type or vtxfmt) and nverts to the FIFO. |
| `801F5338` | `GXSetTexCopySrc` | (left, top, wd, ht): same packing as GXSetDispCopySrc into the texture-copy source registers. |
| `801F543C` | `GXSetTexCopyDst` | (wd, ht, fmt, mipmap): texture copy format switch (Z formats 0x13, 0x26 ...); stores the copy mode used by GXCopyTex. |
| `801F59BC` | `GXCopyDisp` | (dest, clear): issues the EFB-to-XFB copy using the display copy registers. |
| `801F5B2C` | `GXCopyTex` | (dest, clear): issues the EFB-to-texture copy, reading the mode GXSetTexCopyDst stored. |
| `801F5CF4` | `GXInitLightAttn` | (obj, a0, a1, a2, k0, k1, k2): stores six floats at obj+0x10. |
| `801F5D10` | `GXInitLightSpot` | (obj, cutoff, fn): clamps cutoff to (0, 90], takes cos(pi*cutoff/180), 7-way switch over the spot functions. |
| `801F5E90` | `GXInitLightDistAttn` | (obj, ref_dist, ref_brightness, fn): 4-way switch (off, gentle, medium, steep). |
| `801F5F60` | `GXInitLightPos` | (obj, x, y, z) at obj+0x28. |
| `801F5F70` | `GXInitLightDir` | (obj, nx, ny, nz): stores the negated direction at obj+0x34. |
| `801F5F8C` | `GXInitSpecularDir` | (obj, nx, ny, nz): normalises the half-angle vector (-nx, -ny, 1-nz) and stores direction and half-angle. |
| `801F6060` | `GXInitLightColor` | (obj, color): packs RGBA at obj+0xC. |
| `801F6088` | `GXLoadLightObjImm` | (obj, light): maps the light bit (1..0x80) to an index and loads the object into XF light memory. |
| `801F66CC` | `GXGetTexBufferSize` | (width, height, format, mipmap, max_lod): per-format tile-size switch over 0x3D formats. |
| `801F68F0` | `GXInitTexObj` | (obj, data, width, height, format, wrap_s, wrap_t, mipmap): clears the 0x20-byte object and packs the texture mode/image registers; format at obj+0x14. |
| `801F6B44` | `GXInitTexObjCI` | Calls GXInitTexObj, clears a flag bit and stores the TLUT name (9th argument) at obj+0x18. |
| `801F6B8C` | `GXInitTexObjLOD` | (obj, min_filt, mag_filt, min_lod, max_lod, lod_bias, ...): clamps the LOD bias and packs the LOD fields. |
| `801F6D20` | `GXGetTexObjFmt` | Returns obj+0x14, where GXInitTexObj stores the format. |
| `801F6ED0` | `GXLoadTexObj` | (obj, id): calls the texture-region callback, then loads the object into that region. |
| `801F6F24` | `GXInitTlutObj` | (obj, data, format, entries): packs format<<10, physical address>>5 and BP register 0x64. |
| `801F6F6C` | `GXLoadTlut` | (obj, idx): calls the TLUT-region callback, flushes texture state and issues the TLUT load. |
| `801F7418` | `GXSetTevIndirect` | Ten arguments (8 in registers, 2 on the stack) packed into one indirect-TEV stage register. |
| `801F74B4` | `GXSetIndTexMtx` | (mtx_id, offset, scale_exp): switch over matrix ids 1-3, 5-7, 9-11. |
| `801F77E8` | `GXSetIndTexOrder` | (ind_stage, tex_coord, tex_map): 4-way switch over indirect stages. |
| `801F7994` | `GXSetTevIndWarp` | (stage, ind_stage, signed_offsets, replace_mode, matrix_sel): derives bias/wrap and calls GXSetTevIndirect. |
| `801F7C8C` | `GXSetTevColorIn` | (stage, a, b, c, d): fields <<12, <<8, <<4, <<0 in the stage colour-combiner register (state +0x130). |
| `801F7D0C` | `GXSetTevAlphaIn` | (stage, a, b, c, d): fields <<13, <<10, <<7, <<4 in the alpha-combiner register (state +0x170). |
| `801F7D90` | `GXSetTevColorOp` | (stage, op, bias, scale, clamp, out): colour-combiner register (+0x130). |
| `801F7E50` | `GXSetTevAlphaOp` | Same fields in the alpha-combiner register (+0x170). |
| `801F7F10` | `GXSetTevColor` | (id, GXColor): two BP writes to registers 0xE0+2*id / 0xE1+2*id with 8-bit components. |
| `801F7F84` | `GXSetTevColorS10` | (id, GXColorS10): same registers with signed 11-bit components. |
| `801F7FF8` | `GXSetTevKColor` | (id, GXColor): same registers with bit 23 (constant colour) set. |
| `801F9DF8` | `GXBeginDisplayList` | (list, size): flushes dirty state, saves the GX state if the display-list save-context flag (GXSetMisc token 2) is set, and points the CPU FIFO at the caller's buffer. |
| `801F9EC0` | `GXEndDisplayList` | Flushes, restores the CPU FIFO and (if saved) the GX state, and returns the number of bytes written, or 0 on overflow. |
| `801F9F94` | `GXCallDisplayList` | (list, nbytes): flushes dirty state, then writes FIFO command 0x40 (call display list) with the address and size. |
| `801FA004` | `GXSetProjection` | (mtx, type): stores the type and six projection terms (perspective or orthographic, chosen by type) and writes 7 words to XF register 0x1020. |
| `801FA30C` | `GXSetViewportJitter` | (left, top, wd, ht, nearz, farz, field): subtracts half a line from top when field is 0, stores the viewport and writes the XF viewport registers; GXSetViewport calls it with field 1. |

## C library (MSL) functions, by behaviour

Standard C functions recognised from what their code does; the names are the
ISO C library names. The `rand` constants are the example generator given in the C
standard and POSIX ([rand(3) man page](https://sites.uclouvain.be/SystInfo/manpages/man3/rand.3.html)).

| Address | Name | Evidence |
|---|---|---|
| `80204FC0` | `srand` | Stores its argument as the random seed (the variable rand reads). |
| `80204FC8` | `rand` | Seed = seed * 1103515245 + 12345, returns bits 16..30 of the new seed (the ISO C reference generator, RAND_MAX 0x7FFF). |
| `80205130` | `strstr` | (s1, s2): returns s1 if s2 is empty, else scans s1 for the first position where all of s2 matches. |
| `8020519C` | `strrchr` | (s, c): remembers the last position equal to c; returns the terminator's address when c is 0. |
| `80205214` | `strcmp` | (s1, s2): byte compare, with a word-at-a-time path when both pointers share alignment; returns the difference of the first mismatching bytes. |
| `80205338` | `strncat` | (dst, src, n): finds the end of dst, appends at most n bytes, always writes a terminator. |
| `80205384` | `strcat` | (dst, src): finds the end of dst and copies src including its terminator. |
| `802053B0` | `strncpy` | (dst, src, n): copies up to n bytes and pads the rest of n with zeros. |
| `802053F4` | `strcpy` | (dst, src): byte copy, with a word-at-a-time path using the 0xFEFEFEFF/0x80808080 zero-byte test when aligned. |
| `80205D0C` | `fabs` | Single instruction: fabs f1, f1. |
| `80206288` | `cos` | GXInitLightSpot calls it on pi*cutoff/180 to get the spot cosine; emulated, it returns 1.0 at 0 and falls as the argument grows (exact values differ in the emulator, likely because the paired-single quantisation registers it relies on are not initialised there). |
| `8020641C` | `sin` | Same structure as cos (range reduction on the argument, quadrant from the low two bits); emulated, it returns 0.0 at 0 and rises with the argument. |

## Source file hints

Functions that pass a `__FILE__` string to a panic/assert call, so they belong to that
source file. See `docs/tu_boundaries.md` for the TU ranges they fall in.

| File | Functions |
|---|---|
| `ATestData.cpp` | fn_801249C4 |
| `J2DScreen.cpp` | fn_801B145C fn_801B1A3C fn_801B1A80 |
| `JKRAram.cpp` | fn_801D0EE4 fn_801D114C fn_801D123C fn_801D1534 |
| `JKRAramStream.cpp` | fn_801D2420 |
| `JUTPalette.cpp` | fn_801D5C50 |
| `JKRExpHeap.cpp` | fn_801CFB58 fn_801CFE58 |
| `JKRHeap.cpp` | fn_801CE6D0 |
| `Pad.c` | PADSetSamplingRate |
| `character.cpp` | fn_80068F04 |
| `dataselect.cpp` | fn_80049184 |
| `dsp_cardunlock.c` | fn_8019EF40 fn_8019F480 |
| `dvdfs.c` | DVDConvertPathToEntrynum DVDReadAsyncPrio DVDReadPrio DVDPrepareStreamAsync |
| `keyframe.cpp` | fn_8005B2C4 fn_8005B420 |
| `mxic.c` | fn_8019EA60 |
| `readfile.cpp` | fn_80061C94 |
| `s3dmodel.cpp` | fn_80058398 |
| `spark_hmachine.cpp` | fn_80170374 |

## Dolphin SDK cache functions (OSCache), by instruction signature

| Address | Name | Evidence |
|---|---|---|
| `801DB254` | `DCStoreRange` | Range loop of `dcbst` followed by `sc` (sync), between `DCFlushRange` (`dcbf` + `sc`) and `DCFlushRangeNoSync`. |
| `801DB2B8` | `DCZeroRange` | Range loop of `dcbz`. |
| `801DB344` | `__LCEnable` | Flushes, sets the HID2 locked-cache enable bit, maps DBAT at `0xE0000000`, zeroes the locked cache with `dcbz_l`. |
| `801DB410` | `LCEnable` | Wrapper: `OSDisableInterrupts`, `__LCEnable`, restore interrupts. |
| `801DB448` | `LCDisable` | `dcbi` over 0x200 blocks at `0xE0000000`, then clears the HID2 locked-cache bit. |
| `801DB470` | `LCLoadBlocks` | Writes `DMA_U` = main-memory address (`r4`) and `DMA_L` = locked-cache address (`r3`) with `0x12` (load + trigger). |
| `801DB494` | `LCStoreBlocks` | `DMA_U` = main-memory address (`r3`), `DMA_L` = locked-cache address (`r4`) with `0x02` (store + trigger). |
| `801DB4B8` | `LCQueueWait` | Spins until the HID2 DMA queue length is at most the argument. |

## Names from error strings

| Address | Name | Evidence |
|---|---|---|
| `801EA194` | `PADSetSamplingRate` | Panics with `"PADSetSamplingRate: unknown TV format"` in `Pad.c`. |
| `801E4268` | `DVDPrepareStreamAsync` | References three `"DVDPrepareStreamAsync(): ..."` error strings. |

## C++ runtime exception classes, from vtables

Each `std` exception vtable (named from its RTTI) is laid out as
{RTTI, 0, destructor, `what`}, the declaration order of `<exception>` and
`<typeinfo>`. Each destructor stores its own vtable, then `std::exception`'s,
then optionally calls `__dl__FPv`. Each `what` returns its class-name string.

| Address | Name |
|---|---|
| `80200254` | `what__Q23std9exceptionCFv` (returns `"exception"`) |
| `80200B64` / `80200C68` | `__dt__Q23std8bad_castFv` / `what__Q23std8bad_castCFv` |
| `80200BE0` / `80200C5C` | `__dt__Q23std10bad_typeidFv` / `what__Q23std10bad_typeidCFv` |
| `802013F8` / `802020D8` | `__dt__Q23std13bad_exceptionFv` / `what__Q23std13bad_exceptionCFv` |
