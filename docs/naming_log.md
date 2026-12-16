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

## Descriptive names (ours, not the original names)

The game's own function names are not in the binary. For game and JSystem
functions whose purpose is established, we use **descriptive names of our own**
in a `Subsystem_Action` style (for example `Txp_Play`, `RoomBin_Load`,
`J3DAnmKeyLoader_ReadANK1`). They are not the original names and must not be
cited as such. Each one points to the document holding the evidence for what
the function does. Names proven to be original (SDK headers, RTTI, strings)
are listed in the sections above.

| Address | Name | Evidence |
|---|---|---|
| `8002B7BC` | `EventMgr_Update` | event_scripts.md: builds /Event/event%02d.szp from the event number, mounts it, loads it and runs the script each frame |
| `80065DDC` | `EvtScr_Load` | event_scripts.md: takes the first /text file as the script and the first /message file as messages |
| `80065F7C` | `EvtScr_Run` | event_scripts.md: runs the interpreter on the global context; returns 1 when the script ends |
| `8006385C` | `EvtScr_Interpret` | event_scripts.md: the tag interpreter (131 tags), one call per frame |
| `80063688` | `EvtScr_ResetContext` | event_scripts.md: resets window, states, cancel flag and the 256 script flags |
| `80065DA4` | `EvtScr_Clear` | event_scripts.md: clears the script and message pointers at event teardown |
| `801C3CC0` | `J3DModelLoader_SelectByMagic` | format_j3d.md: picks the v21/v26 loader vtable from the J3D2bmd2/bmd3 magic |
| `801C3DC4` | `J3DModelLoader_Load` | format_j3d.md: shared load loop over the chunks, dispatching on the tag |
| `801C3FD4` | `J3DModelLoader_ReadINF1` | format_j3d.md: INF1 chunk (flags, matrix calculator type, hierarchy) |
| `801C4198` | `J3DModelLoader_ReadVTX1` | format_j3d.md: VTX1 chunk (vertex format and arrays) |
| `801C4320` | `J3DModelLoader_ReadEVP1` | format_j3d.md: EVP1 chunk (envelopes) |
| `801C43B0` | `J3DModelLoader_ReadDRW1` | format_j3d.md: DRW1 chunk (draw matrix table) |
| `801C4B30` | `J3DModelLoader_ReadTEX1` | format_j3d.md: TEX1 chunk (BTI headers and names) |
| `801C0894` | `J3DMat_CountUniqueEntries` | format_j3d.md: counts distinct material entries (first i with remap[i] < i) |
| `801C3444` | `J3DMat2_GetTexNo` | format_j3d.md: MAT2 texture-number accessor (stride 0x138) |
| `801C5574` | `J3DAnmLoader_Load` | format_j3d_anim.md: checks J3D1 and dispatches on bck1/bpk1/btk1/brk1 (key) or bca1/bpa1/btp1/bla1 (full) |
| `801C5F84` | `J3DAnmKeyLoader_v15_Load` | format_j3d_anim.md: slot 2 of __vt__19J3DAnmKeyLoader_v15; chunk loop on ANK1/TTK1/PAK1/CLK1/TRK1 |
| `801C5BF8` | `J3DAnmFullLoader_v15_Load` | format_j3d_anim.md: slot 2 of __vt__20J3DAnmFullLoader_v15 |
| `801C608C` | `J3DAnmKeyLoader_ReadANK1` | format_j3d_anim.md: ANK1 header into J3DAnmTransformKey |
| `801C6128` | `J3DAnmKeyLoader_ReadTTK1` | format_j3d_anim.md: TTK1 header into J3DAnmTextureSRTKey |
| `801C631C` | `J3DAnmKeyLoader_ReadPAK1` | format_j3d_anim.md: PAK1 header into J3DAnmColorKey |
| `801C6424` | `J3DAnmKeyLoader_ReadCLK1` | format_j3d_anim.md: CLK1 (cluster) header |
| `801C6490` | `J3DAnmKeyLoader_ReadTRK1` | format_j3d_anim.md: TRK1 header into J3DAnmTevRegKey |
| `801C84BC` | `J3DAnmTransformKey_CalcTransform` | format_j3d_anim.md: joint transform at a frame (virtual slot 4) |
| `801CA69C` | `J3DAnmTransform_GetTransform` | format_j3d_anim.md: calls the transform slot with the current frame |
| `801CA398` | `J3DAnm_InterpKeyF32` | format_j3d_anim.md: binary key search and Hermite on f32 tables |
| `801CA06C` | `J3DAnm_InterpKeyS16` | format_j3d_anim.md: the same on s16 tables |
| `801CDF34` | `J3D_Hermite` | format_j3d_anim.md: cubic Hermite (constants 1, 2, 3, -2) |
| `801C89A8` | `J3DAnmTextureSRTKey_CalcTransform` | format_j3d_anim.md: texture-matrix SRT at a frame |
| `801C8C6C` | `J3DAnmTextureSRTKey_CalcPostTransform` | format_j3d_anim.md: post texture-matrix SRT at a frame |
| `801C9460` | `J3DAnmColorKey_GetColor` | format_j3d_anim.md: material colour at a frame, clamped 0..255 |
| `801C98D0` | `J3DAnmTevRegKey_GetTevColor` | format_j3d_anim.md: TEV colour register at a frame, clamped -1024..1023 |
| `801C9C2C` | `J3DAnmTevRegKey_GetKColor` | format_j3d_anim.md: konst colour at a frame, clamped 0..255 |
| `801C97AC` | `J3DAnmTextureSRTKey_BindByName` | format_j3d_anim.md: btk material lookup by name |
| `801C9080` | `J3DAnmColorKey_BindByName` | format_j3d_anim.md: bpk material lookup by name |
| `801C9F78` | `J3DAnmTevRegKey_BindByName` | format_j3d_anim.md: brk material lookup by name |
| `801C6E54` | `J3DMatAnm_AttachTexSRT` | format_j3d_anim.md: attaches btk entries to texture-matrix slots |
| `801C6DB0` | `J3DMatAnm_AttachColor` | format_j3d_anim.md: attaches bpk entries to the material-colour slot |
| `801C7058` | `J3DMatAnm_AttachTevReg` | format_j3d_anim.md: attaches brk entries to TEV and konst colour slots |
| `801CC844` | `J3DMtxCalcAnm_Create` | format_j3d_anim.md: creates J3DMtxCalc{Basic,Softimage,Maya}Anm from the INF1 calc type |
| `801730C4` | `MapEffect_Load` | format_j3d_anim.md: loads a map effect's model, bck, btk, bpk and brk |
| `801736E4` | `MapEffect_StepFrames` | format_j3d_anim.md: advances the effect's frame counters with wrap |
| `801734A8` | `MapEffect_SetFrame` | format_j3d_anim.md: writes the counters into each animation's frame |
| `8002F4DC` | `SkyBox_Load` | format_j3d_anim.md: sky-box loader using the config table at 0x80300C7C |
| `8002F924` | `SkyBox_Init` | format_j3d_anim.md: sky-box init (per-sky frame step at config +0x48) |
| `800F1C58` | `KeyEval_F32` | format_lm_anim.md: Hermite on f32 keys, time scale 1/30 (tmb, clk, cutscene data) |
| `800F1E1C` | `KeyEval_S16` | format_lm_anim.md: the same on s16 keys |
| `800F2090` | `KeyEval_RGBA` | format_lm_anim.md: four s16 channels truncated to bytes |
| `800F2124` | `KeyEval_PeakInRange` | format_lm_anim.md: largest key value with time in [f0, f1) |
| `8001DE90` | `Anm_InitState` | format_lm_anim.md: builds the 0x24-byte .anm playback state |
| `8001E04C` | `Anm_CalcNodeMatrix` | format_lm_anim.md: evaluates a node's 9 tracks into S*Rx*Ry*Rz plus translation |
| `8001DF3C` | `Anm_Hermite` | format_lm_anim.md: Hermite between two .anm keys, time scale 1/60 |
| `8001EC34` | `Furniture_SetAnmFrameClamp` | format_lm_anim.md: poses a furniture object, clamping the frame |
| `8001EE28` | `Furniture_SetAnmFrame` | format_lm_anim.md: poses a furniture object, looping when the loop byte is set |
| `8001E9B4` | `Room_CalcAnimNodeTree` | format_lm_anim.md: recursive room-node walk using .anm local matrices when present |
| `800311B0` | `RoomArc_LoadAnms` | format_lm_anim.md: walks the room archive's /Anm folder and loads each .anm with its .bas |
| `80187D68` | `ObjArc_LoadTxps` | format_lm_anim.md: loads every /txp of an object archive into the table at 0x80389B68 |
| `8000F3F4` | `StaffRoll_LoadResources` | format_lm_anim.md: staff roll loads /mdl, /key, /clk, /txp, /scd, /sco |
| `8005C8E4` | `Txp_Relocate` | format_lm_anim.md: adds the file base to each entry's +0x08 offset |
| `8005C9E4` | `Txp_Play` | format_lm_anim.md: model-layout texture-pattern player, 16 slots, frame += 1 with wrap |
| `8005CBBC` | `Txp_Apply` | format_lm_anim.md: the same without stepping the frame |
| `8005C9BC` | `Mat_SetLayerSampler` | format_lm_anim.md: sets material m, layer l, sampler v (+0x22 + 0x20*l) |
| `800F32BC` | `DemoTxp_Relocate` | format_lm_anim.md: demo-layout txp: relocates the value pool |
| `800F3304` | `DemoTxp_Play` | format_lm_anim.md: demo-layout texture-pattern player (hold / stop / loop) |
| `800F347C` | `DemoTxpColor_Play` | format_lm_anim.md: demo player for type 2 (colour) patterns |
| `800F31C4` | `Demo_FindTxp` | format_lm_anim.md: looks up a .txp resource inside the cutscene archive |
| `80187FDC` | `Tmb_Load` | format_lm_anim.md: loads and relocates a .tmb |
| `800F4184` | `Tmb_GetValue` | format_lm_anim.md: finds a named curve for the motion and returns its value at a frame |
| `800F4270` | `Tmb_GetPeak` | format_lm_anim.md: largest key value between two frames (footstep and effect triggers) |
| `80069CF4` | `Morph_SelectForMotion` | format_lm_anim.md: picks the sls/slk pair for the current motion and advances its frame |
| `8005C760` | `Morph_UpdateAll` | format_lm_anim.md: runs the blend for the 8 morph slots |
| `8005C464` | `Morph_Blend` | format_lm_anim.md: weighted blend of absolute vertex shapes into the model positions |
| `8005C374` | `Slk_EvalWeight` | format_lm_anim.md: slk key evaluation |
| `8005C2D4` | `Slk_Hermite` | format_lm_anim.md: slk Hermite, time scale 1/60 |
| `800F2600` | `DemoActor_LoadMorph` | format_lm_anim.md: demo actor loads an sls/slk pair by name |
| `8005C920` | `Clk_Relocate` | format_lm_anim.md: writes base + header[0x08] into each entry |
| `8005C7AC` | `Clk_Play` | format_lm_anim.md: material colour animation player (hold or loop) |
| `80061C94` | `CharArc_Load` | format_mdl.md: character archive loader for /key, /sls, /slk, /txp and /model |
| `80061B40` | `Mdl_Relocate` | format_mdl.md: adds the base address to the header pointers and texture offsets |
| `80058850` | `MdlInst_CalcEnvelopes` | format_mdl.md: weighted envelope matrices from joint and inverse-bind matrices |
| `80059C54` | `Mdl_DrawOpa` | format_mdl.md: opaque-pass draw entry point |
| `80059F6C` | `Mdl_DrawXlu` | format_mdl.md: translucent-pass draw entry point |
| `80059AE8` | `Mdl_DrawNodeTree` | format_mdl.md: recursive node walk for drawing |
| `800597C0` | `Mdl_DrawNodeOpa` | format_mdl.md: draws a node's elements, skipping translucent materials |
| `800598E0` | `Mdl_DrawNodeXlu` | format_mdl.md: draws only a node's translucent elements |
| `80058C30` | `Mdl_SetupMaterial` | format_mdl.md: material colour, texture objects, TEV and texgen setup |
| `80058B90` | `Mdl_GetMaterialBlendClass` | format_mdl.md: 0 opaque, 1 alpha test, 2 blended |
| `80058A60` | `Mdl_SetShapeVtxDesc` | format_mdl.md: vertex descriptor for one shape |
| `800595B8` | `Mdl_DrawShape` | format_mdl.md: lighting channels, then the shape's packets |
| `80059468` | `Mdl_DrawPacket` | format_mdl.md: loads matrix slots, sets cull mode, calls the display list |
| `8005A280` | `Mdl_DrawSilhouette` | format_mdl.md: single-colour pass with a position-only vertex |
| `80061A24` | `Key_Relocate` | format_mdl_anim.md: adds the base to the five header pointers, with alignment asserts |
| `8005AA3C` | `MdlInst_SetKey` | format_mdl_anim.md: sets the instance's animation and clears the rotation caches on change |
| `8005A978` | `MdlInst_ResetKeyCache` | format_mdl_anim.md: clears the per-joint rotation caches |
| `8005AA34` | `MdlInst_SetFrame` | format_mdl_anim.md: stores the frame at instance +0x0C |
| `80058918` | `MdlInst_CalcJoints` | format_mdl_anim.md: runs the joint tree walk from the root |
| `800589B0` | `MdlInst_Calc` | format_mdl_anim.md: joint tree walk, then envelope matrices |
| `8005B660` | `Key_CalcJointTree` | format_mdl_anim.md: recursive joint walk composing each joint with its parent |
| `8005AF0C` | `Key_CalcJointLocal` | format_mdl_anim.md: evaluates the nine channels of one joint into its local matrix |
| `8005AB04` | `Key_EvalF32` | format_mdl_anim.md: Hermite on a scale or translation channel |
| `8005AC34` | `Key_EvalAngle` | format_mdl_anim.md: Hermite on a rotation channel with a cached key index |
| `8000A40C` | `Mtx_MakeSRT_S16` | format_mdl_anim.md: T*Rz*Ry*Rx*S from 16-bit angles |
| `8000A330` | `Mtx_MakeRT_S16` | format_mdl_anim.md: T*Rz*Ry*Rx from 16-bit angles |
| `80011E68` | `RoomArc_OpenRoomBin` | format_room.md: opens /room.bin in a room archive and loads it |
| `8001D300` | `RoomBin_LoadPath` | format_room.md: load by path; .bin files are read from DVD with a callback |
| `8001D2AC` | `RoomBin_ReadCallback` | format_room.md: DVD read callback that loads the buffer |
| `8001D3F4` | `RoomBin_Load` | format_room.md: relocates, builds node world matrices, flushes the cache |
| `8001D150` | `RoomBin_Relocate` | format_room.md: turns header words into pointers |
| `8001D4C0` | `RoomBin_SetArrays` | format_room.md: GXSetArray for each vertex array |
| `8001D5B8` | `RoomBin_SetBatchVtxDesc` | format_room.md: batch vertex descriptor from the attribute mask |
| `8001D92C` | `RoomBin_CallBatchDL` | format_room.md: calls a batch's display list |
| `8001D894` | `RoomBin_SetBatchCullMode` | format_room.md: GXSetCullMode from batch byte 0x09 |
| `8001D6E0` | `RoomBin_InitTexObj` | format_room.md: material to GXInitTexObj/GXInitTexObjLOD |
| `8001DB4C` | `RoomBin_SetPartMatColor` | format_room.md: part RGBA as the lighting material colour |
| `80014C78` | `RoomBin_SetupChannels` | format_room.md: lighting channel setup from batch and part bytes |
| `8001CFB4` | `RoomBin_CalcNodeTree` | format_room.md: node tree walk |
| `8001D96C` | `RoomBin_CalcNodeLocal` | format_room.md: node local matrix |
| `800BCD5C` | `Jmp_HashName` | formats.md: JMP field-name hash h = ((h << 8) + byte) mod 2^32 mod 33554393 |
| `800BA6FC` | `Param_Load` | unused.md: loads a /param file for a parameter set, keeping defaults if the archive lacks it |
| `800BA5F0` | `Param_ParseEntries` | unused.md: matches each file entry to a registered parameter by hash and name |
| `8006A3A4` | `ObjType_GetName` | object_table.md: returns the name pointer of an object-type table entry |
| `800B172C` | `Player_DrawDebugInfo` | unused.md: draws the unused player debug overlays |
| `8000AEF8` | `CrashScreen_CheckButtonSequence` | unused.md: matches pad input against the crash-screen button sequence |
| `8000AED8` | `CrashScreen_InitButtonSequence` | unused.md: initialises the crash-screen sequence matcher |
| `80005898` | `CrashScreen_Callback` | unused.md: crash callback registered at boot; waits for the button sequence |

