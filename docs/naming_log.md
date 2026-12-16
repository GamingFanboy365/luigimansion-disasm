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

### Game functions named from strings, tables and call structure

Descriptive names (ours) for game functions anchored on distinctive strings
(file paths, assert and debug messages, parameter names), on tables such as
the scene table at `0x8021DB40` (name, then init/update/draw/exit pointers
at +0x14..+0x20), and on their direct callers and callees.

| Address | Name | Evidence |
|---|---|---|
| `800063B8` | `DvdLoad_AcquireRequest` | spins until the next request block is idle, clears its fields and records the current heap group |
| `80006450` | `DvdLoad_OpenAndQueue` | DVDOpen on the path, stores the 32-aligned size and destination, posts the request to the loader thread |
| `800064EC` | `DvdLoad_OpenAndQueueCb` | variant of DvdLoad_OpenAndQueue that also stores completion callback/argument and bumps the request count |
| `80006638` | `DvdLoad_ReadSync` | queues a read of a path into a buffer and blocks on the request queue, returning the buffer (Ending .bti files) |
| `800066E4` | `DvdLoad_ReadQueued` | queues a read of a path with completion callback and argument (+0x74/+0x70), returns the buffer |
| `800067D0` | `DvdLoad_SzpAsync` | queues a .szp read with DvdLoad_MountSzpCallback and a new 0x68-byte archive object; returns the archive (res_*.szp loaders) |
| `80006930` | `DvdLoad_SzpSync` | DvdLoad_SzpAsync then waits on the request queue |
| `80006988` | `DvdLoad_ArcSync` | synchronous uncompressed read of a path, then constructs and mounts a JKRMemArchive on the buffer (used by the /Nakamura/up%s loaders) |
| `80006A34` | `DvdLoad_ArcAsync` | the same as DvdLoad_SzpAsync with DvdLoad_MountArcCallback (uncompressed .arc, used by the .szp/.arc room loader) |
| `80006BD8` | `DvdLoad_FinishRequest` | DVDClose on the request and OSSendMessage to signal completion |
| `80006C84` | `DvdLoad_DecompressCallback` | checks the 'Yay0' magic of the read buffer, allocates the output if needed, decompresses with Yay0_Decompress and frees the source |
| `80006D28` | `DvdLoad_MountArcCallback` | if the read data starts with 'RARC', builds a JKRMemArchive on it (uncompressed .arc) |
| `80006D80` | `DvdLoad_MountSzpCallback` | DvdLoad_DecompressCallback then, if the data starts with 'RARC', builds a JKRMemArchive on it |
| `80006E18` | `DvdLoad_PostRequest` | OSSendMessage of a request block to the loader thread queue |
| `80006E4C` | `DvdLoad_ThreadMain` | loader thread: allocates if needed, DVDReadPrio, closes, then calls the post-read and completion callbacks at +0x78/+0x74 |
| `80006FA4` | `DvdLoad_CreateThread` | OSInitMessageQueue + OSCreateThread/OSResumeThread for DvdLoad_ThreadMain |
| `80007018` | `BgJob_Init` | calls BgJob_CreateThread on the job block at 0x803A32A0 |
| `80007040` | `BgJob_Start` | stores a function pointer at job+0x4358 and posts to the job thread's queue (waits on the done queue first) |
| `80007090` | `BgJob_Wait` | OSReceiveMessage on the job thread's done queue (0x803A35D4) |
| `800070C4` | `BgJob_ThreadMain` | thread loop: receive, call the function at +0x4358, send on the done queue |
| `80007144` | `BgJob_CreateThread` | inits both job message queues and creates/resumes the thread running BgJob_ThreadMain (16 KiB stack, prio 0x11) |
| `800071C0` | `Yay0_GetDecompSize` | returns header word +4 rounded up to 32 (decompressed size of a Yay0 block) |
| `800071D0` | `Yay0_Decompress` | Yay0 decoder: flag words from +0x10, link table at header +8, raw bytes at header +0xC |
| `80009584` | `Vec_Distance` | PSVECSubtract then sqrt of the squared length via frsqrte refinement |
| `8000962C` | `Rand_ResetSeed` | stores 1 into the random seed word 0x804CFF78 |
| `80009638` | `Rand_Next` | linear congruential generator: seed = seed*1664525 + 1013904223 at 0x804CFF78, returns the seed (138 callers) |
| `8000965C` | `Math_Atan2S16` | table-driven arctangent (u16 table at 0x8021D238) by octant, returning a 16-bit angle with 0x4000 = 90 degrees |
| `80009964` | `Math_LinePlaneIntersect` | t = dot(n, q - p0) / dot(n, p1 - p0); writes p0 + t*(p1 - p0) |
| `8000B978` | `SceneSelect_Init` | scene descriptor "SELECT" at 0x8021DB40: slot 0 (init: loads the scene resources) |
| `8000B9D4` | `SceneSelect_Update` | scene descriptor "SELECT" at 0x8021DB40: slot 1 (per-frame update, returns the scene status) |
| `8000BA08` | `SceneSelect_Draw` | scene descriptor "SELECT" at 0x8021DB40: slot 2 (GX/J2D drawing) |
| `8000BA2C` | `SceneSelect_Exit` | scene descriptor "SELECT" at 0x8021DB40: slot 3 (teardown/free) |
| `8000BA4C` | `SceneMainGame_Update` | scene descriptor "MAIN GAME" at 0x8021DB68: slot 1 (per-frame update, returns the scene status) |
| `8000BE20` | `SceneMainGame_Draw` | scene descriptor "MAIN GAME" at 0x8021DB68: slot 2 (GX/J2D drawing) |
| `8000BF38` | `SceneMainGame_Exit` | scene descriptor "MAIN GAME" at 0x8021DB68: slot 3 (teardown/free) |
| `8000C188` | `SceneMainGame_Init` | scene descriptor "MAIN GAME" at 0x8021DB68: slot 0 (init: loads the scene resources) |
| `8000C784` | `MainGame_UpdatePause` | creates the pause menu on demand and calls PauseMenu_Update |
| `8000C834` | `MainGame_DrawPause` | calls PauseMenu_Draw from SceneMainGame_Draw |
| `8000CE58` | `SceneOpening_Init` | scene descriptor "OPENING" at 0x8021DBD8: slot 0 (init: loads the scene resources) |
| `8000CEF0` | `SceneOpening_Update` | scene descriptor "OPENING" at 0x8021DBD8: slot 1 (per-frame update, returns the scene status) |
| `8000CF6C` | `SceneOpening_Draw` | scene descriptor "OPENING" at 0x8021DBD8: slot 2 (GX/J2D drawing) |
| `8000CF98` | `SceneOpening_Exit` | scene descriptor "OPENING" at 0x8021DBD8: slot 3 (teardown/free) |
| `8000CFC8` | `SceneStaffRoll_Init` | scene descriptor "STUFFROLL" at 0x8021DC00: slot 0 (init: loads the scene resources) |
| `8000CFE8` | `SceneStaffRoll_Update` | scene descriptor "STUFFROLL" at 0x8021DC00: slot 1 (per-frame update, returns the scene status) |
| `8000D01C` | `SceneStaffRoll_Draw` | scene descriptor "STUFFROLL" at 0x8021DC00: slot 2 (GX/J2D drawing) |
| `8000D03C` | `SceneStaffRoll_Exit` | scene descriptor "STUFFROLL" at 0x8021DC00: slot 3 (teardown/free) |
| `8000D1CC` | `SceneEnding_Init` | scene descriptor "ENDING" at 0x8021DEE8: slot 0 (init: loads the scene resources) |
| `8000D624` | `SceneEnding_Update` | scene descriptor "ENDING" at 0x8021DEE8: slot 1 (per-frame update, returns the scene status) |
| `8000E050` | `SceneEnding_Draw` | scene descriptor "ENDING" at 0x8021DEE8: slot 2 (GX/J2D drawing) |
| `8000E404` | `SceneEnding_Exit` | scene descriptor "ENDING" at 0x8021DEE8: slot 3 (teardown/free) |
| `8000E46C` | `GameArc_MountCallback` | read callback for /Game/game_usa.szp: Yay0-decompresses, builds a JKRMemArchive and stores it with GameArc_Set |
| `8000E4F8` | `SceneBoot_LoadGameArchives` | queues /Game/game_usa.szp with GameArc_MountCallback, then copies res_titl, gameboy, guidemap, res_paus and res_list .szp from the boot archive into ARAM, recording address and size in descriptors at 0x803D34C8..0x803D3518 |
| `8000E7A4` | `SceneBoot_LoadJob` | background job passed to BgJob_Start by SceneBoot_Update; starts audio with the 0xC0000/0xF00000 heaps and loads /ninlogo.pcm |
| `8000E824` | `SceneBoot_Init` | scene descriptor "BOOT" at 0x802FF000: slot 0 (init: loads the scene resources) |
| `8000E938` | `SceneBoot_Exit` | scene descriptor "BOOT" at 0x802FF000: slot 3 (teardown/free) |
| `8000E98C` | `SceneBoot_Update` | scene descriptor "BOOT" at 0x802FF000: slot 1 (per-frame update, returns the scene status) |
| `8000EA14` | `SceneBoot_Draw` | scene descriptor "BOOT" at 0x802FF000: slot 2 (GX/J2D drawing) |
| `8000ECB8` | `SceneTitle_Init` | scene descriptor "TITLE" at 0x802FF0A8: slot 0 (init: loads the scene resources) |
| `8000EDEC` | `SceneTitle_Update` | scene descriptor "TITLE" at 0x802FF0A8: slot 1 (per-frame update, returns the scene status) |
| `8000EF0C` | `SceneTitle_Draw` | scene descriptor "TITLE" at 0x802FF0A8: slot 2 (GX/J2D drawing) |
| `8000EF30` | `SceneTitle_Exit` | scene descriptor "TITLE" at 0x802FF0A8: slot 3 (teardown/free) |
| `8000EF58` | `SceneMovie_Init` | scene descriptor "MOVIE" at 0x802FF0D0: slot 0 (init: loads the scene resources) |
| `8000F020` | `SceneMovie_Update` | scene descriptor "MOVIE" at 0x802FF0D0: slot 1 (per-frame update, returns the scene status) |
| `8000F054` | `SceneMovie_Draw` | scene descriptor "MOVIE" at 0x802FF0D0: slot 2 (GX/J2D drawing) |
| `8000F074` | `SceneMovie_Exit` | scene descriptor "MOVIE" at 0x802FF0D0: slot 3 (teardown/free) |
| `8000F728` | `StaffRoll_LoadArchives` | DvdLoad_SzpAsync of /Kawano/ENGLISH/res_aaa1..4.szp with StaffRoll_LoadResources as callback (from SceneStaffRoll_Init) |
| `80017ADC` | `Room_FindAtPos` | tests the hinted room (high byte of r4) then every 0x30-byte room record with Room_ContainsPoint; returns the room id or -1 |
| `80017FB4` | `Room_ContainsPoint` | per-axis float compares of a point against a room record's bounds |
| `80024474` | `EvtCamera_Start` | event-script CAMERA tag handler (docs/event_scripts.md): gets the event archive and loads the ".cmn" camera file via EvtCamera_LoadCmn |
| `800244EC` | `EvtCamera_StartG` | event-script GCAMERA tag handler (docs/event_scripts.md): variant of EvtCamera_Start that loads a ".cmn" camera file |
| `8002456C` | `EvtCamera_End` | event-script CAMERAEND tag handler (docs/event_scripts.md): ends the event camera on the camera object at 0x803A4C80 |
| `80029A74` | `MapScreen_LoadArchive` | mounts guidemap.szp from its ARAM descriptor (0x803D34DC) and allocates the room tables |
| `80029BA4` | `MapScreen_Create` | builds the guide-map screen (MapScreen_LoadArchive, then the room geometry) |
| `8002B3B4` | `MapScreen_LoadRooms` | second guidemap.szp read (ARAM descriptor 0x803D34DC) building the per-room map pieces |
| `8002D4D0` | `RoomInfo_Load` | reads the RoomInfo JMP table (LightColorR/G/B, Distance, sound_echo_parameter, RoomNo, Thunder, VRbox, DustLv) |
| `8002DA34` | `EventInfo_Load` | reads the EventInfo JMP table (EventArea, EventTime*, EventLoad, EventFlag, EventLock, PlayerStop, EventNo, EventIf) |
| `8002DCA0` | `ObjInfo_AssignChandeliers` | reads ObjInfo entries named "chandelier" (pos_x/y/z, scale_x), finds each one's room with Room_FindAtPos and builds per-room 16-byte chandelier lists |
| `8002DEA8` | `FurnitureInfo_Load` | reads the FurnitureInfo JMP table (dmd_name, furniture_x/y/z, move_level, generate, item_table, sheet_*, telesa_hide ...) |
| `8002EA48` | `FurnitureInfo_LoadAll` | only calls FurnitureInfo_Load |
| `8002EA70` | `MapInfo_LoadRoomTables` | calls RoomInfo_Load, EventInfo_Load and ObjInfo_LoadChandeliers, then applies each room's light colour |
| `80037FB0` | `PauseMenu_LoadLayout` | builds the J2D screen from /pause_1.blo and the gst1..gst4 /timg/cursorb1.bti cursor textures |
| `80038630` | `PauseMenu_LoadArchive` | mounts res_paus.szp from its ARAM descriptor (0x803D3504) with AramArc_StartRead/AramArc_Mount |
| `80038744` | `PauseMenu_Run` | pause menu state machine (676 instructions); calls PauseMenu_LoadLayout |
| `800391D4` | `PauseMenu_Create` | news the 0x138-byte pause menu, constructs its sub-objects and calls PauseMenu_LoadArchive; stores it at 0x804D83C8 |
| `80039304` | `PauseMenu_Update` | runs the per-frame pause menu logic on the global instance |
| `80039328` | `PauseMenu_Draw` | J2D orthographic draw of the pause menu screen |
| `800393CC` | `PauseMenu_Destroy` | deletes the pause menu, its screen and the mounted res_paus archive |
| `8003A430` | `TitleScreen_Load` | mounts res_titl from ARAM and builds the J2D screen from /scrn/testtitl.blo |
| `8003A6FC` | `TitleScreen_Run` | title screen per-frame logic (319 instructions) |
| `8003ABF8` | `TitleScreen_Render` | J2D orthographic draw of the title screen |
| `8003AD50` | `TitleScreen_Free` | releases the title screen resources |
| `8003ADE0` | `TitleScreen_Create` | news the title screen object and calls TitleScreen_Load (from SceneTitle_Init) |
| `8003AE54` | `TitleScreen_Update` | wrapper called by SceneTitle_Update |
| `8003AE7C` | `TitleScreen_Draw` | wrapper called by SceneTitle_Draw |
| `8003AEA0` | `TitleScreen_Destroy` | wrapper called by SceneTitle_Exit; frees and deletes the title screen |
| `8003AF2C` | `J2DTexture_k_Ctor` | J2DPicture-based constructor that installs __vt__12J2DTexture_k |
| `8003BDD4` | `HudTexture_Load` | news a 0x17C-byte J2DNameTexture_k3 from a game-archive resource path and stores it at slot+0x10 |
| `8003CEB4` | `GameHud_LoadGbhTextures` | loads /kawano/base/cgbh.bti, cgbk_kage.tim, back.bti, led.tim, ledcover.tim, led_f.tim |
| `8003D850` | `GameHud_Load` | builds the in-game HUD from /kawano/base/blo/gbf_0.blo, star_1.blo, gbf_1.blo, map_1.blo and the gbnoise textures; creates the life meter, number, timer and element-meter parts (from SceneMainGame_Init) |
| `8003DF88` | `GameHud_Update` | per-frame HUD update, called from SceneMainGame_Update |
| `8003E3D0` | `GameHud_DrawParts` | draws the HUD sub-parts (life meter, element meter, timers) for GameHud_Draw |
| `8003E7B0` | `GameHud_Draw` | HUD draw entry (GX setup, then the screen parts), called from the main-game draw path |
| `8003E900` | `GameHud_Destroy` | frees every HUD part, called from SceneMainGame_Exit |
| `8003EB44` | `SystemFont_Init` | builds a resource font from the embedded 'FONTbfn1' data at 0x80306560 and a 0x5C-byte print object stored at 0x804D8470 (boot init) |
| `8003F638` | `HudNumber_Load` | loads /kawano/2dsub/l_number_sla.bti (digit strip) for the HUD |
| `80040CA8` | `LifeMeter_LoadTextures` | loads /kawano/lifemeter/heartD.bti, heartD2.bti and heartD_KAGE.bti |
| `80041C8C` | `LifeMeter_Create` | calls LifeMeter_LoadTextures (from GameHud_Load) |
| `80041CC4` | `LifeMeter_Destroy` | frees the life-meter textures and object (from GameHud_Destroy) |
| `80041DB8` | `MsgWindow_LoadTextures` | loads /kawano/dmman/m_window1/2/4/5.bti, hand.bti and cursor.bti |
| `8004225C` | `MsgWindow_Run` | message window per-frame logic (508 instructions: text paging, cursor, sound) |
| `800433B4` | `MsgWindow_Render` | draws the window frame, text and cursor with a scissor box |
| `800440D4` | `MsgWindow_Create` | news the message window and calls MsgWindow_LoadTextures (from SceneMainGame_Init) |
| `80044114` | `MsgWindow_Update` | calls MsgWindow_Run on the global window (from SceneMainGame_Update) |
| `80044138` | `MsgWindow_Draw` | GX setup then MsgWindow_Render (from the main-game draw path) |
| `80044160` | `MsgWindow_Destroy` | frees the window textures and deletes the object (from SceneMainGame_Exit) |
| `80044244` | `GoodNight_Create` | news the object and loads /kawano/goodnight/Gnight.bti |
| `800443B4` | `GoodNight_Destroy` | frees the Gnight.bti texture and deletes the object (from SceneMainGame_Exit) |
| `80044420` | `HudTimer_Create` | calls HudTimer_LoadTextures (from GameHud_Load) |
| `80044450` | `HudTimer_Destroy` | frees the timer textures and deletes the object (from GameHud_Destroy) |
| `800444A4` | `HudTimer_LoadTextures` | loads /kawano/newtime/ncolon.bti, ntime.bti and ntime_w.bti |
| `80045DBC` | `EMeter_Create` | calls EMeter_LoadTextures (from GameHud_Load) |
| `80045DEC` | `EMeter_Destroy` | frees the meter textures and deletes the object (from GameHud_Destroy) |
| `80045E40` | `EMeter_LoadTextures` | loads /kawano/emeter/meter_base.bti and the meter parts |
| `800474B8` | `DataSelectMenu_Create` | creates the file-select menu and calls DataSelectMenu_Load |
| `80047A1C` | `DataSelectMenu_Load` | DvdLoad_SzpSync("/Kawano/ENGLISH/res_slct.szp") and builds the menu screens, plus /kawano/dmman/pressed/hakase_icon.bti |
| `80049184` | `DataSelect_LoadSceneEnv` | news the scene environment (assert "cannot new memory (pSceneEnv)" in dataselect.cpp) and relocates its mdl/key/clk data |
| `8004A004` | `DataSelect_Run` | file-select state machine (2826 instructions) |
| `8004CED4` | `DataSelect_Create` | creates the file-select scene objects (menu, scene environment, controller screen, particles); called by SceneSelect_Init |
| `8004CF6C` | `DataSelect_Update` | file-select update (DataSelect_Run, model animation, particles); called by SceneSelect_Update |
| `8004CFBC` | `DataSelect_Draw` | file-select draw (3D scene, menu, controller screen, particles); called by SceneSelect_Draw |
| `8004D014` | `DataSelect_Destroy` | file-select teardown; called by SceneSelect_Exit |
| `800510D4` | `ControllerScreen_LoadArchive` | DvdLoad_SzpAsync("/Kawano/ENGLISH/res_cont.szp") |
| `80051164` | `ControllerScreen_LoadLayout` | builds the J2D screen from /controller_2.blo and its 'mesm'/'mesc' panes |
| `80051774` | `ControllerScreen_Create` | news the controller-layout screen and loads its archive with ControllerScreen_LoadArchive |
| `80051908` | `ListScreen_LoadArchive` | mounts res_list.szp from its ARAM descriptor (0x803D3518) with AramArc_StartRead/AramArc_Mount |
| `800531B8` | `ListScreen_Create` | news the list screen and calls ListScreen_LoadArchive |
| `80053224` | `ListScreen_Update` | list-screen per-frame update wrapper |
| `80053248` | `ListScreen_Draw` | J2D orthographic draw of the list screen |
| `8005332C` | `ListScreen_Destroy` | frees and deletes the list screen |
| `80055F30` | `ResCrcl_Load` | news an object and DvdLoad_SzpAsync("/Kawano/res_crcl.szp") (from GameHud_Load) |
| `800560D0` | `ListScreen_LoadLayout` | builds the J2D screen from /kawano/list/blo/sgb_1.blo |
| `80057904` | `ResHisc_Load` | news a 0x7C-byte object and DvdLoad_SzpAsync("/Kawano/res_hisc.szp") |
| `80066DB8` | `AramArc_StartRead` | allocates desc->size bytes and starts the ARAM-to-RAM transfer of an archive copied to ARAM at boot (handle stored at +0x10) |
| `80066E24` | `AramArc_Mount` | waits for the ARAM transfer, Yay0-decompresses it into a new buffer, frees the packed copy and builds a JKRMemArchive |
| `80066ED0` | `AramArc_Load` | AramArc_StartRead and AramArc_Mount in one call |
| `80066FAC` | `GameArc_Set` | stores the game archive pointer at 0x804D8738 (only caller: GameArc_MountCallback) |
| `80066FB4` | `GameArc_Get` | returns the game archive pointer at 0x804D8738 (82 callers, all resource/param loaders) |
| `800B9E90` | `Mission_SwitchTeidenInfo` | global wrapper for MissionMode_SwitchTeidenInfo, called from an event-script tag |
| `800B9F50` | `Mission_FindToolData` | MissionMode_FindToolData on the global MissionMode (0x804D8C60); used by every JMP table reader |
| `800BA2D4` | `Jmp_HashString` | string hash h = ((h << 8) + byte) mod 33554393, the same hash as Jmp_HashName |
| `800BA328` | `Angle_DegToS16` | wraps a degree value into [0, 360) and scales by 65536/360 to an integer angle |
| `800BA380` | `Rand_Float01` | (Rand_Next() % 10000) / 9999.0f |
| `800BA57C` | `TBaseParam_Init` | writes __vt__10TBaseParam, the name pointer and 16-bit hash, and appends the parameter to the owner's linked list |
| `800BA5CC` | `Param_HashName` | Jmp_HashString truncated to 16 bits (the parameter-name key stored by TBaseParam_Init) |
| `800BAB4C` | `MissionMode_LoadMap` | MissionMode vtable slot 3: sprintf "/Map/map%d.szp", DvdLoad_SzpSync, wraps every JMP file in a ToolData and registers CharacterInfo/EnemyInfo/ObserverInfo/ObjInfo/KeyInfo/GeneratorInfo |
| `800BAD3C` | `MissionMode_LoadCollision` | MissionMode vtable slot 4: loads /jmp/PolygonInfo and /col.mp, then /param/ctp parameters |
| `800BAD88` | `MissionMode_LoadSoundPolygons` | called by MissionMode_LoadCollision; passes the map collision to the SoundPolygonInfo reader |
| `800BAE14` | `MissionMode_SwitchTeidenInfo` | mode 0/1 swaps the Teiden{Enemy,Character,Observer,Key}Info tables with the normal ones (power-cut variants) |
| `800BB05C` | `MissionMode_FindToolData` | gets the 'JMP ' resource by name from the map archive and returns the matching registered ToolData |
| `800BBB64` | `MapCol_ReadSoundPolygonInfo` | finds the SoundPolygonInfo JMP table and hashes sound_material / sound_echo_switch |
| `800BC8CC` | `MapCol_GetSoundPolygon` | reads SoundPolygonInfo for a collision polygon and passes it to the audio code |
| `800BC9C0` | `MapCol_GetPolygonInfo` | returns Mission_FindToolData("PolygonInfo") |
| `800BCA60` | `ToolData_Attach` | stores a JMP data pointer at ToolData+4, returns false for null |
| `800BCA88` | `ToolData_GetInt` | JMP field lookup by Jmp_HashName; reads the masked and shifted integer of entry n |
| `800BCB24` | `ToolData_GetWord` | JMP field lookup; returns the raw 32-bit field |
| `800BCBAC` | `ToolData_GetBool` | JMP field lookup; writes (masked field != 0) as a byte |
| `800BCC4C` | `ToolData_GetString` | JMP field lookup; returns a pointer to the field's inline string |
| `800BCCD4` | `ToolData_GetFloat` | JMP field lookup; lfsx of the field into the output float |
| `800C4F04` | `StaticInit_TelesaManagerParams` | .ctors entry: builds the /param/th/TelesaManager.prm parameter set (mReplaceFrame, mBallAppear, mBombAppear ...) |
| `800C5AB0` | `EnHeyMask_Ctor` | sets __vt__9EnHeyMask (with an EnThrowUp member) and registers its EnHeyMask.prm / EnThrowUpMask.prm parameters |
| `800C62DC` | `EnHeyMask_GetParamPath` | __vt__9EnHeyMask slot 15: returns "/param/th/EnHeyMask.prm" |
| `800C6620` | `EnZenmai_GetParamPath` | __vt__8EnZenmai slot 15: returns "/param/th/EnZenmai.prm" |
| `800C6A98` | `EnemyTypicalStrategy_Ctor` | sets __vt__20EnemyTypicalStrategy and builds its member strategies (EnFrighten, EnAppear, EnElementFire/Ice/Water ...) |
| `800CB7F4` | `StaticInit_EnBasicTsuriParams` | .ctors entry: builds the /param/th/EnBasicTsuri.prm parameter set (mBasisFrame, mRepeatTableCol) |
| `800CCA3C` | `StaticInit_EnPianistParams` | .ctors entry: builds the /param/th/EnPianist.prm parameter set (mGenRange, mAttackWait, mScMaxHeight ...) |
| `800CDB7C` | `EnAtkToritsuki_LoadParams` | EnAttack_LoadParamFile("/param/th/EnAtkToritsuki.prm") |
| `800CE76C` | `StaticInit_EnAtkToritsuki` | .ctors entry: EnAttackBase.prm defaults (mNumGacha, mSuccessShikii, mDamage) and the state table holding EnAtkToritsuki_LoadParams |
| `800D0948` | `EnMarioItem_LoadParams` | __vt__11EnMarioItem slot 30: sprintf "/param/th/EnItem_%s.prm" with the object-type name, Param_Load |
| `800D0BEC` | `EnNegativeItem_LoadParams` | __vt__14EnNegativeItem slot 30: Param_Load of EnThrowUpMkinoko.prm or EnFiniteKinoko.prm |
| `800D0ED4` | `EnFiniteItem_Ctor` | sets __vt__12EnFiniteItem (with an EnItemThrowUp member) and registers the EnFiniteItem.prm parameters mIgnoreTime/mBlinkFeq/mBlinkLife/mLife |
| `800D15A8` | `EnHeartItem_LoadParams` | __vt__11EnHeartItem slot 30: EnHeartItem_%s.prm, EnThrowUpItemHeart.prm or EnFiniteItemHeart.prm |
| `800D1B54` | `EnJewel_LoadParams` | __vt__7EnJewel/__vt__7EnCrown slot 30: Param_Load("/param/th/EnFiniteRdiamond.prm") |
| `800D1F2C` | `EnPearl_Ctor` | EnFiniteItem/EnJewel base setup, final vtable __vt__7EnPearl |
| `800D2244` | `EnPearl_LoadParams` | __vt__7EnPearl slot 30: Param_Load of EnFinitePearl.prm (or EnFiniteRdiamond.prm) |
| `800D2378` | `EnGold_LoadParams` | __vt__6EnGold slot 30: Param_Load("/param/th/EnFiniteRdiamond.prm") |
| `800D2450` | `EnElementJewel_Ctor` | EnFiniteItem/EnJewel base setup, final vtable __vt__14EnElementJewel |
| `800D2D74` | `StaticInit_EnKeyParams` | .ctors entry: builds the /param/th/EnKey.prm and EnNegativeItem.prm parameter sets |
| `800D59B4` | `EnAtkSyougeki_Ctor` | EnAttackBase base, final vtable __vt__13EnAtkSyougeki, registers mAttackType/mDamage |
| `800D5BE4` | `EnAtkSyougeki_LoadParams` | EnAttack_LoadParamFile("/param/th/EnAtkSyougeki.prm") |
| `800D6320` | `StaticInit_EnAtkSyougeki` | .ctors entry: EnAttackBase.prm defaults (mSyougekiRange, mFrame, mWeight, mShake) and the state table holding EnAtkSyougeki_LoadParams |
| `800D72D8` | `StaticInit_EnTreeParams` | .ctors entry: builds the EnSeed/EnBlossom/EnNut/EnKareki .prm parameter sets |
| `800DA498` | `EnemyParam_Ctor` | per-object-type 0x218-byte record: registers the /param/Enemy.prm parameters (mHitDamage, mSpeedUnseen, mSpeedFight, mEyesight, mLightBindFrame ...) with defaults |
| `800DA978` | `EnTypesManager_Create` | news a Koga::EnTypesManager, constructs 381 EnemyParam_Ctor records of 0x218 bytes and stores it at 0x804D8C80 |
| `800DA9EC` | `EnTypesManager_Destroy` | calls the virtual destructor of the EnTypesManager at 0x804D8C80 and clears the pointer |
| `800DAA30` | `EnTypesManager_LoadCtpParams` | for each of the 381 object types: sprintf "/param/ctp/%s.prm" with the type name and Param_Load into a 0x218-byte record |
| `800DAB18` | `ObjType_FindByName` | scans the 381 object-type entries comparing Jmp_HashString and strcmp of ObjType_GetName; returns the index or -1 |
| `800DABA4` | `ObjType_FindByJmpName` | reads the "name" string field of a JMP entry and returns ObjType_FindByName |
| `800DC97C` | `StaticInit_EnElementParams` | .ctors entry: builds the EnElementFire/Ice/Water .prm parameter sets |
| `800DDDD8` | `EnAttack_LoadParamFile` | Param_Load of the strategy's parameter block (virtual at +0x70) from a /param/th path in the game archive |
| `800DDF9C` | `EnAtkPunch_Ctor` | EnAttackBase base, final vtable __vt__10EnAtkPunch, registers mAttackType/mDamage |
| `800DE1DC` | `EnAtkPunch_LoadParams` | EnAttack_LoadParamFile("/param/th/EnAtkPunch.prm") |
| `800DF040` | `EnAtkBanaoba_Ctor` | EnAttackBase/EnAtkActionBase base, final vtable __vt__12EnAtkBanaoba, loads EnAtkBanaoba.prm |
| `800DF998` | `EnBanana_LoadParams` | __vt__8EnBanana slot 3: loads /param/th/EnBanana.prm or /param/th/EnThrowUp_banana.prm |
| `800E0684` | `StaticInit_EnBanana` | .ctors entry: EnAttackBase.prm defaults (mDirRange, mSlipPow, mTailColor ...) and the banana state table |
| `800E0EF0` | `EnAtkSpearBase_Ctor` | EnAttackBase base, final vtable __vt__14EnAtkSpearBase (10 callers) |
| `800E1B88` | `EnAtkSpear_LoadParams` | EnAttack_LoadParamFile("/param/th/EnAtkSpear.prm") |
| `800E1DEC` | `EnAtkSpear2_LoadParams` | EnAttack_LoadParamFile("/param/th/EnAtkSpear2.prm") |
| `800E2084` | `EnAtkSpearDance_LoadParams` | EnAttack_LoadParamFile("/param/th/EnAtkSpearDance.prm") plus path setup |
| `800E2908` | `EnAtkKarakuri_Ctor` | EnAtkSpearBase base, final vtable __vt__13EnAtkKarakuri |
| `800E2D20` | `EnAtkKarakuri_LoadParams` | picks /param/th/EnAtkKarakuri.prm, EnAtkKarakuri2.prm or EnAtkKarakuri3.prm and calls EnAttack_LoadParamFile |
| `800E34F8` | `StaticInit_EnAtkSpear` | .ctors entry: EnAttackBase.prm defaults (mMoveFrame, mNumOrooro, mRailAcc ...) and the spear/karakuri state tables holding EnAtkSpear*_LoadParams |
| `800ECFD4` | `AEnHeartItemEscape_Ctor` | EnHeartItem base, final vtable __vt__18AEnHeartItemEscape, registers EnHeartItem.prm mFirstOmega/mOmegaDecay/mRadius |
| `800ED7B4` | `EnFrightenBase_Ctor` | final vtable __vt__14EnFrightenBase, registers EnFrighten.prm mFrightenRate |
| `800ED9FC` | `EnHeartItem_Ctor` | final vtable __vt__11EnHeartItem, registers EnHeartItem.prm mFirstOmega/mOmegaDecay/mRadius/mHeight/mTrans |
| `800EDB90` | `EnBanana_Ctor` | EnAttackBase base, final vtable __vt__8EnBanana with an EnThrowUp member and sGravity/sFriction parameters |
| `800EDE10` | `EnAtkKage_Ctor` | EnAttackBase/EnAtkActionBase base, final vtable __vt__9EnAtkKage |
| `800EE018` | `EnMarioItem_Ctor` | EnFiniteItem base, final vtable __vt__11EnMarioItem, registers EnItem.prm mFlagOnId |
| `800EE6EC` | `EnAtkToritsuki_Ctor` | EnAttackBase base, final vtable __vt__14EnAtkToritsuki |
| `800EE880` | `EnFrighten_Ctor` | EnFrightenBase base, final vtable __vt__10EnFrighten |
| `800F2784` | `DemoRes_LoadMdl` | if the name contains ".mdl", fetches it from the given archive (vtable +0x18) or reads it from disc; only caller DemoActor_LoadMorph |
| `800F2828` | `DemoRes_LoadKey` | if the name contains ".key", fetches it from the given archive or reads it from disc; only caller DemoActor_LoadMorph |
| `800F28CC` | `DemoRes_LoadBasForKey` | copies a ".key" name, replaces the ".key" suffix with ".bas" and fetches that file from the archive or disc; only caller DemoActor_LoadMorph |
| `800F2990` | `DemoRes_LoadSls` | if the name contains ".sls", fetches the vertex-morph shape file from the archive or disc; only caller DemoActor_LoadMorph |
| `800F2A34` | `DemoRes_LoadSlk` | if the name contains ".slk", fetches the vertex-morph key file from the archive or disc; only caller DemoActor_LoadMorph |
| `800F3590` | `EvtCamera_LoadCmn` | if the name contains ".cmn", fetches the camera file from the archive or disc; called only by the CAMERA/GCAMERA starters |
| `800F3D2C` | `EvtPathLight_Stop` | event-script PATHLIGHTEND tag handler: clears the active light file pointer 0x804D8C88 |
| `800F3D38` | `EvtPathLight_Start` | event-script PATHLIGHT tag handler: loads a ".lig" light file from the event archive or disc, relocates its three offsets and stores it at 0x804D8C88 |
| `800F3E60` | `EvtPathLight_StartG` | event-script GPATHLIGHT tag handler: same as EvtPathLight_Start after resetting the archive-name buffer from 0x8021DA40 |
| `800FCDA4` | `AEnAtUpper_Ctor` | EnAttackBase base, final vtable __vt__10AEnAtUpper |
| `800FCF88` | `AEnAtUpper_LoadParams` | EnAttack_LoadParamFile("/param/th/AEnAtUpper.prm") |
| `800FDCAC` | `AEnAtThrow_Ctor` | EnAttackBase base, final vtable __vt__10AEnAtThrow |
| `800FEBE0` | `AEnAtSkull_Ctor` | EnAttackBase base, final vtable __vt__10AEnAtSkull |
| `800FF79C` | `AEnAtCar_Ctor` | EnAttackBase base, final vtable __vt__8AEnAtCar |
| `80100084` | `AEnAtPlane_Ctor` | EnAttackBase base, final vtable __vt__10AEnAtPlane |
| `80105C58` | `StaticInit_AEnFamilyParams` | .ctors entry: builds the /param/AEnFamily.prm parameter set (sAlphaSpeed, sAppearAngle, sPercentAttackThrow ...) |
| `80109044` | `StaticInit_AEnDogParams` | .ctors entry: builds the /param/AEnDog.prm parameter set (sPercentHowl, sHowlEvent, sDistDash ...) |
| `8010C03C` | `StaticInit_AEnTwinsParams` | .ctors entry: builds the /param/AEnTwins.prm parameter set (sGravity, sWallRef, sBoundCount ...) |
| `8010C7BC` | `AEnToy_GetParamPath` | __vt__6AEnToy slot 15: returns "/param/th/EnHeyMask.prm" |
| `8010FD0C` | `StaticInit_AEnPoltergeistParams` | .ctors entry: builds the /param/AEnPoltergeist.prm parameter set (sFrameNormal, sFrameThrow) |
| `80110C0C` | `StaticInit_AEnItemBombParams` | .ctors entry: builds the /param/th/AEnItemBomb.prm parameter set (sCallSoundY, sFramePika, sFrameJibaku ...) |
| `801154D4` | `SceneData_LoadScdSco` | if the names contain ".scd" / ".sco", fetches both cutscene files from the archive or disc into +0x20C/+0x210 and post-processes the .scd |
| `801180E4` | `BtiRes_Load` | if the name contains ".bti", fetches the texture from the given archive or reads it from disc |
| `80121884` | `GbhModel_LoadArchive` | reads gameboy.szp from its ARAM descriptor (0x803D34C8), Yay0-decompresses and mounts it |
| `80121944` | `GbhModel_Create` | news the Game Boy Horror model object and loads its archive |
| `801219C4` | `GbhModel_Destroy` | frees the Game Boy Horror model |
| `801219FC` | `GbhModel_Update` | animation update of the Game Boy Horror model |
| `80121AFC` | `GbhModel_Draw` | draws the Game Boy Horror model |
| `801249C4` | `ATestData_Create` | allocates the test-data object, asserting "!!stop!! cannot new memory (testData)" (Ajioka/src/ATestData.cpp), then initialises it |
| `80124A48` | `ATestData_Init` | gets the game archive (asserts "mArc == NULL"), news two sub-objects asserting "cannot new memory (mWaterManager)" (ATestData.cpp) |
| `8015C328` | `SaEnAtBodyPress_Ctor` | EnAttackBase base, final vtable __vt__15SaEnAtBodyPress |
| `8015FE9C` | `ParticleMgr_Emit` | takes an emitter from the manager's free list, links it into the active list and initialises it from a 'KH_E' particle resource and up to two textures (44 callers, all effect spawners) |
| `80160138` | `ParticleMgr_Update` | frees finished emitters and updates the active ones; prints "Emits %d Ptcls %d Chldn %d" when the never-set debug byte 0x804D8E04 is 1 |
| `801650D4` | `Effect_EmitHeartOb` | ParticleMgr_Emit with heart2ob.pcr, heart_ob.bti and ps_ball.bti at a position |
| `80165244` | `Effect_EmitHeart` | ParticleMgr_Emit with heart2.pcr, heart_32.bti and ps_ball.bti at a position |
| `801653FC` | `Effect_EmitRiceShrimp` | emits kome_c.pcr/rice.bti and ebi_c.pcr/ebi.bti particles |
| `80165654` | `Effect_EmitElementGhost` | emits the kobk_el_fire.pcr / kobk_el_ice1.pcr / kobk_el_ice2.pcr element-ghost particles |
| `80165D40` | `Effect_EmitElePoo` | emits eleyapoo_a.pcr / elemapoo_a.pcr / elemopoo_a.pcr particles with glow, ice and water-ball textures |
| `80167350` | `Effect_EmitTelesaMoku` | emits mari_en.pcr, mari_moku.pcr, telesa_moku.pcr, telesa_mokuwa.pcr and telesa_senko.pcr smoke/flash particles |
| `80167A94` | `DataSelect_EmitMenuSmoke` | emits menu_a_60.pcr with 2d_smoke1_64.bti (from DataSelect_Create) |
| `80167BE4` | `Effect_EmitCoin` | emits coin_ef.pcr with star5_03.bti and ps_6kaku.bti |
| `80167D54` | `Effect_EmitSuiWarp` | emits sui_warp_a.pcr and sui_warp_b.pcr with ps_ball.bti and ice_smok.bti |
| `801680FC` | `Effect_EmitKoopa` | emits the Koopa boss particles (kpa_fire_ato_a/b/c.pcr, obake_s3.bti, kaen_ok.bti); called from the Koopa state functions |
| `801697B8` | `Effect_EmitCandleHigh` | emits candle_high.pcr with honoo1.bti |
| `80169924` | `Effect_EmitTakarabako` | emits takarabako.pcr (treasure chest) with star6_ex.bti |
| `8016BDE4` | `Effect_EmitFireworks` | emits fireworks.pcr / fireworks_r.pcr / fireworks_y.pcr / fireworks_b.pcr with fireworks.bti |
| `8016E640` | `Effect_EmitDanroFire` | emits danro_fire.pcr and danro_hinoko.pcr (fireplace fire and sparks) with honoo1.bti and ps_ball.bti |
| `80170374` | `SparkEffect_Alloc` | allocates the spark effect object, OSPanic "KOHNO Cant Alloc SparkE" in spark_hmachine.cpp on failure |
| `801705DC` | `SparkEffect_Emit` | emits birispa1.pcr and pachi1.pcr with starx1d.bti, ps_glow.bti and ps_ball.bti |
| `801858E4` | `SaveMgr_Init` | calls MemCard_Init on the global card state (from the boot code) |
| `80185910` | `SaveMgr_Poll` | calls MemCard_PollSlot (from the main loop) |
| `80185938` | `SaveMgr_GetStatus` | calls MemCard_GetStatus (4 callers in the reset/disc-error path) |
| `80185960` | `SaveMgr_RequestFormat` | calls MemCard_RequestFormat (from DataSelect_Run) |
| `80185A20` | `MemCard_ThreadEntry` | thread entry passed to OSCreateThread; runs MemCard_ThreadLoop |
| `80185A4C` | `MemCard_PollSlot` | CARDProbe on slot A; posts a mount request on insertion and an unmount request on removal |
| `80185AF0` | `MemCard_RequestFormat` | when idle and the state is 4, posts command 2 (format) to the card thread |
| `80185B3C` | `MemCard_RequestSave` | when idle and the state is 1 or 2, posts command 3 (save) to the card thread |
| `80185B94` | `MemCard_Init` | CARDInit, resets the save buffers, inits the request queue and creates/resumes the memory-card thread |
| `80185C18` | `MemCard_ThreadLoop` | receives commands: 0 mount, 1 unmount, 2 format, 3 save; clears the busy byte after each |
| `80185CA0` | `MemCard_GetStatus` | returns 7 while busy, otherwise maps the card state through a jump table to a status code |
| `80185D28` | `MemCard_DoMount` | CARDProbeEx, then MemCard_MountAndCheck, MemCard_LoadSave and MemCard_CheckFreeBlocks |
| `80185E04` | `MemCard_DoUnmount` | CARDUnmount and resets the in-memory save data |
| `80185E40` | `MemCard_DoFormat` | CARDFormat of slot A |
| `80185E8C` | `MemCard_DoSave` | CARDOpen (CARDCreate if missing), MemCard_WriteSaveFile, CARDClose |
| `80185F28` | `MemCard_MountAndCheck` | CARDMount then CARDCheck, recording the result in the card state |
| `80186008` | `MemCard_LoadSave` | CARDOpen of the save file, MemCard_ReadSaveFile, CARDClose |
| `80186058` | `MemCard_CheckFreeBlocks` | CARDFreeBlocks to decide whether a new save file fits |
| `80186290` | `MemCard_WriteSaveFile` | CARDWrite of the save image (stamped with OSGetTick), then MemCard_SetFileStatus |
| `801863CC` | `MemCard_ReadSaveFile` | CARDRead of the save file, status check and copy into the game's save data |
| `801865A0` | `SaveFile_SetComment` | writes "Luigi's Mansion" and "Last saved on %d/%d" (from OSTicksToCalendarTime) into the save comment |
| `80186618` | `MemCard_SetFileStatus` | CARDGetStatus/CARDSetStatus to set the file's icon, banner and comment offsets |
| `8018712C` | `UpModel_Load` | event-script tag handler: sets per-id light colour/parameters, then loads the /Nakamura/up%s close-up model archive with one of two loaders |
| `80187908` | `ObjArc_GetGeb` | returns the geb pointer at slot +0x0C |
| `80187974` | `ObjArc_GetTxp` | bounds-checked txp lookup by index (slot +0x20 count, +0x24 array) |
| `801879B0` | `ObjArc_GetPth` | bounds-checked pth lookup by index (slot +0x10 count, +0x14 array) |
| `80187A70` | `ObjArc_GetTmb` | bounds-checked tmb lookup by index (slot +0x28 count, +0x2C array); used by Tmb_GetValue |
| `80187AAC` | `ObjArc_GetClk` | bounds-checked clk lookup by index (slot +0x30 count, +0x34 array) |
| `80187AE8` | `ObjArc_GetBas` | bounds-checked bas lookup by index (slot +0x38 count, +0x3C array) |
| `80187B24` | `ObjArc_LoadAll` | stores the archive in its 0x40-byte slot of 0x80389B68 and runs the six loaders in the table at 0x8038DCE8 (txp, pth, tmb, clk, bas, geb); called by CharArc_Load |
| `80187E7C` | `ObjArc_LoadPths` | loads every /pth file of an object archive into slot +0x10/+0x14, relocating the +0x28/+0x2C offsets once |
| `8018810C` | `ObjArc_LoadClks` | loads every /clk file of an object archive into slot +0x30/+0x34 and relocates each with Clk_Relocate |
| `80188220` | `ObjArc_LoadBas` | loads every /bas file of an object archive into slot +0x38/+0x3C |
| `80188324` | `ObjArc_LoadGeb` | loads the first /geb file of an object archive into slot +0x0C |
| `801883F8` | `CharArc_ExistsAsArc` | copies the character's archive path from the 0x34-stride table at 0x8034E46C (/model/luige.szp ...), swaps the extension to ".arc" and asks the game archive whether it exists |
| `80188594` | `Sound_Init` | game sound start-up called by SceneBoot_LoadJob with heap sizes 0xC0000/0xF00000; calls AudioSys_Init |
| `8018D4AC` | `AudioSys_Init` | stores the /AudioRes/Banks/, /AudioRes/Seqs/, /AudioRes/Stream/ directories and AudioRes/JaiInit.aaf, then initialises the audio system |
| `8018E90C` | `AudioSys_LoadInitData` | by mode byte +0x40 loads JaiInit.bld, JaiInit.aaf, or the .bld falling back to the .aaf |
| `8018E990` | `AudioSys_LoadInitBld` | if JaiInit.bld exists (DVDConvertPathToEntrynum), loads it and copies its offset-table strings (Seqs/JaiSeInf.bst, JaiSqInf.bst, JaiStInf.bst, JaiArcS.hed names) |
| `8018EA8C` | `AudioSys_LoadInitAaf` | loads and parses AudioRes/JaiInit.aaf (213 instructions) |
| `80196058` | `AudioSys_LoadSoundInfo` | loads Seqs/JaiSeInf.bst, Seqs/JaiSqInf.bst and Seqs/JaiStInf.bst (sound-effect, sequence and stream info tables) |
| `80196BB0` | `AudioSys_FileExists` | builds the audio path and returns DVDConvertPathToEntrynum != -1 |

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