## SDK functions (OS, DVD, CARD, AI, MTX, VI, PAD, EXI, AR, DSP, ARQ), by behaviour

Identified from the hardware registers each function touches, OS globals,
special-purpose-register instructions, argument shapes, callers and callees,
and the order of functions within each library. Every name and parameter list
was then confirmed in the public, MIT-licensed aurora SDK headers
(`https://github.com/encounter/aurora/tree/main/include/dolphin`: `os.h` and
`os/*.h`, `dvd.h`, `card.h`, `ai.h`, `mtx.h`, `vi.h`, `pad.h`, `exi.h`, `ar.h`,
`arq.h`, `dsp.h`, `base/PPCArch.h`). Internal helpers whose names are not in
those headers stay unnamed.

With these names in place, decomp-toolkit's own analysis recognises the
8-byte OS time variable at `0x804D9628` (`LastResetEnd`), so the two 4-byte
placeholders there were merged into one 8-byte object.

After that rebuild decomp-toolkit's analysis also named about 70 further
internal SDK functions and objects on its own (for example `InsertAlarm`,
`DecrementerExceptionHandler`, `__OSStopAudioSystem`); those came from the
tool (MIT/Apache-2.0), not from any excluded source.

| Address | Name | Evidence |
|---|---|---|
| `801D9FA4` | `PPCMtdec` | Body is `mtdec r3; blr`; callers are the alarm code (InsertAlarm/OSCancelAlarm/decrementer callback); base/PPCArch.h `void PPCMtdec(u32)`. |
| `801D9FAC` | `PPCSync` | Body is `sc; blr` (the SDK's sync-via-syscall stub), sits between PPCMtl2cr-family accessors and PPCHalt; base/PPCArch.h `void PPCSync()`. |
| `801DA5A8` | `__OSGetExceptionHandler` | Takes u8 exception, returns OSExceptionTable[exception] (the same table __OSSetExceptionHandler writes); os/OSException.h. |
| `801DA6F8` | `OSInitAlarm` | Checks __OSGetExceptionHandler(8 /*decrementer*/) against the decrementer handler, clears the alarm queue head/tail and installs the handler via __OSSetExceptionHandler(8,...); called from DVD/CARD init; os/OSAlarm.h. |
| `801DA744` | `OSCreateAlarm` | `alarm->handler = 0`; called by DVD/CARD/SI before every OSSetAlarm; os/OSAlarm.h `void OSCreateAlarm(OSAlarm*)`. |
| `801DA9A0` | `OSSetAlarm` | (alarm, OSTime tick in r5:r6, handler r7): clears period (0x18/0x1C), adds OSGetTime() to tick and inserts; 17 callers in DVD/SI/CARD; os/OSAlarm.h. |
| `801DAA08` | `OSSetAbsAlarm` | Same shape as OSSetAlarm but inserts the absolute time unchanged (no OSGetTime add); used by SI transfer code; os/OSAlarm.h `OSSetAbsAlarm(OSAlarm*, OSTime, OSAlarmHandler)`. |
| `801DAA6C` | `OSCancelAlarm` | Single alarm argument, unlinks it from the queue under interrupts-off and reprograms the decrementer (PPCMtdec); called by SI/DVD/CARD; os/OSAlarm.h. |
| `801DADE4` | `OSAllocFromHeap` | (heap, size): indexes HeapArray[heap] (12-byte descriptors), rounds size+0x20 header to 32 bytes, first-fit search of the free list, splits and moves block to allocated list, returns block+0x20; os/OSAlloc.h. |
| `801DAEE0` | `OSInitAlloc` | (arenaStart, arenaEnd, maxHeaps): stores HeapArray/NumHeaps, initialises each 12-byte heap descriptor (size=-1, lists NULL), sets __OSCurrHeap=-1, returns 32-byte-aligned start after the array; os/OSAlloc.h. |
| `801DBA64` | `OSGetCurrentContext` | Returns *(OSContext**)0x800000D4 (current context global written by OSSetCurrentContext); os/OSContext.h. |
| `801DBA70` | `OSSaveContext` | stmw r13 into context+0x34, saves GQR1-7, CR, LR(also as SRR0), MSR, CTR, XER, r1, r2, returns 0; os/OSContext.h `u32 OSSaveContext(OSContext*)`. |
| `801DBBC8` | `OSGetStackPointer` | `mr r3, r1; blr`; called by OSPanic for the stack back-chain dump; os/OSContext.h. |
| `801DBBF4` | `OSInitContext` | (context, pc, newsp): stores pc to SRR0 (0x198), sp to r1, MSR 0x9032, r2/r13, zeroes GPRs/GQRs then tail-calls OSClearContext; called by OSCreateThread; os/OSContext.h. |
| `801DC024` | `OSFillFPUContext` | Enables MSR[FP], stores f0-f31 and FPSCR (mffs) into context+0x90.., then paired-single halves when HID2[PSE] set; os/OSContext.h `void OSFillFPUContext(OSContext*)`. |
| `801DC1D0` | `OSPanic` | Varargs (file, line, msg, ...): vprintf of msg, prints ' in "%s" on line %d.' and the 'Address: Back Chain LR Save' stack walk from OSGetStackPointer, then PPCHalt; called with "dvdfs.c"/"Pad.c"; os.h `OSPanic(const char*, int, const char*, ...)`. |
| `801DC7DC` | `EXIImmEx` | (chan, buf, len, mode): loops EXIImm(chan, buf, min(len,4), mode, NULL) + EXISync until len==0, returns FALSE on failure; exi.h. |
| `801DCBB8` | `EXISetExiCallback` | (chan, cb): swaps Ecb[chan].exiCallback (0x38-byte EXI control blocks) and re-applies the EXI interrupt mask (chan 2 shares chan 0's), returns previous; called by CARD; exi.h. |
| `801DCD9C` | `EXIProbeEx` | Returns 1 if EXIProbe(chan), else 0 if the 0x800030C0[chan] probe counter is set, else -1; called by CARDProbeEx; exi.h `s32 EXIProbeEx(s32)`. |
| `801DCDFC` | `EXIAttach` | (chan, extCallback): fails if already attached (state bit 0x8) or EXIProbe fails, clears EXT int status in EXI CSR 0xCC006800+chan*0x14, stores callback, unmasks EXT interrupt, sets attached; exi.h. |
| `801DCEE0` | `EXIDetach` | (chan): returns TRUE if not attached (state bit 0x8), FALSE if locked (0x10) by device 0, else clears attached bit and masks the channel's EXI interrupts; called by CARD unmount; exi.h. |
| `801DD7CC` | `EXIGetState` | Returns Ecb[chan].state (offset 0xC of the 0x38-byte EXI control block); called by CARDProbeEx/mount; exi.h `u32 EXIGetState(s32)`. |
| `801DD7E4` | `EXIGetID` | (chan, dev, u32* id): attaches/locks/selects at dev and issues the ID command via EXIImm/EXISync, result in *id; called from CARDProbeEx; exi.h. |
| `801DDB38` | `OSRestoreInterrupts` | (level): sets or clears MSR[EE] per level and returns the previous EE bit; 122 callers paired with OSDisableInterrupts; os.h. |
| `801DDB78` | `__OSGetInterruptHandler` | (s16 interrupt) returns InterruptHandlerTable[interrupt]; sits right after __OSSetInterruptHandler; os/OSInterrupt.h. |
| `801DDFC0` | `__OSDispatchInterrupt` | (exception, context): reads PI INTSR/INTMR 0xCC003000/04, decodes MEM/DSP/AI/EXI/PI causes into an __OSInterrupt, calls the registered handler, else OSLoadContext; called only by ExternalInterruptHandler; os/OSInterrupt.h. |
| `801DE348` | `OSInitMessageQueue` | (mq, msgArray, msgCount): two OSInitThreadQueue calls (+0, +8), stores array/count, zeroes first/used; os/OSMessage.h. |
| `801DE3A8` | `OSSendMessage` | (mq, msg, flags): sleeps on queueSend while used>=count if blocking, stores msg at (first+used)%count, used++, wakes queueReceive; os/OSMessage.h. |
| `801DE470` | `OSReceiveMessage` | (mq, msg*, flags): sleeps on queueReceive while used==0 if blocking, copies msgArray[first] to *msg, first=(first+1)%count, used--, wakes queueSend; os/OSMessage.h. |
| `801DE54C` | `OSInitMutex` | (mutex): OSInitThreadQueue(&mutex->queue) and clears thread/count; os/OSMutex.h. |
| `801DE584` | `OSLockMutex` | (mutex): uses OSGetCurrentThread, recursive count, else promotes owner priority and OSSleepThread on mutex queue; os/OSMutex.h. |
| `801DE660` | `OSUnlockMutex` | (mutex): if owner==current, decrements count, on zero unlinks from thread's mutex list and OSWakeupThread(&mutex->queue); os/OSMutex.h. |
| `801DE7E4` | `__OSReboot` | Disables interrupts, calls DVDInit/__DVDPrepareResetAsync/DVD reads of the apploader (disc offset 0x2440 to 0x81300000), ICInvalidateRange and jumps to it; called from OSResetSystem; os/OSReboot.h. |
| `801DE994` | `OSRegisterResetFunction` | (info): inserts OSResetFunctionInfo into the priority-sorted doubly-linked reset queue (priority at +4, next/prev at +8/+C); called by PADInit and CARDInit; os/OSReset.h. |
| `801DEAD0` | `OSResetSystem` | (reset, resetCode, forceMenu): OSDisableScheduler, stops audio, polls every registered reset function until all return TRUE, updates SRAM flags, then hot reset or __OSReboot; os/OSReset.h. |
| `801DF634` | `OSGetSoundMode` | Locks SRAM control block, returns (sram.flags & 0x04) != 0, unlocks without writing; called by game sound init; os/OSRtc.h. |
| `801DF6B4` | `OSSetSoundMode` | (mode): writes bit 0x04 of sram.flags and unlocks with commit when changed; os/OSRtc.h. |
| `801DF758` | `OSGetProgressiveMode` | Locks SRAM, returns (sram.flags & 0x80) != 0; called from video setup code (fn_80007F28); os/OSRtc.h. |
| `801DF7D8` | `OSSetProgressiveMode` | (on): writes bit 0x80 of sram.flags, commits when changed; os/OSRtc.h. |
| `801E03B8` | `OSGetCurrentThread` | Returns *(OSThread**)0x800000E4; os/OSThread.h. |
| `801E03C4` | `OSIsThreadTerminated` | Returns TRUE if thread->state (0x2C8) is 8 (moribund) or 0; called from JKRThread dtor; os/OSThread.h. |
| `801E03F8` | `OSDisableScheduler` | Increments the Reschedule counter under interrupts-off and returns the old value (mirror of OSEnableScheduler right after it); os/OSThread.h. |
| `801E095C` | `OSCreateThread` | (thread, func, param, stack, stackSize, priority, attr): validates priority, OSInitContext, writes 0xDEADBABE stack-end magic, links into active-thread list 0x800000DC; os/OSThread.h. |
| `801E0A7C` | `OSExitThread` | (val): operates on current thread 0x800000E4, unlinks if detached else state=8/stores val, __OSUnlockAllMutex, OSWakeupThread(joinQueue), reschedules; os/OSThread.h. |
| `801E0B60` | `OSCancelThread` | (thread): switch on state (ready/running/waiting) removing it from run/wait queues, unlocks mutexes, wakes join queue; called from JKRThread dtor; os/OSThread.h. |
| `801E0D1C` | `OSDetachThread` | (thread): sets attr DETACH bit (0x2CA /= 1), if already moribund unlinks from active list, wakes join queue; os/OSThread.h. |
| `801E0DBC` | `OSResumeThread` | (thread): decrements suspend count (0x2CC), when it reaches 0 makes the thread runnable/re-queues it and reschedules, returns old count; 11 callers; os/OSThread.h. |
| `801E1044` | `OSSuspendThread` | (thread): increments suspend count, on 0->1 removes the thread from run/wait queues per state, reschedules, returns old count; os/OSThread.h. |
| `801E11B4` | `OSSleepThread` | (queue): current thread state=4 (waiting), enqueued by priority on queue, reschedules; used by OSSendMessage/OSReceiveMessage/DVDReadPrio; os/OSThread.h. |
| `801E12A0` | `OSWakeupThread` | (queue): moves every thread on queue to ready and reschedules; 14 callers (messages, mutexes, DVD/VI/CARD sync callbacks); os/OSThread.h. |
| `801E13A4` | `OSGetThreadPriority` | Returns thread->base (0x2D4); os/OSThread.h `s32 OSGetThreadPriority(OSThread*)`. |
| `801E13AC` | `OSGetTime` | 64-bit time base read with mftbu/mftb/mftbu retry loop; os.h `OSTime OSGetTime(void)`. |
| `801E13CC` | `__OSGetSystemTime` | OSGetTime() + the 64-bit bias at 0x800030D8 under interrupts-off; os.h `extern OSTime __OSGetSystemTime(void)`. |
| `801E15CC` | `OSTicksToCalendarTime` | (OSTime ticks r3:r4, OSCalendarTime* r5): divides by bus clock 0x800000F8/4, splits days/secs/msec/usec and calls the date helper; os.h. |
| `801E1BA0` | `PSMTXIdentity` | Paired-single stores of 1.0/0.0 pairs into a 3x4 matrix; os-adjacent MTX lib; mtx.h `void PSMTXIdentity(Mtx)`. |
| `801E1BCC` | `PSMTXCopy` | Six psq_l/psq_st pairs copying 0x30 bytes src->dst; mtx.h. |
| `801E1C00` | `PSMTXConcat` | (a, b, ab) paired-single 3x4 multiply with [0,1] constant row; 87 callers; mtx.h. |
| `801E1CCC` | `PSMTXTranspose` | ps_merge00/11 transposing the 3x3 part, zeroing translation; mtx.h. |
| `801E1D1C` | `PSMTXInverse` | Paired-single cofactor inverse, returns 0 when determinant is 0 else 1; mtx.h `u32 PSMTXInverse(const Mtx, Mtx)`. |
| `801E2604` | `PSVECAdd` | psq_l both vectors, ps_add, psq_st (x,y)+(z); 170 callers; mtx.h. |
| `801E2628` | `PSVECSubtract` | Same as PSVECAdd with ps_sub; 243 callers; mtx.h. |
| `801E264C` | `PSVECScale` | (src, dst, f32 scale): ps_mul by merged scale; mtx.h. |
| `801E266C` | `PSVECNormalize` | ps_rsqrte with one Newton step (0.5/3.0 constants), scales vector; mtx.h. |
| `801E26B4` | `PSVECSquareMag` | ps_mul/ps_madd/ps_sum0 returning x*x+y*y+z*z; mtx.h. |
| `801E26D0` | `PSVECMag` | Calls PSVECSquareMag then frsqrte Newton iterations to sqrt (0 when <=0); mtx.h. |
| `801E2758` | `PSVECDotProduct` | (a, b) paired-single dot product returning f32; mtx.h. |
| `801E2778` | `PSVECCrossProduct` | (a, b, axb) paired-single cross product; mtx.h. |
| `801E2888` | `PSVECSquareDistance` | (a, b) ps_sub then sum of squares; mtx.h. |
| `801E28B0` | `PSVECDistance` | Calls PSVECSquareDistance then frsqrte-based sqrt; mtx.h. |
| `801E2938` | `PSMTXMultVec` | (m, src, dst) paired-single 3x4 * (x,y,z,1) with translation; 62 callers; mtx.h. |
| `801E2FAC` | `DVDLowRead` | (addr, length, offset, cb): stores cb, handles read-ahead/seek-twice workaround and issues DI command 0xA8000000 via Read(); called by DVD state machine; dvd.h. |
| `801E3244` | `DVDLowSeek` | (offset, cb): DI cmdbuf0=0xAB000000, cmdbuf1=offset>>2, CR=1, arms timeout alarm; dvd.h. |
| `801E32CC` | `DVDLowWaitCoverClose` | (cb): stores cb, sets WaitingCoverClose, writes DI CVR (0xCC006004)=2; dvd.h. |
| `801E32EC` | `DVDLowReadDiskID` | (diskID, cb): DI command 0xA8000040 with length 0x20, DMA to diskID, CR=3; dvd.h. |
| `801E338C` | `DVDLowStopMotor` | (cb): DI cmdbuf0=0xE3000000, CR=1, timeout alarm; dvd.h. |
| `801E3410` | `DVDLowRequestError` | (cb): DI cmdbuf0=0xE0000000, CR=1; dvd.h. |
| `801E3494` | `DVDLowInquiry` | (info, cb): DI cmdbuf0=0x12000000, length 0x20 DMA to info, CR=3; dvd.h. |
| `801E3528` | `DVDLowAudioStream` | (subcmd, length, offset, cb): writes subcmd/0xE1000000, offset>>2, length to DI cmdbuf0-2, CR=1; dvd.h. |
| `801E35B4` | `DVDLowRequestAudioStatus` | (subcmd, cb): DI cmdbuf0=0xE2000000/subcmd, CR=1; dvd.h. |
| `801E3634` | `DVDLowAudioBufferConfig` | (enable, size, cb): DI cmdbuf0=0xE4000000/(enable?0x10000:0)/size, CR=1; dvd.h. |
| `801E36D0` | `DVDLowReset` | Writes DI CVR=2, toggles the DI reset bit in PI reset register and busy-waits with __OSGetSystemTime; called by DVDReset; dvd.h. |
| `801E3864` | `DVDLowBreak` | Sets DI SR break bit (0xCC006000) and arms the break-timeout alarm; called by DVDCancelAsync; dvd.h `BOOL DVDLowBreak(void)`. |
| `801E390C` | `DVDLowClearCallback` | Writes DI CVR=0 and returns+clears the stored low-level callback; called by DVDCancelAsync; dvd.h. |
| `801E3D48` | `DVDClose` | (fileInfo): DVDCancel(&fileInfo->cb), returns TRUE; 9 game callers pair it with DVDOpen; dvd.h. |
| `801E3ECC` | `DVDGetCurrentDir` | (path, maxlen): entryToPath(currentDirectory,...) then appends '/' for directories / NUL-terminates; used by DVDOpen's "not found under %s" warning; dvd.h. |
| `801E41BC` | `DVDReadDir` | (dir, dirent): if location in (entryNum, next) fills dirent {entryNum, isDir, name from string table} and advances location; dvd.h. |
| `801E4260` | `DVDCloseDir` | `li r3,1; blr`, right after DVDReadDir, called with the dir from game code; dvd.h `int DVDCloseDir(DVDDir*)`. |
| `801E4384` | `DVDInit` | Prints "app booted via JTAG"/"bootrom"/"load fst", OSInitAlarm, __DVDInitWA, sets DI interrupt handlers and unmasks, inits thread queue, __fstLoad; dvd.h. |
| `801E5EE0` | `DVDReadAbsAsyncPrio` | (block, addr, length, offset, cb, prio): command=1 (READ), fills block, DCInvalidateRange, issueCommand; called by DVDReadAsyncPrio/DVDReadPrio; dvd.h. |
| `801E5FBC` | `DVDReadAbsAsyncForBS` | (block, addr, length, offset, cb): command=4 (BSREAD) variant; used by __OSReboot/__fstLoad callback; dvd.h. |
| `801E608C` | `DVDReadDiskID` | (block, diskID, cb): command=5 (READID), length 0x20; used by __fstLoad; dvd.h. |
| `801E6160` | `DVDPrepareStreamAbsAsync` | (block, length, offset, cb): command=6 (INITSTREAM); called only by DVDPrepareStreamAsync; dvd.h. |
| `801E6224` | `DVDCancelStream` | (block): command=7 (CANCELSTREAM) with sync callback, sleeps on __DVDThreadQueue until done, returns transferred result; dvd.h `s32 DVDCancelStream(DVDCommandBlock*)`. |
| `801E62EC` | `DVDReset` | Calls DVDLowReset, writes DI SR=0x2A, re-writes CVR, clears ResetRequired/state flags; dvd.h. |
| `801E6330` | `DVDGetCommandBlockStatus` | (block): returns block->state, mapping 3 to 1 (BUSY), under interrupts-off; dvd.h. |
| `801E637C` | `DVDGetDriveStatus` | Returns -1 if fatal, 8 if paused, 0 if idle/dummy block, else executing block state (3->1); dvd.h. |
| `801E6428` | `DVDCancelAsync` | (block, cb): jump table over block->state cancelling queued/busy commands (DVDLowBreak/DVDLowClearCallback), cb when done; dvd.h. |
| `801E6698` | `DVDCancel` | (block): DVDCancelAsync with sync callback, OSSleepThread until state is end/canceled; called by DVDClose; dvd.h. |
| `801E6768` | `DVDGetCurrentDiskID` | Returns (DVDDiskID*)0x80000000; called by DVDLowRead's disc-ID check; dvd.h. |
| `801E6770` | `DVDCheckDisk` | Maps drive status (jump table) to TRUE/FALSE, checking DI CVR cover/state bits when idle; callers fn_80006284, fn_8000B4A0 and __OSReboot; dvd.h `BOOL DVDCheckDisk(void)`. |
| `801E70F8` | `VISetPostRetraceCallback` | (cb): swaps the callback invoked at the end of the VI retrace handler (after register flush), returns old; vi.h. |
| `801E738C` | `VIInit` | Programs VI timing regs at 0xCC002000 from the TV format, installs the VI interrupt handler (__OSSetInterruptHandler/__OSUnmaskInterrupts), inits retrace thread queue; called from game boot; vi.h. |
| `801E77C0` | `VIWaitForRetrace` | Sleeps on the retrace thread queue until retraceCount changes; vi.h. |
| `801E7C88` | `VIConfigure` | (rm): reads GXRenderModeObj fields, VIGetTvFormat, computes timing/HV regs (setFbbRegs/setVerticalRegs) and marks shadow regs dirty; vi.h `void VIConfigure(const GXRenderModeObj*)`. |
| `801E8338` | `VIFlush` | Merges the changed-register mask and copies dirty shadow VI registers for the retrace handler; 6 game callers; vi.h. |
| `801E843C` | `VISetNextFrameBuffer` | (fb): stores fb in VI state (+0x120), sets flush flag and recomputes frame-buffer regs; vi.h. |
| `801E84A8` | `VISetBlack` | (black): stores flag (+0x130) and recomputes vertical timing regs; vi.h. |
| `801E8524` | `VIGetRetraceCount` | Returns retraceCount global incremented by the retrace handler; vi.h. |
| `801E85E8` | `VIGetNextField` | Reads VI current line (0xCC00202C/2E) and timing to decide which field comes next; vi.h `u32 VIGetNextField(void)`. |
| `801E86E8` | `VIGetDTVStatus` | Returns VI reg 0xCC00206E (DTV status) & 1 under interrupts-off; vi.h. |
| `801E8854` | `PADClamp` | (PADStatus*): for 4 pads with err==0 clamps main/sub sticks via helper and the two triggers against clamp table; caller is JUTGamePad read; pad.h. |
| `801E987C` | `PADReset` | (mask): adds mask to ResettingBits (and RecalibrateBits only for spec 4), clears Enabled/Waiting/Checking bits, SIDisablePolling, starts DoReset; pad.h. |
| `801E99E8` | `PADRecalibrate` | (mask): same as PADReset but always ORs mask into RecalibrateBits; called from boot code; pad.h. |
| `801E9B3C` | `PADInit` | No args; sets spec, PADSetSamplingRate, OSRegisterResetFunction(PAD reset info), resets all 4 channels; returns BOOL; pad.h. |
| `801E9E5C` | `PADRead` | (PADStatus*): per-channel SI response read (SIGetResponse/SIGetStatus), MakeStatus via spec function pointer, returns motor/barrel bits; caller JUTGamePad; pad.h. |
| `801EA244` | `PADControlMotor` | (chan, cmd): if channel enabled, SISetCommand(chan, analogMode/0x400000/(cmd&3)) and SITransferCommands; 5 game callers (rumble); pad.h. |
| `801EA300` | `PADSetSpec` | (spec): selects SPEC0/SPEC1/SPEC2 MakeStatus function pointer and stores spec; pad.h. |
| `801EAA40` | `PADSetAnalogMode` | (mode): AnalogMode = mode<<8, drops enabled-but-not-busy channels and SIDisablePolling; pad.h. |
| `801EABD4` | `AIRegisterDMACallback` | (cb): swaps the callback used by the DSP-interrupt (AI DMA) handler; returns old; ai.h. |
| `801EAC18` | `AIInitDMA` | (start, length): writes DSP regs 0xCC005030/32 (start addr) and 0x36 (length>>5); ai.h. |
| `801EACA0` | `AIStartDMA` | Sets bit 0x8000 of 0xCC005036; ai.h. |
| `801EACB8` | `AIGetStreamSampleCount` | Returns AI SCNT 0xCC006C08; ai.h. |
| `801EACC8` | `AIResetStreamSampleCount` | Sets AICR (0xCC006C00) SCRESET bit 0x20; ai.h. |
| `801EACE0` | `AIGetStreamTrigger` | Returns AI IT register 0xCC006C0C; ai.h. |
| `801EACF0` | `AISetStreamPlayState` | (state): sets AICR bit 0 (PSTAT), with volume save/restore and SRC re-init when starting at 32 kHz; ai.h. |
| `801EADC8` | `AIGetStreamPlayState` | Returns AICR & 1; ai.h. |
| `801EADD8` | `AISetDSPSampleRate` | (rate): clears/sets AICR AFR bit 0x40 with stream state save/restore; ai.h. |
| `801EAEB8` | `AIGetDSPSampleRate` | Returns !(AICR>>6 & 1); ai.h. |
| `801EAECC` | `AISetStreamSampleRate` | (rate): calls the internal set-stream-rate routine only when rate==1; ai.h. |
| `801EAFC8` | `AIGetStreamSampleRate` | Returns AICR bit 1 (AISFR); ai.h. |
| `801EAFD8` | `AISetStreamVolLeft` | (u8): writes low byte of AI VR 0xCC006C04; ai.h. |
| `801EAFF4` | `AIGetStreamVolLeft` | Returns AI VR & 0xFF; ai.h. |
| `801EB004` | `AISetStreamVolRight` | (u8): writes bits 8-15 of AI VR; ai.h. |
| `801EB020` | `AIGetStreamVolRight` | Returns (AI VR >> 8) & 0xFF; ai.h. |
| `801EB030` | `AIInit` | (stack): sets volumes/sample rates, computes bus-clock delays, installs __OS_INTERRUPT_DSP_AI (5) and __OS_INTERRUPT_AI_AI (8) handlers and unmasks them, stores stack pointer; ai.h `void AIInit(u8*)`. |
| `801EB4DC` | `ARRegisterDMACallback` | (cb): swaps AR DMA callback, returns old; called by ARQInit; ar.h. |
| `801EB520` | `ARStartDMA` | (type, mainmem, aram, length): writes ARAM DMA regs 0xCC005020/22/24/26/28/2A; called by ARQ; ar.h. |
| `801EB610` | `ARAlloc` | (length): returns current ARAM top, bumps it, pushes length on the stack-index array; ar.h. |
| `801EB678` | `ARInit` | (stack_index_addr, num_entries): installs the DSP_ARAM (6) interrupt handler, sets ARAM top to base 0x4000, stores stack index array/count, sizes ARAM via the checksize routine; ar.h. |
| `801EB76C` | `ARGetBaseAddress` | Returns constant 0x4000; ar.h. |
| `801EB774` | `ARGetSize` | Returns stored ARAM size global; ar.h. |
| `801EC890` | `ARQInit` | Initialises request queues and registers ARQ ISR via ARRegisterDMACallback; called by game ARAM setup with ARInit/ARAlloc; arq.h. |
| `801EC8F8` | `ARQPostRequest` | (task, owner, type, priority, source, dest, length, callback): fills ARQRequest and queues it hi/lo, starting DMA if idle; arq.h. |
| `801ECA54` | `DSPCheckMailToDSP` | Returns bit 15 of DSP CPU->DSP mailbox hi (0xCC005000); dsp.h. |
| `801ECA64` | `DSPCheckMailFromDSP` | Returns bit 15 of DSP->CPU mailbox hi (0xCC005004); dsp.h. |
| `801ECA74` | `DSPReadMailFromDSP` | Returns (0xCC005004<<16)/0xCC005006; dsp.h. |
| `801ECA8C` | `DSPSendMailToDSP` | (mail): writes hi/lo halves to 0xCC005000/02; dsp.h. |
| `801EDA04` | `CARDInit` | Once-only: DSPInit(fn_8019EA40), OSInitAlarm, per-channel result=-3 (NOCARD) and OSInitThreadQueue, alarm create, OSRegisterResetFunction; game caller fn_80185B94; card.h. |
| `801EDBB0` | `CARDFreeBlocks` | (chan, byteNotUsed*, filesNotUsed*): reads FAT free count and counts free dir entries; card.h. |
| `801EEF88` | `CARDCheckExAsync` | (chan, xferBytes*, cb): zeroes *xferBytes, verifies ID/dir/FAT copies, repairs and counts lost blocks, writes back; card.h. |
| `801EF518` | `CARDCheck` | (chan): CARDCheckExAsync(chan, &local, __CARDSyncCallback) then __CARDSync; card.h. |
| `801EF56C` | `CARDProbe` | (chan): returns EXIProbe(chan); card.h. |
| `801EF58C` | `CARDProbeEx` | (chan, memSize*, sectorSize*): range checks chan<2, EXIProbeEx, EXIGetState/EXIGetID to fill sizes; card.h. |
| `801EFBB0` | `CARDMountAsync` | (chan, workArea, detachCb, attachCb): EXIAttach/EXISetExiCallback/EXILock and DoMount; card.h. |
| `801EFD38` | `CARDMount` | (chan, workArea, detachCb): CARDMountAsync with sync callback then __CARDSync; card.h. |
| `801EFE1C` | `CARDUnmount` | (chan): gets control block, DoUnmount (EXISetExiCallback/EXIDetach), puts control block; card.h. |
| `801F0664` | `CARDFormat` | (chan): format-async with sync callback then __CARDSync; card.h `s32 CARDFormat(s32)`. |
| `801F07D0` | `CARDOpen` | (chan, fileName, fileInfo): fileInfo->chan=-1, searches directory comparing game/company/name, checks access, fills fileInfo; card.h. |
| `801F0944` | `CARDClose` | (fileInfo): gets control block for fileInfo->chan, sets chan=-1, puts control block; card.h. |
| `801F0AC8` | `CARDCreateAsync` | (chan, fileName, size, fileInfo, cb): finds free dir entry, allocates blocks; card.h. |
| `801F0CE0` | `CARDCreate` | CARDCreateAsync with sync callback then __CARDSync; card.h. |
| `801F1010` | `CARDReadAsync` | (fileInfo, buf, length, offset, cb): __CARDSeek, DCInvalidateRange, __CARDRead; card.h. |
| `801F1154` | `CARDRead` | CARDReadAsync with sync callback then __CARDSync(fileInfo->chan); card.h. |
| `801F13BC` | `CARDWriteAsync` | (fileInfo, buf, length, offset, cb): __CARDSeek, DCStoreRange, erase/write sequence; card.h. |
| `801F14CC` | `CARDWrite` | CARDWriteAsync with sync callback then __CARDSync(fileInfo->chan); card.h. |
| `801F170C` | `CARDGetStatus` | (chan, fileNo<127, stat): reads dir entry fileNo, checks access, copies metadata and computes icon offsets; card.h. |
| `801F1834` | `CARDSetStatusAsync` | (chan, fileNo, stat, cb): validates and writes icon/comment fields to dir entry, __CARDUpdateDir; card.h. |
| `801F19A4` | `CARDSetStatus` | CARDSetStatusAsync with sync callback then __CARDSync; card.h. |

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
