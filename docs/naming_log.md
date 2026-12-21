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

### Game classes: constructors, destructors, factories and strategy states

Descriptive names (ours) from C++ class structure. The class part of each name
comes from the class's own RTTI name, found through the vtable the function
stores or occupies. The rules, applied mechanically:

- `_Ctor`: stores the class vtable at `this+0x00` after calling base constructors.
- `_Dtor`: null check, stores the class vtable first, tests the "delete" flag, and is slot 2 of that vtable. `_DtorThunk` adjusts `this` and jumps to it.
- `_Create`: entry in the enemy/strategy factory table at `0x80365A60`; placement-new of the class size, then its `_Ctor`.
- `_ExecState` / `_EnterState`: vtable slots 7 and 8 of strategy classes, which index the class's state table by the current state number at `+0x0E`. `_...Thunk` variants adjust `this` for a secondary vtable.

824 names follow these rules; 134 more were checked by hand and are listed with their evidence below.

| Address | Name | Evidence |
|---|---|---|
| `800083A4` | `Wipe_SetKind` | event_scripts.md: WIPEKIND stores the screen wipe type at 0x803A3810+4 |
| `800083B4` | `Wipe_SetTime` | event_scripts.md: WIPETIME stores the wipe time at 0x803A3810+8 |
| `8001B3D4` | `Door_SetLocked` | event_scripts.md: KEYLOCK/KEYUNLOCK call it with (door, 1/0) |
| `800203D4` | `Camera_Shake` | event_scripts.md: CAMSHAKE calls it on the camera with a constant; also used by boss attacks |
| `8002459C` | `EvtCamera_EndFast` | event_scripts.md: CAMENDFAST ends the event camera immediately |
| `80024774` | `EvtCamera_SetTarget` | event_scripts.md: CAMTARGET/CAMTARGET2 point the camera at a position (mode 0/1) |
| `8003CDC0` | `GameHud_SetFullScreen` | event_scripts.md: FULLSCREEN sets the flag at 0x804D8432 to 1 |
| `8003CDCC` | `GameHud_SetNormalScreen` | event_scripts.md: NORMALSCREEN clears the flag at 0x804D8432 |
| `80043BD4` | `MsgWindow_SetText` | event_scripts.md: shows the built message/script text in the selected window (SAY, SPEAK) |
| `80043DBC` | `MsgWindow_Close` | event_scripts.md: CLOSEWINDOW closes window w |
| `80043E04` | `MsgWindow_CloseAll` | event_scripts.md: END closes the windows with it |
| `80043EAC` | `MsgWindow_SetColor` | event_scripts.md: COLOR keeps 0-20 per window |
| `80043F14` | `MsgWindow_SetChoice` | event_scripts.md: registers a choice line (four slots of 128 bytes) |
| `80058368` | `MdlInst_Ctor` | returns this after MdlInst_Init; called by every .mdl user (StaffRoll_LoadResources, DataSelect_LoadSceneEnv, UpModel loaders) |
| `80058398` | `MdlInst_Init` | format_mdl.md: model instance set-up with s3dmodel.cpp asserts (lines 0x77/0x82); allocates the joint/envelope matrix arrays |
| `800587FC` | `MdlInst_Dtor` | deletes the matrix buffer at +0x14, then this when the flag argument is > 0 (destructor shape) |
| `8005B2C4` | `Key_AimJointZKeepY` | format_mdl_anim.md override bit 2: points a joint matrix's Z axis at a target, rebuilding X = Y x Z and Y = Z x X; keyframe.cpp "key gaiseki error" (cross product) asserts |
| `8005B420` | `Key_AimJointZKeepX` | override bit 1: points the Z axis at a target keeping X as reference (Y = Z x X, then X); same keyframe.cpp asserts |
| `8005B57C` | `Key_MtxFromOverrideQuat` | format_mdl_anim.md: builds the joint matrix from the override quaternion at +0x34 (bits 3 and 8); only caller Key_CalcJointTree |
| `80061814` | `Character_NoControlAll` | event_scripts.md: ALLNOCONTROL sets flag 0x10 on every actor and resets actions |
| `8006188C` | `Character_ControlAll` | event_scripts.md: ALLCONTROL clears flag 0x10 on every actor |
| `800618C4` | `Character_StopAll` | event_scripts.md: ALLSTOP sets actor flag 0x40 on every actor (34 callers) |
| `8006191C` | `Character_StartAll` | event_scripts.md: ALLSTART clears actor flag 0x40 on every actor |
| `800627E8` | `EvtScr_FindNextTag` | event_scripts.md: reader of the tag-name table that finds the next tag from the current position (used by jumps and CASE search) |
| `800628AC` | `EvtScr_CopyLineToWindow` | event_scripts.md: SAY copies the rest of the script line into the current window |
| `80062A64` | `EvtScr_BuildMessage` | event_scripts.md: SPEAK walks the message file to line n and builds the window text with colour escapes |
| `80062C38` | `EvtScr_CopyChoiceLine` | event_scripts.md: CHOICE copies a line to a choice slot |
| `80062D68` | `EvtScr_ReadIntArg` | event_scripts.md out-of-line integer reader: skip one byte, copy up to ')' and atoi |
| `80062DFC` | `EvtScr_ReadParenInt` | integer reader used by the message builder: checks for '(' then copies to ')' and atoi (colour codes) |
| `80062E84` | `EvtScr_ReadStringArg` | event_scripts.md out-of-line string reader: skip one byte, copy up to the next '"' |
| `80062EE8` | `EvtScr_RunActorCommand` | event_scripts.md: the ACTOR command; reads the actor name and one sub-tag and runs its actor handler |
| `80065FA4` | `EvtScr_GetFlag` | returns bit (n & 7) of byte (n >> 3) of the 256 script flags at context +0x659 (event_scripts.md) |
| `80065FDC` | `EvtScr_SetFlag` | sets bit n of the script flags at context +0x659 (67 callers test the same array via EvtScr_GetFlag) |
| `8006601C` | `EvtScr_ClearFlag` | clears bit n of the script flags at context +0x659 |
| `80066FBC` | `SaveSlot_Init` | memset of a 0x3B0-byte save slot to 0 followed by default values; used when resetting, clearing or failing to read a slot |
| `80067108` | `SaveSlot_StoreGame` | copies the running game's progress tables (0x2D and 0x44-entry loops over 0x803CDEB0 data) into a save slot; only caller SaveData_StoreCurrentGame |
| `80067CB0` | `Character_SetPos` | event_scripts.md: POS sets the actor's position |
| `800681E8` | `Character_SetActionByName` | event_scripts.md: ACT sets the actor's action/animation by name |
| `80068F04` | `Character_Create` | character.cpp "Character init failed": type 1 -> 0x13A4-byte Player (Player_Ctor), 0xB3 -> 0x1458-byte KtOyadama (KtOyadama_Ctor), else 0x790-byte Character_Ctor |
| `80069148` | `Character_Ctor` | calls MoveObj_Ctor, stores __vt__9Character, loads the character's model instance (MdlInst_Ctor) |
| `800781F8` | `Vec_Normalize` | PSVECMag; writes the zero vector when the length is below 1e-4, otherwise scales by 1/length into the output |
| `8007B158` | `RailInfo_DebugDrawAll` | calls RailInfo_DebugDraw for each of RailInfo_CountUsed rails; reached from MainGameMgr_Draw only when bit 0x02 of the u16 at +0x40 is set |
| `800874EC` | `Thunder_Strike` | event_scripts.md: THUNDERN/THUNDERN2 lightning at a position |
| `80092568` | `RailInfo_CountUsed` | reads the RailInfo tool data (Mission_FindToolData "RailInfo") and counts entries whose "use" field is 1 |
| `80092608` | `RailInfo_GetName` | returns the "name" string of the n-th RailInfo entry with use==1 |
| `800926BC` | `RailInfo_GetTotalLength` | sums RailInfo_GetSegmentLength over nodes 0..count-2, returning -1 on failure |
| `80092748` | `RailInfo_CalcPosAtDistance` | RailInfo_FindSegmentAtDistance, then lerps node centres and builds a basis from node normal and segment direction (cross products, Mtx_FromAxes) |
| `80092884` | `RailInfo_CalcFrameAtDistance` | splits a distance along the rail into a segment and fraction (RailInfo_GetSegmentLength loop), interpolates node centres, normals and directions, and builds an orientation (Mtx_FromAxes, Mtx_Interpolate) |
| `80092B88` | `RailInfo_GetStart` | node-0 centre and node-0 normal of a rail (RailInfo_GetNodeCenter/GetNodeNormal with index 0) |
| `80092BFC` | `RailInfo_GetEnd` | last-node centre and normal (index RailInfo_GetNodeCount-1) |
| `80092C98` | `RailInfo_DebugDraw` | draws every point pair, node-to-node lines and node normals scaled by 100 with Gfx_DrawLine |
| `80092E04` | `RailInfo_FindSegmentAtDistance` | walks RailInfo_GetSegmentLength until the accumulated length passes the distance, returning segment and fraction; only caller is RailInfo_CalcPosAtDistance |
| `80092F60` | `RailInfo_GetNodeCenter` | midpoint (sum * 0.5) of points 2i and 2i+1 of a rail via RailInfo_GetPoint |
| `80093000` | `RailInfo_GetSegmentDir` | normalised vector from point 2i to point 2(i+1), zero when shorter than 1e-4 |
| `800930E8` | `RailInfo_GetNodeNormal` | normalised cross product of (p[2i+1]-p[2i]) and (p[2i+2]-p[2i]) (falls back to the previous point at the end) |
| `80093220` | `RailInfo_GetSegmentLength` | PSVECDistance between the centres of nodes i and i+1 (each the 0.5 midpoint of a point pair) |
| `80093334` | `RailInfo_GetNodeCount` | opens the n-th used rail's named tool data and returns its entry count >> 1 (points are stored in pairs) |
| `80093424` | `RailInfo_GetPoint` | reads pnt0_x/pnt0_y/pnt0_z of point idx of the n-th used rail into a vector, failing past the point count |
| `80093DF0` | `Gfx_DrawLine` | GXSetLineWidth, then GXBegin(0xA8 lines, 2 vertices) with direct f32 positions; caller passes a colour (also used for the rail debug display) |
| `80094F94` | `Quat_FromEulerS16` | Mtx_MakeRotS16 into a temporary, then Quat_FromMtx |
| `80094FD0` | `Mtx_MakeRotS16` | Mtx_MakeSRT_S16 with scale 1 and zero translation (rotation from three s16 angles) |
| `80095008` | `EulerS16_ToDir` | Mtx_MakeRotS16 into a temporary, then Mtx_GetZAxis: forward vector of three s16 angles |
| `8009505C` | `Mtx_ToEulerS16` | extracts three s16 angles from a rotation matrix with Math_Atan2S16 and the sin/cos tables (gimbal cases when \|m20\| is near 1) |
| `80095214` | `Quat_ToEulerS16` | Mtx_FromQuat into a temporary, then Mtx_ToEulerS16 |
| `80095274` | `Vec_DirToEulerS16` | Mtx_MakeLookDir into a temporary, then Mtx_ToEulerS16 |
| `800952D8` | `Mtx_FromQuat` | rotation matrix from a quaternion using s = 2/\|q\|^2, translation cleared |
| `800953CC` | `Quat_FromMtx` | trace-based quaternion from a rotation matrix (m00+m11+m22 branch, sqrt via frsqrte) |
| `800957F8` | `Mtx_MakeLookDir` | rotation matrix whose Z axis is the normalised direction, X and Y from cross products with up (0, +-1, 0) (flag picks -1) |
| `80095980` | `Quat_FromLookDir` | Mtx_MakeLookDir into a temporary, then Quat_FromMtx |
| `80095B0C` | `Mtx_GetZAxis` | copies column 2 (m02, m12, m22) of a matrix and normalises it (zero below 1e-4) |
| `80095BD8` | `Quat_GetZAxis` | Mtx_FromQuat into a temporary, then the normalised Z column via Vec_Normalize |
| `80095C64` | `Quat_Lerp` | (1-t)*a + t*b per component, negating t when dot(a, b) < 0 |
| `80095EB0` | `Quat_RotateVec` | Mtx_FromQuat into a temporary, then PSMTXMultVec on the vector |
| `80095EFC` | `Vec_ClampLength` | if \|v\|^2 exceeds max^2 scales v to length max (frsqrte refinement), else copies it |
| `80095FE0` | `Vec_DirectionTo` | PSVECSubtract(to, from) then Vec_Normalize: unit vector from the second argument to the third |
| `800966A4` | `Mtx_ApplyScale` | builds a scale matrix (C_MTXScale) from three floats and PSMTXConcat(mtx, scale) |
| `800966E4` | `Mtx_ApplyUniformScale` | same as Mtx_ApplyScale with one float used for x, y and z |
| `80096AA0` | `Quat_Identity` | stores (0, 0, 0, 1) |
| `80096ABC` | `Quat_Inverse` | conjugate divided by the squared norm (-x, -y, -z, w)/\|q\|^2; identity when the norm is 0 |
| `80096B48` | `Quat_FromAngleY` | (0, sin(a/2), 0, cos(a/2)) from an angle in degrees via the sin/cos tables at 0x80218238/0x80219238 (65536/360 scaling) |
| `80096BB0` | `Quat_FromAngleZ` | (0, 0, sin(a/2), cos(a/2)) from an angle in degrees via the sin/cos tables |
| `80096C18` | `Quat_FromAxisAngle` | (axis*sin(a/2), cos(a/2)) from an axis and an angle in degrees via the sin/cos tables |
| `80096C94` | `Quat_Mul` | Hamilton product of two quaternions (16 multiplies) through a temporary |
| `80096D70` | `Quat_Normalize` | divides the four components by sqrt(x^2+y^2+z^2+w^2) (frsqrte with Newton steps) |
| `800971DC` | `Math_Atan2Deg` | Math_Atan2S16 converted to degrees (x 360/65536), shifted by -360 when >= 180 |
| `800AB250` | `KtOyadama_SetCleaner` | event_scripts.md: SETCLEANER gives the Professor a vacuum made of two actors; in the KtOyadama code next to its constructor |
| `800AB334` | `KtOyadama_StartBeam` | event_scripts.md: BEAM starts the vacuum beam on the actor |
| `800AB3D4` | `KtOyadama_StopBeam` | event_scripts.md: BEAMCUT stops the vacuum beam |
| `800AC164` | `Player_Get` | event_scripts.md: looks up player n for Player_SendMessage |
| `800AD54C` | `Player_SendMessage` | event_scripts.md: "player message m" looks up player n (fn_800AC164) and passes m to its handler (fn_800AEEA8); 120 callers |
| `800AEEA8` | `Player_HandleMessage` | event_scripts.md: the player's message handler reached through Player_SendMessage |
| `800B9EE4` | `Mission_GetPathResource` | fetches resource type 'PATH' (0x50415448) by name from the global MissionMode archive (fn_800BB020); used by RailInfo_GetPoint and the path_name readers |
| `800BB020` | `MissionMode_GetResource` | calls virtual slot 6 of the MissionMode archive (this+0x18) with (type, name); wrapped by Mission_GetPathResource |
| `800BCA7C` | `ToolData_Detach` | clears the ToolData's data pointer (+0x04); counterpart of ToolData_Attach |
| `800BCDE8` | `ToolData_FindEntryByInt` | scans entries from a start index for the first whose field (index*0xC descriptor: offset, mask, shift) equals a value; -1 if none |
| `800BCE58` | `ToolData_FindEntryByString` | scans entries from a start index for the first whose string field strcmp-equals the argument; -1 if none |
| `800C22B0` | `EnemyStrategy_Update` | vtable slot 4 of EnemyStrategy: applies a pending state change, calls slot 7 (ExecState) and increments the frame counter at +0x10 |
| `800C2320` | `EnemyStrategy_SetNextState` | stores the requested state at +0x0C (applied by EnemyStrategy_ApplyNextState; 0x100 = finished, used by every Cond* ExecState) |
| `800C2328` | `EnemyStrategy_ApplyNextState` | current state (+0x0E) = next (+0x0C), next = 0xFFFF, frame counter (+0x10) = 0, then virtual slot 8 (EnterState) |
| `800C2370` | `EnemyStrategy_PlacementNew` | returns its second argument (operator new with placement); every strategy factory calls it before the constructor |
| `800C2378` | `EnemyStrategy_OperatorDelete` | empty (blr); called by every EnemyStrategy-derived destructor in place of __dl__FPv (objects live in caller-owned buffers) |
| `800C23DC` | `EnemyStrategyDecorator_Update` | vtable slot 4 of EnemyStrategyDecorator: runs the own state machine when no sub-strategy (+0x14), else updates the sub-strategy and drops it with its result (+0x18) once it reaches state 0x100-0x102 |
| `800C2784` | `Character_GetToolEntry` | copies the character's map tool-data reference (ToolData*, entry index at +0x808/+0x80C) to the output |
| `800C2798` | `Character_GetPathData` | lazily attaches the PATH resource named by the character's "path_name" field to the ToolData at +0x818 and returns it |
| `800C2830` | `Character_GetToolInt` | ToolData_GetInt on the character's own map entry (+0x808/+0x80C) |
| `800C2A30` | `EnemyGenManager_CreateGenerator` | EnemyGenManager vtable slot 3: for a "generator" entry reads type (ObjType_FindByName), pos_x/pos_y/pos_z and creates/places the generator |
| `800C2DA8` | `EnemyGenManager_HandleStartStop` | EnemyGenManager vtable slot 5: for the named "generator" entry sets the generator's next state to 0x104 on "start" and 0x103 on "stop" |
| `800CACF8` | `EnBasicTsuri_Update` | vtable slot 4 of EnBasicTsuri and the KtEnTsuri classes: calls fn_800CB5BC, then EnemyStrategy_Update |
| `800E82D8` | `TreasureTable_FindByRoom` | finds the "treasuretable" entry whose "room" field equals the room number (ToolData_FindEntryByInt); -1 for room 0xFFFF or no match |
| `800E84CC` | `ItemAppearTable_PickItem` | reads "itemappeartable", picks an entry with Rand_Next and returns the ItemInfo_FindByName reference for it |
| `800E8D08` | `ToolDataRef_Copy` | copies the two words of a {ToolData*, index} reference |
| `800E8D1C` | `ItemInfo_FindByName` | finds the "iteminfotable" entry whose "name" equals the string (ToolData_FindEntryByString) and returns a {ToolData*, index} reference |
| `800E8DAC` | `ItemInfo_GetName` | reads the "name" string of an item-info reference (0 when the reference is empty) |
| `800E8E78` | `ItemInfo_GetCharacterType` | ObjType_FindByName on the entry's "character_name" field (-1 when empty) |
| `800E91B8` | `ItemInfo_IsNothing` | true unless the reference is valid and its name differs from "nothing" |
| `800E9224` | `ItemInfo_IsMoney` | true when the reference is valid and its name is "money" |
| `800E97B0` | `Character_Remove` | event_scripts.md: KILL removes the actor (manager call EnManager_ReleaseSlot) |
| `800E97DC` | `Character_FindByName` | event_scripts.md: ACTOR looks the actor up by name (compares "CodeName" fields) |
| `800E9914` | `Character_SendCommand` | event_scripts.md: EFFECT/GENON/GENOFF send a command string to the named object (fn_800EAA00 on the global manager) |
| `800EA1DC` | `CharEventObserver_Dispatch` | first slot of the Koga::Observer<CharacterEvent,bool> sub-vtable in every observer class: switch on the event id (+0x00, 0..0x1D) calling the matching virtual handler slot |
| `80185988` | `SaveMgr_SaveGame` | SaveData_StoreCurrentGame, then MemCard_RequestSave |
| `801859B4` | `SaveMgr_EraseSlot` | SaveData_ClearSlot, then MemCard_RequestSave (called from the data-select screen) |
| `801859E0` | `SaveMgr_GetSlot` | wrapper of SaveData_GetSlot used by the data-select screens |
| `801860F4` | `SaveData_GetSlot` | returns save buffer 0x803ED360 + 0x0C + n*0x3B0 (one of three 0x3B0-byte file slots) |
| `80186120` | `SaveData_StoreCurrentGame` | sets the file comment, writes the running game into slot n (SaveSlot_StoreGame) and the shared block, then refreshes the 0x2000-byte copy |
| `8018619C` | `SaveData_ClearSlot` | sets the file comment and re-initialises slot n (SaveSlot_Init) before refreshing the 0x2000-byte copy |
| `80186200` | `SaveData_Reset` | re-initialises the three 0x3B0-byte slots (SaveSlot_Init) and the shared block at +0x4B5C, then copies the 0x2000-byte image to the backup; called by MemCard_Init and MemCard_DoUnmount |
| `8018689C` | `SaveFile_CalcChecksum` | sums the 0x1FFC-byte save image as u16 (and their complements) into a two-halfword checksum word; called by MemCard_WriteSaveFile |
| `801868E4` | `SaveFile_VerifyChecksum` | recomputes the same two-halfword sum and compares it with the word at +0x1FFC; called by MemCard_ReadSaveFile |
| `801879EC` | `ObjArc_FindPth` | sprintf "%s.%s" with "pth" and searches the object-archive table at 0x80389B68 (PATH command attaches the actor to it) |
| `8018A358` | `Sound_PlaySe` | event_scripts.md: SE / LEVSE play sound id (optionally at the actor position) |
| `8018A410` | `Sound_StopSe` | event_scripts.md: LEVSTOP stops sound id |
| `8018A470` | `Sound_PlayBgm` | event_scripts.md: BGM starts music n |
| `8018A570` | `Sound_StopBgm` | event_scripts.md: BGMSTOP stops music |

<details><summary>Rule-based names</summary>

| Address | Name | Evidence |
|---|---|---|
| `8003C6C4` | `J2DNameTexture_k3_Dtor` | destructor shape (null check, stores __vt__17J2DNameTexture_k3 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8003C738` | `J2DNameTexture_k2_Dtor` | destructor shape (null check, stores __vt__17J2DNameTexture_k2 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8003C7AC` | `J2DNameTexture_k_Dtor` | destructor shape (null check, stores __vt__16J2DNameTexture_k first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800677D0` | `MoveObj_Ctor` | constructor: calls base constructor(s) fn_800685B0, __ct__13JAIAnimeSoundFv, then stores __vt__MoveObj as the final vtable at this+0x00 |
| `8006A594` | `AIGirl_EnterState` | vtable slot 8 of AIGirl (AIGirl); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8006A5F8` | `AIGirl_ExecState` | vtable slot 7 of AIGirl (AIGirl); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8006AD00` | `AIGirl_Dtor` | destructor shape (null check, stores __vt__6AIGirl first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8006ADDC` | `AIShower_Ctor` | constructor called by the factory fn_800EF944: stores __vt__AIShower (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, __ct__13EnemyStrategyFv, __ct__ |
| `8006AF28` | `EnemyTypicalStrategy_Dtor` | destructor shape (null check, stores __vt__20EnemyTypicalStrategy first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8006B090` | `AIShower_Dtor` | destructor shape (null check, stores __vt__8AIShower first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8006B180` | `AIShower_EnterState` | vtable slot 8 of AIShower (AIShower); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8006B24C` | `AIShower_ExecState` | vtable slot 7 of AIShower (AIShower); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8006BD40` | `AITubone_EnterState` | vtable slot 8 of AITubone (AITubone); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8006BDA4` | `AITubone_ExecState` | vtable slot 7 of AITubone (AITubone); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8006C0D8` | `AITubone_Dtor` | destructor shape (null check, stores __vt__8AITubone first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8006C2DC` | `AIFire_Ctor` | constructor called by the factory fn_800EFB80: stores __vt__AIFire (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, __ct__13EnemyStrategyFv, __ct__22 |
| `8006C3D8` | `AIFire_Dtor` | destructor shape (null check, stores __vt__6AIFire first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8006C4E4` | `AIFire_EnterState` | vtable slot 8 of AIFire (AIFire); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8006C560` | `AIFire_ExecState` | vtable slot 7 of AIFire (AIFire); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8006DDC8` | `AIShadow_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__AIShadow as the final vtable at this+0x00 |
| `8006DE80` | `AIShadow_Dtor` | destructor shape (null check, stores __vt__8AIShadow first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8006DF68` | `AIShadow_EnterState` | vtable slot 8 of AIShadow (AIShadow); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8006DFCC` | `AIShadow_ExecState` | vtable slot 7 of AIShadow (AIShadow); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8006F298` | `AITurara_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__AITurara as the final vtable at this+0x00 |
| `8006F43C` | `AITurara_EnterState` | vtable slot 8 of AITurara (AITurara); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8006F4A0` | `AITurara_ExecState` | vtable slot 7 of AITurara (AITurara); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8006F9D4` | `AIFall_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__AIFall as the final vtable at this+0x00 |
| `8006FA80` | `AIFall_Dtor` | destructor shape (null check, stores __vt__6AIFall first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8006FB60` | `AIFall_EnterState` | vtable slot 8 of AIFall (AIFall); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8006FBC4` | `AIFall_ExecState` | vtable slot 7 of AIFall (AIFall); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80070398` | `AISnowman_Ctor` | constructor called by the factory fn_800EFDF4: stores __vt__AISnowman (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, __ct__13EnemyStrategyFv, __ct_ |
| `80070488` | `AISnowman_EnterState` | vtable slot 8 of AISnowman (AISnowman); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800704EC` | `AISnowman_ExecState` | vtable slot 7 of AISnowman (AISnowman); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80071924` | `AISnowman_Dtor` | destructor shape (null check, stores __vt__9AISnowman first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80071A00` | `AIIce_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__AIIce as the final vtable at this+0x00 |
| `80071AA4` | `AIIce_EnterState` | vtable slot 8 of AIIce (AIIce); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80071B08` | `AIIce_ExecState` | vtable slot 7 of AIIce (AIIce); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80071DC8` | `AIIce_Dtor` | destructor shape (null check, stores __vt__5AIIce first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80071E80` | `AILamp_EnterState` | vtable slot 8 of AILamp (AILamp); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80071EE4` | `AILamp_ExecState` | vtable slot 7 of AILamp (AILamp); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80072094` | `AILamp_Dtor` | destructor shape (null check, stores __vt__6AILamp first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80073570` | `KtKagi_Dtor` | destructor shape (null check, stores __vt__6KtKagi first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8008B8F0` | `KtHimo_Ctor` | constructor: calls base constructor(s) JKRHeap_AllocCurrent, then stores __vt__KtHimo as the final vtable at this+0x00 |
| `8008C85C` | `KtInaduma_Ctor` | constructor: calls base constructor(s) JKRHeap_AllocCurrent, then stores __vt__KtInaduma as the final vtable at this+0x00 |
| `80098778` | `KtEnTsuri_Dtor` | destructor shape (null check, stores __vt__9KtEnTsuri first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800987FC` | `KtEnTsuri_ExecState` | vtable slot 7 of KtEnTsuri (KtEnTsuri, KtEnTsuriKaiten, KtEnTsuriKihon, KtEnTsuriKoe, KtEnTsuriTako, KtEnTsuriYoko); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the ent |
| `80098888` | `KtEnTsuri_EnterState` | vtable slot 8 of KtEnTsuri (KtEnTsuri, KtEnTsuriKaiten, KtEnTsuriKihon, KtEnTsuriKoe, KtEnTsuriTako, KtEnTsuriYoko); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the ent |
| `80098EDC` | `KtEnTsuriKihon_Ctor` | constructor: calls base constructor(s) KtEnTsuri_Ctor, then stores __vt__KtEnTsuriKihon as the final vtable at this+0x00 |
| `8009992C` | `KtEnTsuriYoko_Ctor` | constructor: calls base constructor(s) KtEnTsuri_Ctor, then stores __vt__KtEnTsuriYoko as the final vtable at this+0x00 |
| `80099BC4` | `KtEnTsuriKaiten_Ctor` | constructor: calls base constructor(s) KtEnTsuri_Ctor, then stores __vt__KtEnTsuriKaiten as the final vtable at this+0x00 |
| `80099F88` | `KtEnTsuriKoe_Ctor` | constructor: calls base constructor(s) fn_80098EDC, then stores __vt__KtEnTsuriKoe as the final vtable at this+0x00 |
| `8009A370` | `KtEnTsuriTako_Ctor` | constructor: calls base constructor(s) fn_80098EDC, then stores __vt__KtEnTsuriTako as the final vtable at this+0x00 |
| `8009A934` | `KtEnKihon_ExecState` | vtable slot 7 of KtEnKihon (KtEnDenwa, KtEnGaka, KtEnIsu02, KtEnKihon, KtEnObaasan, KtEnTubone, KtEnUranai); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's exe |
| `8009A9C4` | `KtEnKihon_EnterState` | vtable slot 8 of KtEnKihon (KtEnDenwa, KtEnGaka, KtEnIsu02, KtEnKihon, KtEnObaasan, KtEnTubone, KtEnUranai); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's ent |
| `8009B458` | `KtEnKihon_Dtor` | destructor shape (null check, stores __vt__9KtEnKihon first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009B678` | `KtEnUranai_Ctor` | constructor: calls base constructor(s) KtEnKihon_Ctor, then stores __vt__KtEnUranai as the final vtable at this+0x00 |
| `8009BB10` | `KtEnUranai_Dtor` | destructor shape (null check, stores __vt__10KtEnUranai first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009BC0C` | `KtEnObaasan_Ctor` | constructor: calls base constructor(s) KtEnKihon_Ctor, then stores __vt__KtEnObaasan as the final vtable at this+0x00 |
| `8009C9B8` | `KtEnObaasan_Dtor` | destructor shape (null check, stores __vt__11KtEnObaasan first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009CAAC` | `KtEnKeito_Ctor` | constructor: calls base constructor(s) fn_8014D0BC, then stores __vt__KtEnKeito as the final vtable at this+0x00 |
| `8009CAF8` | `KtEnKeito_ExecState` | vtable slot 7 of KtEnKeito (KtEnKeito); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8009CC48` | `KtEnKeito_EnterState` | vtable slot 8 of KtEnKeito (KtEnKeito); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8009D450` | `KtEnGaka_Ctor` | constructor: calls base constructor(s) KtEnKihon_Ctor, then stores __vt__KtEnGaka as the final vtable at this+0x00 |
| `8009D74C` | `KtEnGaka_Dtor` | destructor shape (null check, stores __vt__8KtEnGaka first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009D848` | `KtEnTubone_Ctor` | constructor: calls base constructor(s) KtEnKihon_Ctor, then stores __vt__KtEnTubone as the final vtable at this+0x00 |
| `8009DC1C` | `KtEnTubone_Dtor` | destructor shape (null check, stores __vt__10KtEnTubone first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009DD18` | `KtEnDenwa_Ctor` | constructor: calls base constructor(s) KtEnKihon_Ctor, then stores __vt__KtEnDenwa as the final vtable at this+0x00 |
| `8009DF28` | `KtEnDenwa_Dtor` | destructor shape (null check, stores __vt__9KtEnDenwa first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009E024` | `KtEnIsu02_Ctor` | constructor: calls base constructor(s) KtEnKihon_Ctor, then stores __vt__KtEnIsu02 as the final vtable at this+0x00 |
| `8009E08C` | `KtEnIsu02_Dtor` | destructor shape (null check, stores __vt__9KtEnIsu02 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009E180` | `KtEnBaby_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__KtEnBaby as the final vtable at this+0x00 |
| `8009E21C` | `KtEnBaby_Dtor` | destructor shape (null check, stores __vt__8KtEnBaby first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8009E2D4` | `KtEnBaby_ExecState` | vtable slot 7 of KtEnBaby (KtEnBaby); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8009E370` | `KtEnBaby_EnterState` | vtable slot 8 of KtEnBaby (KtEnBaby); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A0658` | `KtEnMoku_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__KtEnMoku as the final vtable at this+0x00 |
| `800A070C` | `KtEnMoku_ExecState` | vtable slot 7 of KtEnMoku (KtEnMoku); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800A0770` | `KtEnMoku_EnterState` | vtable slot 8 of KtEnMoku (KtEnMoku); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A1C4C` | `KtEnMoku_Dtor` | destructor shape (null check, stores __vt__8KtEnMoku first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800A1F28` | `KtEnMoku2_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__KtEnMoku2 as the final vtable at this+0x00 |
| `800A1FC4` | `KtEnMoku2_ExecState` | vtable slot 7 of KtEnMoku2 (KtEnMoku2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800A2028` | `KtEnMoku2_EnterState` | vtable slot 8 of KtEnMoku2 (KtEnMoku2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A20F4` | `KtEnMoku2_Dtor` | destructor shape (null check, stores __vt__9KtEnMoku2 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800A2218` | `KtEnBabyball_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__KtEnBabyball as the final vtable at this+0x00 |
| `800A22D4` | `KtEnBabyball_ExecState` | vtable slot 7 of KtEnBabyball (KtEnBabyball); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800A239C` | `KtEnBabyball_EnterState` | vtable slot 8 of KtEnBabyball (KtEnBabyball); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A3944` | `KtEnBabyball_Dtor` | destructor shape (null check, stores __vt__12KtEnBabyball first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800A3BC0` | `KtEnKoopa_Ctor` | constructor called by the factory fn_800F049C: stores __vt__KtEnKoopa (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, C_MTXScale, __ct__22EnemyStra |
| `800A3CE4` | `KtEnKoopa_Dtor` | destructor shape (null check, stores __vt__9KtEnKoopa first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800A3DA8` | `KtEnKoopa_ExecState` | vtable slot 7 of KtEnKoopa (KtEnKoopa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800A41F4` | `KtEnKoopa_EnterState` | vtable slot 8 of KtEnKoopa (KtEnKoopa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A7120` | `KtEnKoopahead_Ctor` | constructor called by the factory fn_800F04D4: stores __vt__KtEnKoopahead (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, KtKiryuu_Ctor, __nw__FUl, fn |
| `800A7208` | `KtEnKoopahead_Dtor` | destructor shape (null check, stores __vt__13KtEnKoopahead first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800A72DC` | `KtEnKoopahead_ExecState` | vtable slot 7 of KtEnKoopahead (KtEnKoopahead); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800A735C` | `KtEnKoopahead_EnterState` | vtable slot 8 of KtEnKoopahead (KtEnKoopahead); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A8A3C` | `KtEnKoopabomb_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__KtEnKoopabomb as the final vtable at this+0x00 |
| `800A8AE0` | `KtEnKoopabomb_ExecState` | vtable slot 7 of KtEnKoopabomb (KtEnKoopabomb); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800A8C0C` | `KtEnKoopabomb_EnterState` | vtable slot 8 of KtEnKoopabomb (KtEnKoopabomb); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A9A60` | `KtEnKoopabomb_Dtor` | destructor shape (null check, stores __vt__13KtEnKoopabomb first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800A9C7C` | `KtEnPillar_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__KtEnPillar as the final vtable at this+0x00 |
| `800A9D18` | `KtEnPillar_ExecState` | vtable slot 7 of KtEnPillar (KtEnPillar); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800A9D7C` | `KtEnPillar_EnterState` | vtable slot 8 of KtEnPillar (KtEnPillar); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800A9FFC` | `KtEnPillar_Dtor` | destructor shape (null check, stores __vt__10KtEnPillar first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800ADFA8` | `Player_Dtor` | destructor shape (null check, stores __vt__6Player first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800BE860` | `CharacterColManager_Ctor` | constructor: calls base constructor(s) fn_800BE700, JKRHeap_AllocCurrent, Runtime_ConstructNewArray, then stores __vt__CharacterColManager as the final vtable at this+0x00 |
| `800C230C` | `EnemyStrategy_ExecState` | vtable slot 7 of EnemyStrategy (CondCountObject, CondEventFlag, EnAttackBase, EnChangeMotion, EnDoLightOn, EnDoUnlockDoors, EnFallChandelier, EnSetEvent); EnemyStrategy slot 7 (per-frame execute, call |
| `800C2310` | `EnemyStrategy_EnterState` | vtable slot 8 of EnemyStrategy (CondAlphaValue, CondAlwaysTrue, CondCandleAllOff, CondCandleAllOn, CondCountObject, CondEnemyDie, CondEnemyGroupDie, Con); EnemyStrategy slot 8 (state entry, called on  |
| `800C32B8` | `TestGenerator_Ctor` | constructor: calls base constructor(s) fn_80144158, then stores __vt__TestGenerator as the final vtable at this+0x00 |
| `800C3368` | `TestGenerator_ExecState` | vtable slot 7 of TestGenerator (TestGenerator); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800C33CC` | `TestGenerator_EnterState` | vtable slot 8 of TestGenerator (TestGenerator); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800C36E0` | `TelesaManager_Ctor` | constructor called by the factory fn_800EF3F8: stores __vt__TelesaManager (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, fn_800C503C, fn_800C507C |
| `800C380C` | `TelesaManager_ExecState` | vtable slot 7 of TelesaManager (TelesaManager); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800C3870` | `TelesaManager_EnterState` | vtable slot 8 of TelesaManager (TelesaManager); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800C518C` | `EnPet_ExecState` | vtable slot 7 of EnPet (EnPet); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800C51F0` | `EnPet_EnterState` | vtable slot 8 of EnPet (EnPet); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800C5D40` | `EnHeyMask_ExecState` | vtable slot 7 of EnHeyMask (EnHeyMask); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800C5DA4` | `EnHeyMask_EnterState` | vtable slot 8 of EnHeyMask (EnHeyMask); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800C62E8` | `EnZenmai_ExecState` | vtable slot 7 of EnZenmai (EnZenmai); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800C63C0` | `EnZenmai_EnterState` | vtable slot 8 of EnZenmai (EnZenmai); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800C662C` | `EnHeySpear_ExecState` | vtable slot 7 of EnHeySpear (EnHeySpear); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800C6968` | `EnHeyMask_DtorThunk` | this-adjusting thunk (subi r3, 0x14) branching to __dt__9EnHeyMaskFv, found in a secondary vtable |
| `800C6970` | `EnZenmai_DtorThunk` | this-adjusting thunk (subi r3, 0x14) branching to __dt__8EnZenmaiFv, found in a secondary vtable |
| `800C7134` | `EnRotationFar_Dtor` | destructor shape (null check, stores __vt__13EnRotationFar first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800C71D4` | `EnRotationNear_Dtor` | destructor shape (null check, stores __vt__14EnRotationNear first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800C73CC` | `EnGhostA_ExecState` | vtable slot 7 of EnGhostA (EnGhostA, EnGhostB, EnMiniGameGhost, EnTopoo); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __p |
| `800C7448` | `EnGhostA_EnterState` | vtable slot 8 of EnGhostA (EnGhostA, EnGhostB, EnMiniGameGhost, EnTopoo); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptm |
| `800C9548` | `EnGhostA_Dtor` | destructor shape (null check, stores __vt__8EnGhostA first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800C9BD0` | `EnMiniGameGhost_Ctor` | constructor called by the factory fn_800EED40: stores __vt__EnMiniGameGhost (the most-derived of the vtables it stores) at this+0x00; base calls EnemyTypicalStrategy_Ctor, fn_800C9090, fn_800C9080, fn |
| `800C9C40` | `EnMiniGameGhost_Dtor` | destructor shape (null check, stores __vt__15EnMiniGameGhost first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800C9EF4` | `EnGhostB_Dtor` | destructor shape (null check, stores __vt__8EnGhostB first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800CA1A8` | `EnHeypo_Ctor` | constructor: calls base constructor(s) EnemyTypicalStrategy_Ctor, then stores __vt__EnHeypo as the final vtable at this+0x00 |
| `800CA1F4` | `EnHeypo_ExecState` | vtable slot 7 of EnHeypo (EnHeypo); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800CA280` | `EnHeypo_EnterState` | vtable slot 8 of EnHeypo (EnHeypo); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800CA988` | `EnHeypo_Dtor` | destructor shape (null check, stores __vt__7EnHeypo first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800CAD2C` | `EnBasicTsuri_ExecState` | vtable slot 7 of EnBasicTsuri (EnBasicTsuri); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800CAD90` | `EnBasicTsuri_EnterState` | vtable slot 8 of EnBasicTsuri (EnBasicTsuri); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800CB928` | `EnPianist_Ctor` | constructor called by the factory fn_800EED08: stores __vt__EnPianist (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, Param_Load, fn_800CCDC8, GameA |
| `800CBA30` | `EnPianist_ExecState` | vtable slot 7 of EnPianist (EnPianist); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800CBA94` | `EnPianist_EnterState` | vtable slot 8 of EnPianist (EnPianist); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800CC934` | `EnPianist_Dtor` | destructor shape (null check, stores __vt__9EnPianist first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800CCE58` | `EnThrowUp_ExecState` | vtable slot 7 of EnThrowUp (EnThrowUp); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800CCEBC` | `EnThrowUp_EnterState` | vtable slot 8 of EnThrowUp (EnThrowUp); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800CD694` | `EnHirahira_ExecState` | vtable slot 7 of EnHirahira (EnHirahira); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800CD6F8` | `EnHirahira_EnterState` | vtable slot 8 of EnHirahira (EnHirahira); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800CD9EC` | `EnAtkToritsuki_ExecState` | vtable slot 7 of EnAtkToritsuki (EnAtkToritsuki); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800CDA50` | `EnAtkToritsuki_EnterState` | vtable slot 8 of EnAtkToritsuki (EnAtkToritsuki); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800CE6D8` | `EnAtkToritsuki_Dtor` | destructor shape (null check, stores __vt__14EnAtkToritsuki first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800CE97C` | `EnKarakuri_Ctor` | constructor called by the factory fn_800F01B8: stores __vt__EnKarakuri (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, EnAtkKarakuri_Ctor, __ct__13E |
| `800CEA64` | `EnAtkKarakuri_Dtor` | destructor shape (null check, stores __vt__13EnAtkKarakuri first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800CEB10` | `EnKarakuri_ExecState` | vtable slot 7 of EnKarakuri (EnKarakuri); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800CEB74` | `EnKarakuri_EnterState` | vtable slot 8 of EnKarakuri (EnKarakuri); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800CF4F0` | `EnKarakuri_Dtor` | destructor shape (null check, stores __vt__10EnKarakuri first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800CF854` | `EnFont_ExecState` | vtable slot 7 of EnFont (EnFont); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800CFB5C` | `EnItem_ExecState` | vtable slot 7 of EnItem (AEnHeartItemEscape, AEnItemBomb, AEnNegativeItemRandom, EnCrown, EnElementJewel, EnFiniteItem, EnGold, EnHeartItem, EnIt); looks up the current state (+0x0E) in its 0x1C-strid |
| `800CFBC0` | `EnItem_EnterState` | vtable slot 8 of EnItem (AEnHeartItemEscape, AEnItemBomb, AEnNegativeItemRandom, EnCrown, EnElementJewel, EnFiniteItem, EnGold, EnHeartItem, EnIt); looks up the current state (+0x0E) in its 0x1C-strid |
| `800D0370` | `EnKey_Ctor` | constructor called by the factory fn_800EEE90: stores __vt__EnKey (the most-derived of the vtables it stores) at this+0x00; base calls GameArc_Get, EnFiniteItem_Ctor, Param_Load |
| `800D2894` | `EnCrown_Dtor` | slot 2 of __vt__7EnCrown with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `800D2958` | `EnGold_Dtor` | slot 2 of __vt__6EnGold with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `800D2A1C` | `EnPearl_Dtor` | slot 2 of __vt__7EnPearl with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `800D2AE0` | `EnNegativeItem_Dtor` | slot 2 of __vt__14EnNegativeItem with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `800D2BBC` | `EnMarioItem_Dtor` | slot 2 of __vt__11EnMarioItem with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `800D2C98` | `EnKey_Dtor` | slot 2 of __vt__5EnKey with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `800D2FD4` | `EnFiniteItem_DtorThunk` | this-adjusting thunk (subi r3, 0x148) branching to __dt__12EnFiniteItemFv, found in a secondary vtable |
| `800D2FDC` | `EnHeartItem_DtorThunk` | this-adjusting thunk (subi r3, 0x148) branching to __dt__11EnHeartItemFv, found in a secondary vtable |
| `800D2FE4` | `EnJewel_DtorThunk` | this-adjusting thunk (subi r3, 0x148) branching to __dt__7EnJewelFv, found in a secondary vtable |
| `800D3004` | `EnElementJewel_DtorThunk` | this-adjusting thunk (subi r3, 0x148) branching to __dt__14EnElementJewelFv, found in a secondary vtable |
| `800D321C` | `EnHakase_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnHakase as the final vtable at this+0x00 |
| `800D3260` | `EnHakase_ExecState` | vtable slot 7 of EnHakase (EnHakase); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800D331C` | `EnRandomMove_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnRandomMove as the final vtable at this+0x00 |
| `800D3360` | `EnRandomMove_ExecState` | vtable slot 7 of EnRandomMove (EnRandomMove); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D33C4` | `EnRandomMove_EnterState` | vtable slot 8 of EnRandomMove (EnRandomMove); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D3844` | `EnTopoo_Dtor` | destructor shape (null check, stores __vt__7EnTopoo first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800D3C78` | `EnTopoo2_ExecState` | vtable slot 7 of EnTopoo2 (EnTopoo2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D3D04` | `EnTopoo2_EnterState` | vtable slot 8 of EnTopoo2 (EnTopoo2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D3F14` | `EnTopoo3_ExecState` | vtable slot 7 of EnTopoo3 (EnTopoo3); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D3FA0` | `EnTopoo3_EnterState` | vtable slot 8 of EnTopoo3 (EnTopoo3); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D446C` | `EnFrightenBase_ExecState` | vtable slot 7 of EnFrightenBase (EnFrighten, EnFrightenBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D44D0` | `EnFrightenBase_EnterState` | vtable slot 8 of EnFrightenBase (EnFrighten, EnFrightenBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D4E08` | `EnReplace_ExecState` | vtable slot 7 of EnReplace (EnReplace); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D4E6C` | `EnReplace_EnterState` | vtable slot 8 of EnReplace (EnReplace); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D50AC` | `EnFakeDoor_Ctor` | constructor called by the factory fn_800EFFF8: stores __vt__EnFakeDoor (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, fn_800DC148 |
| `800D5138` | `EnFakeDoor_ExecState` | vtable slot 7 of EnFakeDoor (EnFakeDoor); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800D51C8` | `EnFakeDoor_EnterState` | vtable slot 8 of EnFakeDoor (EnFakeDoor); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800D52D0` | `EnItemObake_Ctor` | constructor: calls base constructor(s) EnemyTypicalStrategy_Ctor, then stores __vt__EnItemObake as the final vtable at this+0x00 |
| `800D531C` | `EnItemObake_ExecState` | vtable slot 7 of EnItemObake (EnItemObake); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D53C4` | `EnItemObake_EnterState` | vtable slot 8 of EnItemObake (EnItemObake); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D56BC` | `EnItemObake_Dtor` | destructor shape (null check, stores __vt__11EnItemObake first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800D5ACC` | `EnAtkSyougeki_ExecState` | vtable slot 7 of EnAtkSyougeki (EnAtkSyougeki); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D5B30` | `EnAtkSyougeki_EnterState` | vtable slot 8 of EnAtkSyougeki (EnAtkSyougeki); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D628C` | `EnAtkSyougeki_Dtor` | destructor shape (null check, stores __vt__13EnAtkSyougeki first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800D6544` | `EnTree_ExecState` | vtable slot 7 of EnTree (EnBlossom, EnKareki, EnNut, EnSeed, EnTree); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_ |
| `800D65C0` | `EnTree_EnterState` | vtable slot 8 of EnTree (EnBlossom, EnKareki, EnNut, EnSeed, EnTree); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_sc |
| `800D6E80` | `EnNut_Ctor` | constructor: calls base constructor(s) fn_80153774, then stores __vt__EnNut as the final vtable at this+0x00 |
| `800D7B80` | `EnAtkEscape_ExecState` | vtable slot 7 of EnAtkEscape (EnAtkEscape); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D7BF8` | `EnAtkEscape_EnterState` | vtable slot 8 of EnAtkEscape (EnAtkEscape); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D8A08` | `EnTelesaBall_Ctor` | constructor called by the factory fn_800F0704: stores __vt__EnTelesaBall (the most-derived of the vtables it stores) at this+0x00; base calls fn_800A2218, Player_GetDataByIndex |
| `800D8A6C` | `EnTelesaBall_ExecState` | vtable slot 7 of EnTelesaBall (EnTelesaBall); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D8B30` | `EnTelesaBall_EnterState` | vtable slot 8 of EnTelesaBall (EnTelesaBall); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D8C0C` | `EnTelesaBall_Dtor` | destructor shape (null check, stores __vt__12EnTelesaBall first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800D8D18` | `EnNoMove_ExecState` | vtable slot 7 of EnNoMove (EnNoMove); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800D8D48` | `EnFindPlayer_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnFindPlayer as the final vtable at this+0x00 |
| `800D8DA4` | `EnFindPlayer_ExecState` | vtable slot 7 of EnFindPlayer (EnFindPlayer, EnFindPlayerFar, EnFindPlayerInf, EnFindPlayerNear); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800D8EA4` | `EnFindPlayerOnRail_EnterState` | vtable slot 8 of EnFindPlayerOnRail (EnFindPlayerOnRail); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800D8EC8` | `EnFindPlayerOnRail_ExecState` | vtable slot 7 of EnFindPlayerOnRail (EnFindPlayerOnRail); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800D90C0` | `EnAppear_ExecState` | vtable slot 7 of EnAppear (EnAppear); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D9124` | `EnAppear_EnterState` | vtable slot 8 of EnAppear (EnAppear); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D93A8` | `EnAppearAlpha_ExecState` | vtable slot 7 of EnAppearAlpha (EnAppearAlpha); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D940C` | `EnAppearAlpha_EnterState` | vtable slot 8 of EnAppearAlpha (EnAppearAlpha); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D951C` | `EnAppearInPair_ExecState` | vtable slot 7 of EnAppearInPair (EnAppearInPair); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800D95F4` | `EnAppearInPair_EnterState` | vtable slot 8 of EnAppearInPair (EnAppearInPair); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800D9FDC` | `EnKinopio_Dtor` | destructor shape (null check, stores __vt__9EnKinopio first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800DA098` | `EnKinopio_ExecState` | vtable slot 7 of EnKinopio (EnKinopio); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DA26C` | `EnOtobira_ExecState` | vtable slot 7 of EnOtobira (EnOtobira); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DA3FC` | `EnOtobira_Dtor` | destructor shape (null check, stores __vt__9EnOtobira first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800DB170` | `EnCircleMove_ExecState` | vtable slot 7 of EnCircleMove (EnCircleMove); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800DB1D4` | `EnCircleMove_EnterState` | vtable slot 8 of EnCircleMove (EnCircleMove); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800DB5A0` | `EnChase_Ctor` | constructor called by the factory fn_800F1398: stores __vt__EnChase (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, Rand_Float01, fn_800E7FC0 |
| `800DB6A0` | `EnChase_ExecState` | vtable slot 7 of EnChase (EnChase, EnRotationFar, EnRotationNear); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_sca |
| `800DB704` | `EnChase_EnterState` | vtable slot 8 of EnChase (EnChase, EnRotationFar, EnRotationNear); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800DBA3C` | `EnLight_ExecState` | vtable slot 7 of EnLight (EnLight); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800DBAA0` | `EnLight_EnterState` | vtable slot 8 of EnLight (EnLight); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800DC148` | `EnElementBase_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnElementBase as the final vtable at this+0x00 |
| `800DC18C` | `EnElementBase_ExecState` | vtable slot 7 of EnElementBase (EnElementBase, EnElementFire, EnElementIce, EnElementWater); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member poin |
| `800DC1F0` | `EnElementBase_EnterState` | vtable slot 8 of EnElementBase (EnElementBase, EnElementFire, EnElementIce, EnElementWater); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointe |
| `800DCC00` | `CondAlwaysTrue_ExecState` | vtable slot 7 of CondAlwaysTrue (CondAlwaysTrue); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCC24` | `CondEnemyDie_ExecState` | vtable slot 7 of CondEnemyDie (CondEnemyDie); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCC70` | `CondAlphaValue_ExecState` | vtable slot 7 of CondAlphaValue (CondAlphaValue); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCCAC` | `CondCandleAllOn_ExecState` | vtable slot 7 of CondCandleAllOn (CondCandleAllOn); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCD5C` | `CondCandleAllOff_ExecState` | vtable slot 7 of CondCandleAllOff (CondCandleAllOff); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCDC8` | `CondWaterAllOff_ExecState` | vtable slot 7 of CondWaterAllOff (CondWaterAllOff); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCE1C` | `CondStartFromScript_ExecState` | vtable slot 7 of CondStartFromScript (CondStartFromScript); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCE7C` | `CondEventFlag_EnterState` | vtable slot 8 of CondEventFlag (CondEventFlag, CondEventFlagOff, CondEventFlagOn); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800DCF10` | `CondEventFlagOn_ExecState` | vtable slot 7 of CondEventFlagOn (CondEventFlagOn); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCF58` | `CondEventFlagOff_ExecState` | vtable slot 7 of CondEventFlagOff (CondEventFlagOff); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCFA0` | `CondLightOn_ExecState` | vtable slot 7 of CondLightOn (CondLightOn); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DCFFC` | `CondInSameRoom_ExecState` | vtable slot 7 of CondInSameRoom (CondInSameRoom); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DD058` | `CondEnemyGroupDie_ExecState` | vtable slot 7 of CondEnemyGroupDie (CondEnemyGroupDie); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DD0F4` | `CondNotComplete_ExecState` | vtable slot 7 of CondNotComplete (CondNotComplete); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DD190` | `CondAccess_EnterState` | vtable slot 8 of CondAccess (CondAccess); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800DD2A0` | `CondAccess_ExecState` | vtable slot 7 of CondAccess (CondAccess); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800DD924` | `EnKansi_ExecState` | vtable slot 7 of EnKansi (EnKansi); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800DD988` | `EnKansi_EnterState` | vtable slot 8 of EnKansi (EnKansi, EnKinopio, EnOtobira); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800DE0BC` | `EnAtkPunch_ExecState` | vtable slot 7 of EnAtkPunch (EnAtkPunch); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800DE120` | `EnAtkPunch_EnterState` | vtable slot 8 of EnAtkPunch (EnAtkPunch); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800DE994` | `EnAtkPunch_Dtor` | destructor shape (null check, stores __vt__10EnAtkPunch first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800DEB2C` | `EnAtkChakasuBase_Ctor` | constructor called by the factory fn_800F0AF4: stores __vt__EnAtkChakasuBase (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, fn_800E7FC0 |
| `800DEBA0` | `EnAtkChakasuBase_ExecState` | vtable slot 7 of EnAtkChakasuBase (EnAtkChakasu, EnAtkChakasuBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_sc |
| `800DEC04` | `EnAtkChakasuBase_EnterState` | vtable slot 8 of EnAtkChakasuBase (EnAtkChakasu, EnAtkChakasuBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scal |
| `800DF150` | `EnAtkActionBase_Dtor` | destructor shape (null check, stores __vt__15EnAtkActionBase first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800DF1D4` | `EnAtkActionBase_ExecState` | vtable slot 7 of EnAtkActionBase (EnAtkActionBase, EnAtkBanaoba, EnAtkKage); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via  |
| `800DF238` | `EnAtkActionBase_EnterState` | vtable slot 8 of EnAtkActionBase (EnAtkActionBase, EnAtkBanaoba, EnAtkKage); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ |
| `800DF560` | `EnBanana_ExecState` | vtable slot 7 of EnBanana (EnBanana); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800DF5C4` | `EnBanana_EnterState` | vtable slot 8 of EnBanana (EnBanana); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800E045C` | `EnAtkKage_Dtor` | destructor shape (null check, stores __vt__9EnAtkKage first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800E0528` | `EnBanana_Dtor` | slot 2 of __vt__8EnBanana with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `800E05E8` | `EnAtkBanaoba_Dtor` | destructor shape (null check, stores __vt__12EnAtkBanaoba first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800E0BB8` | `EnDoLightOn_EnterState` | vtable slot 8 of EnDoLightOn (EnDoLightOn); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800E0C28` | `EnFallChandelier_EnterState` | vtable slot 8 of EnFallChandelier (EnFallChandelier); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800E0C48` | `EnSetEventFlagOn_EnterState` | vtable slot 8 of EnSetEventFlagOn (EnSetEventFlagOn); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800E0CA0` | `EnChangeMotion_EnterState` | vtable slot 8 of EnChangeMotion (EnChangeMotion); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800E0D0C` | `EnDoCreateCharacters_EnterState` | vtable slot 8 of EnDoCreateCharacters (EnDoCreateCharacters); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800E0D18` | `EnDoCreateCharacters_ExecState` | vtable slot 7 of EnDoCreateCharacters (EnDoCreateCharacters); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800E0DF8` | `EnDoLockDoors_EnterState` | vtable slot 8 of EnDoLockDoors (EnDoLockDoors); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800E0E18` | `EnDoLockDoors_ExecState` | vtable slot 7 of EnDoLockDoors (EnDoLockDoors); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800E0E58` | `EnDoUnlockDoors_EnterState` | vtable slot 8 of EnDoUnlockDoors (EnDoUnlockDoors); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800E1014` | `EnAtkSpearBase_ExecState` | vtable slot 7 of EnAtkSpearBase (EnAtkSpearBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800E1078` | `EnAtkSpearBase_EnterState` | vtable slot 8 of EnAtkSpearBase (EnAtkSpearBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800E1990` | `EnAtkSpear_ExecState` | vtable slot 7 of EnAtkSpear (EnAtkSpear); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800E1A68` | `EnAtkSpear_EnterState` | vtable slot 8 of EnAtkSpear (EnAtkSpear); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800E1BF4` | `EnAtkSpear2_ExecState` | vtable slot 7 of EnAtkSpear2 (EnAtkSpear2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800E1CCC` | `EnAtkSpear2_EnterState` | vtable slot 8 of EnAtkSpear2 (EnAtkSpear2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800E1E58` | `EnAtkSpearDance_ExecState` | vtable slot 7 of EnAtkSpearDance (EnAtkSpearDance); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800E1F68` | `EnAtkSpearDance_EnterState` | vtable slot 8 of EnAtkSpearDance (EnAtkSpearDance); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800E2A2C` | `EnAtkSpearBase_Dtor` | destructor shape (null check, stores __vt__14EnAtkSpearBase first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800E2AC0` | `EnAtkKarakuri_ExecState` | vtable slot 7 of EnAtkKarakuri (EnAtkKarakuri); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800E2B98` | `EnAtkKarakuri_EnterState` | vtable slot 8 of EnAtkKarakuri (EnAtkKarakuri); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800E33A0` | `EnAtkSpear2_Dtor` | destructor shape (null check, stores __vt__11EnAtkSpear2 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800E344C` | `EnAtkSpear_Dtor` | destructor shape (null check, stores __vt__10EnAtkSpear first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800EA5D8` | `MessageSender_Ctor` | constructor: calls base constructor(s) fn_800EA7B8, then stores __vt__MessageSender as the final vtable at this+0x00 |
| `800ECF6C` | `AEnNegativeItemRandom_Ctor` | constructor: calls base constructor(s) EnFiniteItem_Ctor, then stores __vt__AEnNegativeItemRandom as the final vtable at this+0x00 |
| `800ED1A0` | `CondEventFlagOff_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondEventFlagOff as the final vtable at this+0x00 |
| `800ED1E8` | `CondEventFlagOn_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondEventFlagOn as the final vtable at this+0x00 |
| `800ED230` | `EnCrown_Ctor` | constructor: calls base constructor(s) EnFiniteItem_Ctor, then stores __vt__EnCrown as the final vtable at this+0x00 |
| `800ED298` | `EnAtkEscape_Ctor` | constructor called by the factory fn_800F0934: stores __vt__EnAtkEscape (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, fn_8009359C |
| `800ED2E4` | `CondAccess_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondAccess as the final vtable at this+0x00 |
| `800ED320` | `EnNegativeItem_Ctor` | constructor: calls base constructor(s) EnFiniteItem_Ctor, then stores __vt__EnNegativeItem as the final vtable at this+0x00 |
| `800ED36C` | `EnTopoo3_Ctor` | constructor: calls base constructor(s) EnemyTypicalStrategy_Ctor, then stores __vt__EnTopoo3 as the final vtable at this+0x00 |
| `800ED3C4` | `EnKareki_Ctor` | constructor: calls base constructor(s) fn_80153774, then stores __vt__EnKareki as the final vtable at this+0x00 |
| `800ED41C` | `EnBlossom_Ctor` | constructor: calls base constructor(s) fn_80153774, then stores __vt__EnBlossom as the final vtable at this+0x00 |
| `800ED474` | `EnSeed_Ctor` | constructor: calls base constructor(s) fn_80153774, then stores __vt__EnSeed as the final vtable at this+0x00 |
| `800ED4CC` | `CondNotComplete_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondNotComplete as the final vtable at this+0x00 |
| `800ED508` | `CondInSameRoom_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondInSameRoom as the final vtable at this+0x00 |
| `800ED544` | `CondEnemyGroupDie_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondEnemyGroupDie as the final vtable at this+0x00 |
| `800ED580` | `EnAtkSpearDance_Ctor` | constructor: calls base constructor(s) EnAtkSpearBase_Ctor, then stores __vt__EnAtkSpearDance as the final vtable at this+0x00 |
| `800ED5D8` | `CondLightOn_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondLightOn as the final vtable at this+0x00 |
| `800ED614` | `EnTopoo2_Ctor` | constructor: calls base constructor(s) EnemyTypicalStrategy_Ctor, then stores __vt__EnTopoo2 as the final vtable at this+0x00 |
| `800ED6EC` | `EnZenmai_Ctor` | constructor: calls base constructor(s) EnHeyMask_Ctor, then stores __vt__EnZenmai as the final vtable at this+0x00 |
| `800ED730` | `CondWaterAllOff_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondWaterAllOff as the final vtable at this+0x00 |
| `800ED778` | `CondStartFromScript_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondStartFromScript as the final vtable at this+0x00 |
| `800ED86C` | `CondCandleAllOff_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondCandleAllOff as the final vtable at this+0x00 |
| `800ED8B4` | `CondCandleAllOn_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondCandleAllOn as the final vtable at this+0x00 |
| `800ED8FC` | `CondEnemyDie_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondEnemyDie as the final vtable at this+0x00 |
| `800ED938` | `CondAlwaysTrue_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__CondAlwaysTrue as the final vtable at this+0x00 |
| `800ED974` | `EnFindPlayerOnRail_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnFindPlayerOnRail as the final vtable at this+0x00 |
| `800ED9B0` | `EnJewel_Ctor` | constructor: calls base constructor(s) EnFiniteItem_Ctor, then stores __vt__EnJewel as the final vtable at this+0x00 |
| `800EDDD4` | `EnHeySpear_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnHeySpear as the final vtable at this+0x00 |
| `800EDF10` | `AEnEBone_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__AEnEBone as the final vtable at this+0x00 |
| `800EDF6C` | `EnGold_Ctor` | constructor: calls base constructor(s) EnFiniteItem_Ctor, then stores __vt__EnGold as the final vtable at this+0x00 |
| `800EDFD4` | `EnTopoo_Ctor` | constructor: calls base constructor(s) EnemyTypicalStrategy_Ctor, then stores __vt__EnTopoo as the final vtable at this+0x00 |
| `800EE0C4` | `AEnBarbell_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__AEnBarbell as the final vtable at this+0x00 |
| `800EE100` | `khEnElWater_Ctor` | constructor: calls base constructor(s) khEnElement_Ctor, then stores __vt__khEnElWater as the final vtable at this+0x00 |
| `800EE144` | `khEnElIce_Ctor` | constructor: calls base constructor(s) khEnElement_Ctor, then stores __vt__khEnElIce as the final vtable at this+0x00 |
| `800EE188` | `AEnNoMove2_Ctor` | constructor: calls base constructor(s) fn_800F61AC, then stores __vt__AEnNoMove2 as the final vtable at this+0x00 |
| `800EE238` | `khEnElFire_Ctor` | constructor: calls base constructor(s) khEnElement_Ctor, then stores __vt__khEnElFire as the final vtable at this+0x00 |
| `800EE27C` | `AEnBeam2_Ctor` | constructor called by the factory fn_800F10A8: stores __vt__AEnBeam2 (the most-derived of the vtables it stores) at this+0x00; base calls fn_800F6938 |
| `800EE2C8` | `SaEnCheckTime_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__SaEnCheckTime as the final vtable at this+0x00 |
| `800EE304` | `AEnBeam1_Ctor` | constructor called by the factory fn_800F1124: stores __vt__AEnBeam1 (the most-derived of the vtables it stores) at this+0x00; base calls fn_800F6938 |
| `800EE350` | `EnGhostB_Ctor` | constructor: calls base constructor(s) EnemyTypicalStrategy_Ctor, then stores __vt__EnGhostB as the final vtable at this+0x00 |
| `800EE394` | `AEnNoMove1_Ctor` | constructor: calls base constructor(s) fn_800F61AC, then stores __vt__AEnNoMove1 as the final vtable at this+0x00 |
| `800EE3D8` | `EnKansi_Ctor` | constructor called by the factory fn_800EF388: stores __vt__EnKansi (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, fn_8014F6D0 |
| `800EE538` | `EnOtobira_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, fn_8014F6D0, then stores __vt__EnOtobira as the final vtable at this+0x00 |
| `800EE6B0` | `EnPet_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnPet as the final vtable at this+0x00 |
| `800EE800` | `EnAtkSpear2_Ctor` | constructor: calls base constructor(s) EnAtkSpearBase_Ctor, then stores __vt__EnAtkSpear2 as the final vtable at this+0x00 |
| `800EE844` | `EnBasicTsuri_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnBasicTsuri as the final vtable at this+0x00 |
| `800EE958` | `EnAtkSpear_Ctor` | constructor: calls base constructor(s) EnAtkSpearBase_Ctor, then stores __vt__EnAtkSpear as the final vtable at this+0x00 |
| `800EE99C` | `EnFont_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnFont as the final vtable at this+0x00 |
| `800EE9D8` | `EnNoMove_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__EnNoMove as the final vtable at this+0x00 |
| `800EEA14` | `EnAtkChakasu_Dtor` | destructor shape (null check, stores __vt__12EnAtkChakasu first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800EEA94` | `EnFindPlayerFar_Dtor` | destructor shape (null check, stores __vt__15EnFindPlayerFar first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800EEB08` | `EnFindPlayerNear_Dtor` | destructor shape (null check, stores __vt__16EnFindPlayerNear first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800EEB7C` | `EnFindPlayerInf_Dtor` | destructor shape (null check, stores __vt__15EnFindPlayerInf first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800EEBF0` | `EnemyTypicalStrategy_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5dc bytes then EnemyTypicalStrategy_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EEC28` | `EnHeypo_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5e0 bytes, then EnHeypo_Ctor (fn_800CA1A8); entry in the strategy factory table lbl_80365A60 |
| `800EEC60` | `EnHeyMask_Create` | placement-new (fn_800C2370 returns its buffer) of 0x168 bytes then EnHeyMask_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EEC98` | `EnAtkPunch_Create` | placement-new (fn_800C2370 returns its buffer) of 0x90 bytes then EnAtkPunch_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EECD0` | `AITubone_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1b0 bytes, then AITubone_Ctor (fn_800F1BB0); entry in the strategy factory table lbl_80365A60 |
| `800EED08` | `EnPianist_Create` | placement-new (fn_800C2370 returns its buffer) of 0x52c bytes then EnPianist_Ctor (fn_800CB928); entry in the strategy factory table lbl_80365A60 |
| `800EED40` | `EnMiniGameGhost_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5dc bytes then EnMiniGameGhost_Ctor (fn_800C9BD0); entry in the strategy factory table lbl_80365A60 |
| `800EED78` | `EnAtkChakasu_Create` | placement-new (fn_800C2370 returns its buffer) of 0x50 bytes, then EnAtkChakasu_Ctor (fn_800F1B70); entry in the strategy factory table lbl_80365A60 |
| `800EEDB0` | `AEnKiBase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x130 bytes then AEnKiBase_Ctor (fn_800F71B0); entry in the strategy factory table lbl_80365A60 |
| `800EEDE8` | `AEnKiSentak_Create` | placement-new (fn_800C2370 returns its buffer) of 0x130 bytes then AEnKiSentak_Ctor (fn_800F7A8C); entry in the strategy factory table lbl_80365A60 |
| `800EEE20` | `AEnKiEtc_Create` | placement-new (fn_800C2370 returns its buffer) of 0x130 bytes then AEnKiEtc_Ctor (fn_800F8100); entry in the strategy factory table lbl_80365A60 |
| `800EEE58` | `EnRandomMove_Create` | placement-new (fn_800C2370 returns its buffer) of 0x20 bytes, then EnRandomMove_Ctor (fn_800D331C); entry in the strategy factory table lbl_80365A60 |
| `800EEE90` | `EnKey_Create` | placement-new (fn_800C2370 returns its buffer) of 0x214 bytes then EnKey_Ctor (fn_800D0370); entry in the strategy factory table lbl_80365A60 |
| `800EEEC8` | `TestGenerator_Create` | placement-new (fn_800C2370 returns its buffer) of 0x28 bytes, then TestGenerator_Ctor (fn_800C32B8); entry in the strategy factory table lbl_80365A60 |
| `800EEF00` | `SaEnCook_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2e0 bytes then SaEnCook_Ctor (fn_80148584); entry in the strategy factory table lbl_80365A60 |
| `800EEF38` | `SaEnRat_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1f8 bytes then SaEnRat_Ctor (fn_80158D1C); entry in the strategy factory table lbl_80365A60 |
| `800EEF7C` | `AEnSimple1_Create` | placement-new (fn_800C2370 returns its buffer) of 0x210 bytes then AEnSimple1_Ctor (fn_800FAC18); entry in the strategy factory table lbl_80365A60 |
| `800EEFC0` | `AEnSimple2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1dc bytes then AEnSimple2_Ctor (fn_800FBE7C); entry in the strategy factory table lbl_80365A60 |
| `800EF048` | `AGeSimple1_Create` | placement-new (fn_800C2370 returns its buffer) of 0x34 bytes, then AGeSimple1_Ctor (fn_80110E54); entry in the strategy factory table lbl_80365A60 |
| `800EF080` | `SaEnRat2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x218 bytes then SaEnRat2_Ctor (fn_801593EC); entry in the strategy factory table lbl_80365A60 |
| `800EF0C4` | `BatGenerator1_Create` | placement-new (fn_800C2370 returns its buffer) of 0x40 bytes, then BatGenerator1_Ctor (fn_8015B860); entry in the strategy factory table lbl_80365A60 |
| `800EF0FC` | `BatGenerator2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x44 bytes, then BatGenerator2_Ctor (fn_8015BE78); entry in the strategy factory table lbl_80365A60 |
| `800EF134` | `SaEnBat_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1fc bytes then SaEnBat_Ctor (fn_8015A88C); entry in the strategy factory table lbl_80365A60 |
| `800EF178` | `SaEnBat2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x210 bytes then SaEnBat2_Ctor (fn_8015AF18); entry in the strategy factory table lbl_80365A60 |
| `800EF1BC` | `EnHakase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x18 bytes, then EnHakase_Ctor (fn_800D321C); entry in the strategy factory table lbl_80365A60 |
| `800EF1F4` | `AEnAtUpper_Create` | placement-new (fn_800C2370 returns its buffer) of 0xb8 bytes then AEnAtUpper_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EF22C` | `SaEnAtBodyPress_Create` | placement-new (fn_800C2370 returns its buffer) of 0x6c bytes then SaEnAtBodyPress_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EF264` | `AEnBuilder_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2c4 bytes then AEnBuilder_Ctor (fn_8010C908); entry in the strategy factory table lbl_80365A60 |
| `800EF29C` | `AGeMinigame1_Create` | placement-new (fn_800C2370 returns its buffer) of 0x3c bytes, then AGeMinigame1_Ctor (fn_80111D10); entry in the strategy factory table lbl_80365A60 |
| `800EF2D4` | `AEnFamily_Create` | placement-new (fn_800C2370 returns its buffer) of 0x22c bytes then AEnFamily_Ctor (fn_8010302C); entry in the strategy factory table lbl_80365A60 |
| `800EF30C` | `AEnDog_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1fc bytes then AEnDog_Ctor (fn_80106B7C); entry in the strategy factory table lbl_80365A60 |
| `800EF344` | `SaEnTelesa2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x208 bytes then SaEnTelesa2_Ctor (fn_80155854); entry in the strategy factory table lbl_80365A60 |
| `800EF388` | `EnKansi_Create` | placement-new (fn_800C2370 returns its buffer) of 0x138 bytes then EnKansi_Ctor (fn_800EE3D8); entry in the strategy factory table lbl_80365A60 |
| `800EF3C0` | `SaEnTakara1_Create` | placement-new (fn_800C2370 returns its buffer) of 0xe0 bytes, then SaEnTakara1_Ctor (fn_80153774); entry in the strategy factory table lbl_80365A60 |
| `800EF3F8` | `TelesaManager_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5d8 bytes then TelesaManager_Ctor (fn_800C36E0); entry in the strategy factory table lbl_80365A60 |
| `800EF430` | `AEnKaguBase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2c bytes, then AEnKaguBase_Ctor (fn_800F61AC); entry in the strategy factory table lbl_80365A60 |
| `800EF468` | `AEnBeamBase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1d0 bytes then AEnBeamBase_Ctor (fn_800F6938); entry in the strategy factory table lbl_80365A60 |
| `800EF4AC` | `SaEnTelephone_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2c bytes, then SaEnTelephone_Ctor (fn_8014F6D0); entry in the strategy factory table lbl_80365A60 |
| `800EF4E4` | `AEnAtThrow_Create` | placement-new (fn_800C2370 returns its buffer) of 0x6c bytes then AEnAtThrow_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EF51C` | `AEnAtSkull_Create` | placement-new (fn_800C2370 returns its buffer) of 0x78 bytes then AEnAtSkull_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EF554` | `AEnHustler_Create` | placement-new (fn_800C2370 returns its buffer) of 0x21c bytes then AEnHustler_Ctor (fn_80100FEC); entry in the strategy factory table lbl_80365A60 |
| `800EF58C` | `SaEnWaiter_Create` | placement-new (fn_800C2370 returns its buffer) of 0x384 bytes then SaEnWaiter_Ctor (fn_8014E0E0); entry in the strategy factory table lbl_80365A60 |
| `800EF5C4` | `SaEnKeito1_Create` | placement-new (fn_800C2370 returns its buffer) of 0x350 bytes then SaEnKeito1_Ctor (fn_8014D0BC); entry in the strategy factory table lbl_80365A60 |
| `800EF5FC` | `AIGirl_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1d0 bytes then AIGirl_Ctor (fn_800F1AA4); entry in the strategy factory table lbl_80365A60 |
| `800EF634` | `AEnESkull_Create` | placement-new (fn_800C2370 returns its buffer) of 0x600 bytes, then AEnESkull_Ctor (fn_80109FE8); entry in the strategy factory table lbl_80365A60 |
| `800EF66C` | `SaEnFood_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1f4 bytes then SaEnFood_Ctor (fn_8014BA3C); entry in the strategy factory table lbl_80365A60 |
| `800EF6A4` | `AEnTwins_Create` | placement-new (fn_800C2370 returns its buffer) of 0x304 bytes then AEnTwins_Ctor (fn_8010AB08); entry in the strategy factory table lbl_80365A60 |
| `800EF6DC` | `AGeHideSeek_Create` | placement-new (fn_800C2370 returns its buffer) of 0x4c bytes, then AGeHideSeek_Ctor (fn_801125B8); entry in the strategy factory table lbl_80365A60 |
| `800EF714` | `KtEnTsuriKihon_Create` | placement-new (fn_800C2370 returns its buffer) of 0x110 bytes, then KtEnTsuriKihon_Ctor (fn_80098EDC); entry in the strategy factory table lbl_80365A60 |
| `800EF74C` | `KtEnTsuriYoko_Create` | placement-new (fn_800C2370 returns its buffer) of 0xe8 bytes, then KtEnTsuriYoko_Ctor (fn_8009992C); entry in the strategy factory table lbl_80365A60 |
| `800EF784` | `KtEnTsuriKaiten_Create` | placement-new (fn_800C2370 returns its buffer) of 0xe8 bytes, then KtEnTsuriKaiten_Ctor (fn_80099BC4); entry in the strategy factory table lbl_80365A60 |
| `800EF7BC` | `KtEnTsuriKoe_Create` | placement-new (fn_800C2370 returns its buffer) of 0x124 bytes, then KtEnTsuriKoe_Ctor (fn_80099F88); entry in the strategy factory table lbl_80365A60 |
| `800EF7F4` | `KtEnTsuriTako_Create` | placement-new (fn_800C2370 returns its buffer) of 0x130 bytes, then KtEnTsuriTako_Ctor (fn_8009A370); entry in the strategy factory table lbl_80365A60 |
| `800EF82C` | `SaEnEater_Create` | placement-new (fn_800C2370 returns its buffer) of 0x244 bytes then SaEnEater_Ctor (fn_80149C28); entry in the strategy factory table lbl_80365A60 |
| `800EF864` | `khGenElFire_Create` | placement-new (fn_800C2370 returns its buffer) of 0x54 bytes, then khGenElFire_Ctor (fn_8017D678); entry in the strategy factory table lbl_80365A60 |
| `800EF89C` | `khGenElIce_Create` | placement-new (fn_800C2370 returns its buffer) of 0x44 bytes, then khGenElIce_Ctor (fn_8017E90C); entry in the strategy factory table lbl_80365A60 |
| `800EF8D4` | `khGenElWater_Create` | placement-new (fn_800C2370 returns its buffer) of 0x4c bytes, then khGenElWater_Ctor (fn_800F1940); entry in the strategy factory table lbl_80365A60 |
| `800EF90C` | `AEnSkull_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5f4 bytes, then AEnSkull_Ctor (fn_801098C4); entry in the strategy factory table lbl_80365A60 |
| `800EF944` | `AIShower_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1d8 bytes then AIShower_Ctor (fn_8006ADDC); entry in the strategy factory table lbl_80365A60 |
| `800EF97C` | `SaEnSituji_Create` | placement-new (fn_800C2370 returns its buffer) of 0x3d0 bytes then SaEnSituji_Ctor (fn_801458B0); entry in the strategy factory table lbl_80365A60 |
| `800EF9B4` | `KtEnUranai_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1e8 bytes, then KtEnUranai_Ctor (fn_8009B678); entry in the strategy factory table lbl_80365A60 |
| `800EF9EC` | `KtEnObaasan_Create` | placement-new (fn_800C2370 returns its buffer) of 0x284 bytes, then KtEnObaasan_Ctor (fn_8009BC0C); entry in the strategy factory table lbl_80365A60 |
| `800EFA24` | `KtEnGaka_Create` | placement-new (fn_800C2370 returns its buffer) of 0x224 bytes, then KtEnGaka_Ctor (fn_8009D450); entry in the strategy factory table lbl_80365A60 |
| `800EFA5C` | `KtEnTubone_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1e8 bytes, then KtEnTubone_Ctor (fn_8009D848); entry in the strategy factory table lbl_80365A60 |
| `800EFA94` | `KtEnDenwa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1d8 bytes, then KtEnDenwa_Ctor (fn_8009DD18); entry in the strategy factory table lbl_80365A60 |
| `800EFACC` | `khEnDemoTelesaBig_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1ac bytes, then khEnDemoTelesaBig_Ctor (fn_800F1624); entry in the strategy factory table lbl_80365A60 |
| `800EFB04` | `khEnGoldRat_Create` | placement-new (fn_800C2370 returns its buffer) of 0x23c bytes then khEnGoldRat_Ctor (fn_801850F4); entry in the strategy factory table lbl_80365A60 |
| `800EFB48` | `SaEnDancer_Create` | placement-new (fn_800C2370 returns its buffer) of 0x414 bytes then SaEnDancer_Ctor (fn_8014169C); entry in the strategy factory table lbl_80365A60 |
| `800EFB80` | `AIFire_Create` | placement-new (fn_800C2370 returns its buffer) of 0x210 bytes then AIFire_Ctor (fn_8006C2DC); entry in the strategy factory table lbl_80365A60 |
| `800EFBB8` | `AIShadow_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1c4 bytes, then AIShadow_Ctor (fn_8006DDC8); entry in the strategy factory table lbl_80365A60 |
| `800EFBF0` | `KtEnBaby_Create` | placement-new (fn_800C2370 returns its buffer) of 0x230 bytes, then KtEnBaby_Ctor (fn_8009E180); entry in the strategy factory table lbl_80365A60 |
| `800EFC28` | `khEnKekkai_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1bc bytes, then khEnKekkai_Ctor (fn_801805E8); entry in the strategy factory table lbl_80365A60 |
| `800EFC60` | `EnAtkBanaoba_Create` | placement-new (fn_800C2370 returns its buffer) of 0x54 bytes then EnAtkBanaoba_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EFC98` | `SaEnBossMiniTelesa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x420 bytes then SaEnBossMiniTelesa_Ctor (fn_8013A6A0); entry in the strategy factory table lbl_80365A60 |
| `800EFCDC` | `AITurara_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1f4 bytes, then AITurara_Ctor (fn_8006F298); entry in the strategy factory table lbl_80365A60 |
| `800EFD14` | `AIFall_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1bc bytes, then AIFall_Ctor (fn_8006F9D4); entry in the strategy factory table lbl_80365A60 |
| `800EFD4C` | `KtEnMoku_Create` | placement-new (fn_800C2370 returns its buffer) of 0x24c bytes, then KtEnMoku_Ctor (fn_800A0658); entry in the strategy factory table lbl_80365A60 |
| `800EFD84` | `KtEnBabyball_Create` | placement-new (fn_800C2370 returns its buffer) of 0x228 bytes, then KtEnBabyball_Ctor (fn_800A2218); entry in the strategy factory table lbl_80365A60 |
| `800EFDBC` | `SaEnBossTelesa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2e8 bytes then SaEnBossTelesa_Ctor (fn_801370DC); entry in the strategy factory table lbl_80365A60 |
| `800EFDF4` | `AISnowman_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1f8 bytes then AISnowman_Ctor (fn_80070398); entry in the strategy factory table lbl_80365A60 |
| `800EFE2C` | `AIIce_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1b8 bytes, then AIIce_Ctor (fn_80071A00); entry in the strategy factory table lbl_80365A60 |
| `800EFE64` | `AGeSimple2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2c bytes, then AGeSimple2_Ctor (fn_801115DC); entry in the strategy factory table lbl_80365A60 |
| `800EFE9C` | `SaEnRat3_Create` | placement-new (fn_800C2370 returns its buffer) of 0x23c bytes then SaEnRat3_Ctor (fn_8013642C); entry in the strategy factory table lbl_80365A60 |
| `800EFEE0` | `SaEnTelesa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x3a4 bytes then SaEnTelesa_Ctor (fn_80130C14); entry in the strategy factory table lbl_80365A60 |
| `800EFF18` | `EnJewel_Create` | placement-new (fn_800C2370 returns its buffer) of 0x218 bytes, then EnJewel_Ctor (fn_800ED9B0); entry in the strategy factory table lbl_80365A60 |
| `800EFF50` | `TelesaGenerator_Create` | placement-new (fn_800C2370 returns its buffer) of 0x34 bytes, then TelesaGenerator_Ctor (fn_8015312C); entry in the strategy factory table lbl_80365A60 |
| `800EFF88` | `AEnAtCar_Create` | placement-new (fn_800C2370 returns its buffer) of 0x60 bytes then AEnAtCar_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EFFC0` | `AEnAtPlane_Create` | placement-new (fn_800C2370 returns its buffer) of 0xc0 bytes then AEnAtPlane_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800EFFF8` | `EnFakeDoor_Create` | placement-new (fn_800C2370 returns its buffer) of 0x3c bytes then EnFakeDoor_Ctor (fn_800D50AC); entry in the strategy factory table lbl_80365A60 |
| `800F0030` | `AEnToy_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1fc bytes then AEnToy_Ctor (fn_8010C44C); entry in the strategy factory table lbl_80365A60 |
| `800F0068` | `EnFindPlayerFar_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1c bytes, then EnFindPlayerFar_Ctor (fn_800F1854); entry in the strategy factory table lbl_80365A60 |
| `800F00A0` | `EnFindPlayerNear_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1c bytes, then EnFindPlayerNear_Ctor (fn_800F1810); entry in the strategy factory table lbl_80365A60 |
| `800F00D8` | `EnFindPlayerInf_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1c bytes, then EnFindPlayerInf_Ctor (fn_800F17CC); entry in the strategy factory table lbl_80365A60 |
| `800F0110` | `CondAlwaysTrue_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondAlwaysTrue_Ctor (fn_800ED938); entry in the strategy factory table lbl_80365A60 |
| `800F0148` | `EnFrightenBase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x38 bytes then EnFrightenBase_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F0180` | `AILamp_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1b0 bytes, then AILamp_Ctor (fn_800F1724); entry in the strategy factory table lbl_80365A60 |
| `800F01B8` | `EnKarakuri_Create` | placement-new (fn_800C2370 returns its buffer) of 0x27c bytes then EnKarakuri_Ctor (fn_800CE97C); entry in the strategy factory table lbl_80365A60 |
| `800F01F0` | `khEnStar_Create` | placement-new (fn_800C2370 returns its buffer) of 0x214 bytes then khEnStar_Ctor (fn_800F16C8); entry in the strategy factory table lbl_80365A60 |
| `800F0234` | `khGenStar_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2c bytes, then khGenStar_Ctor (fn_80181ED4); entry in the strategy factory table lbl_80365A60 |
| `800F026C` | `KtEnKeito_Create` | placement-new (fn_800C2370 returns its buffer) of 0x35c bytes, then KtEnKeito_Ctor (fn_8009CAAC); entry in the strategy factory table lbl_80365A60 |
| `800F02A4` | `EnItemObake_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5e0 bytes, then EnItemObake_Ctor (fn_800D52D0); entry in the strategy factory table lbl_80365A60 |
| `800F02DC` | `EnKinopio_Create` | placement-new (fn_800C2370 returns its buffer) of 0x13c bytes then __ct__9EnKinopioFv; entry in the strategy factory table lbl_80365A60 |
| `800F0314` | `khEnDemoTelesa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1c4 bytes, then khEnDemoTelesa_Ctor (fn_800F1580); entry in the strategy factory table lbl_80365A60 |
| `800F034C` | `khGenDemoTelesa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x30 bytes, then khGenDemoTelesa_Ctor (fn_800F1520); entry in the strategy factory table lbl_80365A60 |
| `800F0384` | `SaEnDancer2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1d0 bytes then SaEnDancer2_Ctor (fn_8012DB80); entry in the strategy factory table lbl_80365A60 |
| `800F03BC` | `EnAtkSyougeki_Create` | placement-new (fn_800C2370 returns its buffer) of 0xa8 bytes then EnAtkSyougeki_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F03F4` | `khEnDemoTelesa2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1bc bytes, then khEnDemoTelesa2_Ctor (fn_800F1484); entry in the strategy factory table lbl_80365A60 |
| `800F042C` | `khGenDemoTelesa2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x20 bytes, then khGenDemoTelesa2_Ctor (fn_800F1448); entry in the strategy factory table lbl_80365A60 |
| `800F0464` | `EnNut_Create` | placement-new (fn_800C2370 returns its buffer) of 0xe8 bytes, then EnNut_Ctor (fn_800D6E80); entry in the strategy factory table lbl_80365A60 |
| `800F049C` | `KtEnKoopa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x230 bytes then KtEnKoopa_Ctor (fn_800A3BC0); entry in the strategy factory table lbl_80365A60 |
| `800F04D4` | `KtEnKoopahead_Create` | placement-new (fn_800C2370 returns its buffer) of 0x3a8 bytes then KtEnKoopahead_Ctor (fn_800A7120); entry in the strategy factory table lbl_80365A60 |
| `800F050C` | `KtEnKoopabomb_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1d8 bytes, then KtEnKoopabomb_Ctor (fn_800A8A3C); entry in the strategy factory table lbl_80365A60 |
| `800F0544` | `SaEnKoopaTelesa_Create` | placement-new (fn_800C2370 returns its buffer) of 0x314 bytes then SaEnKoopaTelesa_Ctor (fn_80125DEC); entry in the strategy factory table lbl_80365A60 |
| `800F057C` | `khEnElDoorBase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1b8 bytes, then khEnElDoorBase_Ctor (fn_8017FC98); entry in the strategy factory table lbl_80365A60 |
| `800F05B4` | `khGenElDoorBase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x20 bytes, then khGenElDoorBase_Ctor (fn_800F140C); entry in the strategy factory table lbl_80365A60 |
| `800F05EC` | `AEnPoltergeist_Create` | placement-new (fn_800C2370 returns its buffer) of 0x7c bytes then AEnPoltergeist_Ctor (fn_8010F15C); entry in the strategy factory table lbl_80365A60 |
| `800F0624` | `SaEnCandle_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1c8 bytes then SaEnCandle_Ctor (fn_801259A0); entry in the strategy factory table lbl_80365A60 |
| `800F065C` | `EnElementJewel_Create` | placement-new (fn_800C2370 returns its buffer) of 0x220 bytes then EnElementJewel_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F0694` | `EnPearl_Create` | placement-new (fn_800C2370 returns its buffer) of 0x21c bytes then EnPearl_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F06CC` | `AEnItemBomb_Create` | placement-new (fn_800C2370 returns its buffer) of 0x248 bytes then AEnItemBomb_Ctor (fn_8010FED8); entry in the strategy factory table lbl_80365A60 |
| `800F0704` | `EnTelesaBall_Create` | placement-new (fn_800C2370 returns its buffer) of 0x22c bytes then EnTelesaBall_Ctor (fn_800D8A08); entry in the strategy factory table lbl_80365A60 |
| `800F073C` | `SaEnDust_Create` | placement-new (fn_800C2370 returns its buffer) of 0x200 bytes then SaEnDust_Ctor (fn_801252F4); entry in the strategy factory table lbl_80365A60 |
| `800F0774` | `KtEnMoku2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x238 bytes, then KtEnMoku2_Ctor (fn_800A1F28); entry in the strategy factory table lbl_80365A60 |
| `800F07AC` | `KtEnIsu02_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1d8 bytes, then KtEnIsu02_Ctor (fn_8009E024); entry in the strategy factory table lbl_80365A60 |
| `800F07E4` | `KtEnPillar_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1a8 bytes, then KtEnPillar_Ctor (fn_800A9C7C); entry in the strategy factory table lbl_80365A60 |
| `800F081C` | `AEnNegativeItemRandom_Create` | placement-new (fn_800C2370 returns its buffer) of 0x258 bytes, then AEnNegativeItemRandom_Ctor (fn_800ECF6C); entry in the strategy factory table lbl_80365A60 |
| `800F0854` | `AEnHeartItemEscape_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2b4 bytes then AEnHeartItemEscape_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F088C` | `CondEventFlagOff_Create` | placement-new (fn_800C2370 returns its buffer) of 0x18 bytes, then CondEventFlagOff_Ctor (fn_800ED1A0); entry in the strategy factory table lbl_80365A60 |
| `800F08C4` | `CondEventFlagOn_Create` | placement-new (fn_800C2370 returns its buffer) of 0x18 bytes, then CondEventFlagOn_Ctor (fn_800ED1E8); entry in the strategy factory table lbl_80365A60 |
| `800F08FC` | `EnCrown_Create` | placement-new (fn_800C2370 returns its buffer) of 0x218 bytes, then EnCrown_Ctor (fn_800ED230); entry in the strategy factory table lbl_80365A60 |
| `800F0934` | `EnAtkEscape_Create` | placement-new (fn_800C2370 returns its buffer) of 0x6c bytes then EnAtkEscape_Ctor (fn_800ED298); entry in the strategy factory table lbl_80365A60 |
| `800F096C` | `CondAccess_Create` | placement-new (fn_800C2370 returns its buffer) of 0x18 bytes, then CondAccess_Ctor (fn_800ED2E4); entry in the strategy factory table lbl_80365A60 |
| `800F09A4` | `EnNegativeItem_Create` | placement-new (fn_800C2370 returns its buffer) of 0x258 bytes, then EnNegativeItem_Ctor (fn_800ED320); entry in the strategy factory table lbl_80365A60 |
| `800F09DC` | `EnTopoo3_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5dc bytes, then EnTopoo3_Ctor (fn_800ED36C); entry in the strategy factory table lbl_80365A60 |
| `800F0A14` | `EnKareki_Create` | placement-new (fn_800C2370 returns its buffer) of 0xe4 bytes, then EnKareki_Ctor (fn_800ED3C4); entry in the strategy factory table lbl_80365A60 |
| `800F0A4C` | `EnBlossom_Create` | placement-new (fn_800C2370 returns its buffer) of 0xe4 bytes, then EnBlossom_Ctor (fn_800ED41C); entry in the strategy factory table lbl_80365A60 |
| `800F0A84` | `EnSeed_Create` | placement-new (fn_800C2370 returns its buffer) of 0xe4 bytes, then EnSeed_Ctor (fn_800ED474); entry in the strategy factory table lbl_80365A60 |
| `800F0ABC` | `CondNotComplete_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondNotComplete_Ctor (fn_800ED4CC); entry in the strategy factory table lbl_80365A60 |
| `800F0AF4` | `EnAtkChakasuBase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x50 bytes then EnAtkChakasuBase_Ctor (fn_800DEB2C); entry in the strategy factory table lbl_80365A60 |
| `800F0B30` | `CondInSameRoom_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondInSameRoom_Ctor (fn_800ED508); entry in the strategy factory table lbl_80365A60 |
| `800F0B68` | `CondEnemyGroupDie_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondEnemyGroupDie_Ctor (fn_800ED544); entry in the strategy factory table lbl_80365A60 |
| `800F0BA0` | `EnAtkSpearDance_Create` | placement-new (fn_800C2370 returns its buffer) of 0xb0 bytes, then EnAtkSpearDance_Ctor (fn_800ED580); entry in the strategy factory table lbl_80365A60 |
| `800F0BD8` | `CondLightOn_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondLightOn_Ctor (fn_800ED5D8); entry in the strategy factory table lbl_80365A60 |
| `800F0C10` | `EnTopoo2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5dc bytes, then EnTopoo2_Ctor (fn_800ED614); entry in the strategy factory table lbl_80365A60 |
| `800F0C48` | `EnZenmai_Create` | placement-new (fn_800C2370 returns its buffer) of 0x168 bytes, then EnZenmai_Ctor (fn_800ED6EC); entry in the strategy factory table lbl_80365A60 |
| `800F0C80` | `CondWaterAllOff_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondWaterAllOff_Ctor (fn_800ED730); entry in the strategy factory table lbl_80365A60 |
| `800F0CB8` | `CondStartFromScript_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondStartFromScript_Ctor (fn_800ED778); entry in the strategy factory table lbl_80365A60 |
| `800F0CF0` | `CondCandleAllOff_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondCandleAllOff_Ctor (fn_800ED86C); entry in the strategy factory table lbl_80365A60 |
| `800F0D28` | `CondCandleAllOn_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondCandleAllOn_Ctor (fn_800ED8B4); entry in the strategy factory table lbl_80365A60 |
| `800F0D60` | `CondEnemyDie_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then CondEnemyDie_Ctor (fn_800ED8FC); entry in the strategy factory table lbl_80365A60 |
| `800F0D98` | `EnFindPlayerOnRail_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then EnFindPlayerOnRail_Ctor (fn_800ED974); entry in the strategy factory table lbl_80365A60 |
| `800F0DD0` | `EnHeartItem_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2b4 bytes then EnHeartItem_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F0E08` | `EnBanana_Create` | placement-new (fn_800C2370 returns its buffer) of 0x1c0 bytes then EnBanana_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F0E40` | `EnHeySpear_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then EnHeySpear_Ctor (fn_800EDDD4); entry in the strategy factory table lbl_80365A60 |
| `800F0E78` | `EnAtkKage_Create` | placement-new (fn_800C2370 returns its buffer) of 0x7c bytes then EnAtkKage_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F0EB0` | `AEnEBone_Create` | placement-new (fn_800C2370 returns its buffer) of 0x18 bytes, then AEnEBone_Ctor (fn_800EDF10); entry in the strategy factory table lbl_80365A60 |
| `800F0EE8` | `EnGold_Create` | placement-new (fn_800C2370 returns its buffer) of 0x218 bytes, then EnGold_Ctor (fn_800EDF6C); entry in the strategy factory table lbl_80365A60 |
| `800F0F20` | `EnTopoo_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5dc bytes, then EnTopoo_Ctor (fn_800EDFD4); entry in the strategy factory table lbl_80365A60 |
| `800F0F58` | `EnMarioItem_Create` | placement-new (fn_800C2370 returns its buffer) of 0x234 bytes then EnMarioItem_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F0F90` | `AEnBarbell_Create` | placement-new (fn_800C2370 returns its buffer) of 0x3c bytes, then AEnBarbell_Ctor (fn_800EE0C4); entry in the strategy factory table lbl_80365A60 |
| `800F0FC8` | `khEnElWater_Create` | placement-new (fn_800C2370 returns its buffer) of 0x228 bytes, then khEnElWater_Ctor (fn_800EE100); entry in the strategy factory table lbl_80365A60 |
| `800F1000` | `khEnElIce_Create` | placement-new (fn_800C2370 returns its buffer) of 0x228 bytes, then khEnElIce_Ctor (fn_800EE144); entry in the strategy factory table lbl_80365A60 |
| `800F1038` | `AEnNoMove2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x30 bytes, then AEnNoMove2_Ctor (fn_800EE188); entry in the strategy factory table lbl_80365A60 |
| `800F1070` | `khEnElFire_Create` | placement-new (fn_800C2370 returns its buffer) of 0x228 bytes, then khEnElFire_Ctor (fn_800EE238); entry in the strategy factory table lbl_80365A60 |
| `800F10A8` | `AEnBeam2_Create` | placement-new (fn_800C2370 returns its buffer) of 0x23c bytes then AEnBeam2_Ctor (fn_800EE27C); entry in the strategy factory table lbl_80365A60 |
| `800F10EC` | `SaEnCheckTime_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2c bytes, then SaEnCheckTime_Ctor (fn_800EE2C8); entry in the strategy factory table lbl_80365A60 |
| `800F1124` | `AEnBeam1_Create` | placement-new (fn_800C2370 returns its buffer) of 0x21c bytes then AEnBeam1_Ctor (fn_800EE304); entry in the strategy factory table lbl_80365A60 |
| `800F1168` | `EnGhostB_Create` | placement-new (fn_800C2370 returns its buffer) of 0x5dc bytes, then EnGhostB_Ctor (fn_800EE350); entry in the strategy factory table lbl_80365A60 |
| `800F11A0` | `AEnNoMove1_Create` | placement-new (fn_800C2370 returns its buffer) of 0x2c bytes, then AEnNoMove1_Ctor (fn_800EE394); entry in the strategy factory table lbl_80365A60 |
| `800F11D8` | `EnOtobira_Create` | placement-new (fn_800C2370 returns its buffer) of 0x138 bytes, then EnOtobira_Ctor (fn_800EE538); entry in the strategy factory table lbl_80365A60 |
| `800F1210` | `EnPet_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then EnPet_Ctor (fn_800EE6B0); entry in the strategy factory table lbl_80365A60 |
| `800F1248` | `EnAtkToritsuki_Create` | placement-new (fn_800C2370 returns its buffer) of 0xa8 bytes then EnAtkToritsuki_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F1280` | `EnAtkSpear2_Create` | placement-new (fn_800C2370 returns its buffer) of 0xa0 bytes, then EnAtkSpear2_Ctor (fn_800EE800); entry in the strategy factory table lbl_80365A60 |
| `800F12B8` | `EnBasicTsuri_Create` | placement-new (fn_800C2370 returns its buffer) of 0x24 bytes, then EnBasicTsuri_Ctor (fn_800EE844); entry in the strategy factory table lbl_80365A60 |
| `800F12F0` | `EnFrighten_Create` | placement-new (fn_800C2370 returns its buffer) of 0x40 bytes then EnFrighten_Ctor; entry in the strategy factory table lbl_80365A60 |
| `800F1328` | `EnAtkSpear_Create` | placement-new (fn_800C2370 returns its buffer) of 0xa0 bytes, then EnAtkSpear_Ctor (fn_800EE958); entry in the strategy factory table lbl_80365A60 |
| `800F1360` | `EnFont_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then EnFont_Ctor (fn_800EE99C); entry in the strategy factory table lbl_80365A60 |
| `800F1398` | `EnChase_Create` | placement-new (fn_800C2370 returns its buffer) of 0x74 bytes then EnChase_Ctor (fn_800DB5A0); entry in the strategy factory table lbl_80365A60 |
| `800F13D4` | `EnNoMove_Create` | placement-new (fn_800C2370 returns its buffer) of 0x14 bytes, then EnNoMove_Ctor (fn_800EE9D8); entry in the strategy factory table lbl_80365A60 |
| `800F140C` | `khGenElDoorBase_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__khGenElDoorBase as the final vtable at this+0x00 |
| `800F1448` | `khGenDemoTelesa2_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__khGenDemoTelesa2 as the final vtable at this+0x00 |
| `800F1484` | `khEnDemoTelesa2_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__khEnDemoTelesa2 as the final vtable at this+0x00 |
| `800F1520` | `khGenDemoTelesa_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__khGenDemoTelesa as the final vtable at this+0x00 |
| `800F1580` | `khEnDemoTelesa_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__khEnDemoTelesa as the final vtable at this+0x00 |
| `800F1624` | `khEnDemoTelesaBig_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__khEnDemoTelesaBig as the final vtable at this+0x00 |
| `800F16C8` | `khEnStar_Ctor` | constructor called by the factory fn_800F01F0: stores __vt__khEnStar (the most-derived of the vtables it stores) at this+0x00; base calls AEnZakoBase_Ctor |
| `800F1724` | `AILamp_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__AILamp as the final vtable at this+0x00 |
| `800F17CC` | `EnFindPlayerInf_Ctor` | constructor: calls base constructor(s) fn_800D8D48, then stores __vt__EnFindPlayerInf as the final vtable at this+0x00 |
| `800F1810` | `EnFindPlayerNear_Ctor` | constructor: calls base constructor(s) fn_800D8D48, then stores __vt__EnFindPlayerNear as the final vtable at this+0x00 |
| `800F1854` | `EnFindPlayerFar_Ctor` | constructor: calls base constructor(s) fn_800D8D48, then stores __vt__EnFindPlayerFar as the final vtable at this+0x00 |
| `800F1940` | `khGenElWater_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__khGenElWater as the final vtable at this+0x00 |
| `800F19EC` | `khEnElement_Dtor` | destructor shape (null check, stores __vt__11khEnElement first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800F1AA4` | `AIGirl_Ctor` | constructor called by the factory fn_800EF5FC: stores __vt__AIGirl (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, __ct__13EnemyStrategyFv, __ct__22 |
| `800F1B70` | `EnAtkChakasu_Ctor` | constructor: calls base constructor(s) fn_800DEB2C, then stores __vt__EnAtkChakasu as the final vtable at this+0x00 |
| `800F1BB0` | `AITubone_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__AITubone as the final vtable at this+0x00 |
| `800F59B8` | `AEnZakoBase_ExecState` | target of the slot-7 thunk in the AEnZakoBase vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `800F5B4C` | `AEnZakoBase_EnterState` | target of the slot-8 thunk in the AEnZakoBase vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `800F615C` | `AEnZakoBase_EnterStateThunk` | strategy vtable slot 8 of AEnZakoBase is this this-adjusting thunk (subi r3, 0x64) to 800F5B4C |
| `800F6164` | `AEnZakoBase_ExecStateThunk` | strategy vtable slot 7 of AEnZakoBase is this this-adjusting thunk (subi r3, 0x64) to 800F59B8 |
| `800F617C` | `AEnZakoBase_DtorThunk` | this-adjusting thunk (subi r3, 0x64) branching to __dt__11AEnZakoBaseFv, found in a secondary vtable |
| `800F61AC` | `AEnKaguBase_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__AEnKaguBase as the final vtable at this+0x00 |
| `800F6230` | `AEnKaguBase_ExecState` | vtable slot 7 of AEnKaguBase (AEnKaguBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800F63F8` | `AEnKaguBase_EnterState` | vtable slot 8 of AEnKaguBase (AEnKaguBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800F6884` | `AEnBeamBase_Dtor` | destructor shape (null check, stores __vt__11AEnBeamBase first, extsh. flag test, then operator delete) and slot 3 of that vtable |
| `800F6938` | `AEnBeamBase_Ctor` | constructor called by the factory fn_800EF468: stores __vt__AEnBeamBase (the most-derived of the vtables it stores) at this+0x00; base calls AEnZakoBase_Ctor |
| `800F69B8` | `AEnBeamBase_ExecState` | target of the slot-7 thunk in the AEnBeamBase vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `800F6BF4` | `AEnBeamBase_EnterState` | target of the slot-8 thunk in the AEnBeamBase vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `800F7190` | `AEnBeamBase_EnterStateThunk` | strategy vtable slot 8 of AEnBeamBase is this this-adjusting thunk (subi r3, 0x64) to 800F6BF4 |
| `800F7198` | `AEnBeamBase_ExecStateThunk` | strategy vtable slot 7 of AEnBeamBase is this this-adjusting thunk (subi r3, 0x64) to 800F69B8 |
| `800F71B0` | `AEnKiBase_Ctor` | constructor called by the factory fn_800EEDB0: stores __vt__AEnKiBase (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, __ct__13JAIAnimeSoundFv |
| `800F72A4` | `AEnKiBase_ExecState` | vtable slot 7 of AEnKiBase (AEnKiBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800F7308` | `AEnKiBase_EnterState` | vtable slot 8 of AEnKiBase (AEnKiBase); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800F7A8C` | `AEnKiSentak_Ctor` | constructor called by the factory fn_800EEDE8: stores __vt__AEnKiSentak (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, __ct__13JAIAnimeSoundFv |
| `800F7BA0` | `AEnKiSentak_ExecState` | vtable slot 7 of AEnKiSentak (AEnKiSentak); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800F7C04` | `AEnKiSentak_EnterState` | vtable slot 8 of AEnKiSentak (AEnKiSentak); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800F8100` | `AEnKiEtc_Ctor` | constructor called by the factory fn_800EEE20: stores __vt__AEnKiEtc (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, __ct__13JAIAnimeSoundFv |
| `800F8258` | `AEnKiEtc_ExecState` | vtable slot 7 of AEnKiEtc (AEnKiEtc); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `800F8384` | `AEnKiEtc_EnterState` | vtable slot 8 of AEnKiEtc (AEnKiEtc); EnemyStrategy slot 8 (state entry, called on a state change) |
| `800F83D4` | `AEnBeam1_ExecState` | target of the slot-7 thunk in the AEnBeam1 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `800F8460` | `AEnBeam1_EnterState` | target of the slot-8 thunk in the AEnBeam1 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `800F94D4` | `AEnBeam1_EnterStateThunk` | strategy vtable slot 8 of AEnBeam1 is this this-adjusting thunk (subi r3, 0x64) to 800F8460 |
| `800F94DC` | `AEnBeam1_ExecStateThunk` | strategy vtable slot 7 of AEnBeam1 is this this-adjusting thunk (subi r3, 0x64) to 800F83D4 |
| `800F94F4` | `AEnBeam2_ExecState` | target of the slot-7 thunk in the AEnBeam2 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `800F9638` | `AEnBeam2_EnterState` | target of the slot-8 thunk in the AEnBeam2 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `800FA5F4` | `AEnBeam2_EnterStateThunk` | strategy vtable slot 8 of AEnBeam2 is this this-adjusting thunk (subi r3, 0x64) to 800F9638 |
| `800FA5FC` | `AEnBeam2_ExecStateThunk` | strategy vtable slot 7 of AEnBeam2 is this this-adjusting thunk (subi r3, 0x64) to 800F94F4 |
| `800FA614` | `AEnNoMove1_ExecState` | vtable slot 7 of AEnNoMove1 (AEnNoMove1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800FA6A0` | `AEnNoMove1_EnterState` | vtable slot 8 of AEnNoMove1 (AEnNoMove1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800FA74C` | `AEnNoMove1_Dtor` | destructor shape (null check, stores __vt__10AEnNoMove1 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800FA80C` | `AEnNoMove2_ExecState` | vtable slot 7 of AEnNoMove2 (AEnNoMove2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800FA8C0` | `AEnNoMove2_EnterState` | vtable slot 8 of AEnNoMove2 (AEnNoMove2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800FAB10` | `AEnNoMove2_Dtor` | destructor shape (null check, stores __vt__10AEnNoMove2 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800FAC18` | `AEnSimple1_Ctor` | constructor called by the factory fn_800EEF7C: stores __vt__AEnSimple1 (the most-derived of the vtables it stores) at this+0x00; base calls AEnZakoBase_Ctor |
| `800FAC70` | `AEnSimple1_ExecState` | target of the slot-7 thunk in the AEnSimple1 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `800FAD04` | `AEnSimple1_EnterState` | target of the slot-8 thunk in the AEnSimple1 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `800FBE5C` | `AEnSimple1_EnterStateThunk` | strategy vtable slot 8 of AEnSimple1 is this this-adjusting thunk (subi r3, 0x64) to 800FAD04 |
| `800FBE64` | `AEnSimple1_ExecStateThunk` | strategy vtable slot 7 of AEnSimple1 is this this-adjusting thunk (subi r3, 0x64) to 800FAC70 |
| `800FBE7C` | `AEnSimple2_Ctor` | constructor called by the factory fn_800EEFC0: stores __vt__AEnSimple2 (the most-derived of the vtables it stores) at this+0x00; base calls AEnZakoBase_Ctor |
| `800FBED0` | `AEnSimple2_Dtor` | destructor shape (null check, stores __vt__10AEnSimple2 first, extsh. flag test, then operator delete) and slot 3 of that vtable |
| `800FBF98` | `AEnSimple2_ExecState` | target of the slot-7 thunk in the AEnSimple2 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `800FC024` | `AEnSimple2_EnterState` | target of the slot-8 thunk in the AEnSimple2 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `800FCD74` | `AEnSimple2_EnterStateThunk` | strategy vtable slot 8 of AEnSimple2 is this this-adjusting thunk (subi r3, 0x64) to 800FC024 |
| `800FCD7C` | `AEnSimple2_ExecStateThunk` | strategy vtable slot 7 of AEnSimple2 is this this-adjusting thunk (subi r3, 0x64) to 800FBF98 |
| `800FCEB8` | `AEnAtUpper_ExecState` | vtable slot 7 of AEnAtUpper (AEnAtUpper); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800FCF1C` | `AEnAtUpper_EnterState` | vtable slot 8 of AEnAtUpper (AEnAtUpper); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800FDA64` | `AEnAtUpper_Dtor` | destructor shape (null check, stores __vt__10AEnAtUpper first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800FDDB8` | `AEnAtThrow_Dtor` | destructor shape (null check, stores __vt__10AEnAtThrow first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800FDE84` | `AEnAtThrow_ExecState` | vtable slot 7 of AEnAtThrow (AEnAtThrow); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800FDEE8` | `AEnAtThrow_EnterState` | vtable slot 8 of AEnAtThrow (AEnAtThrow); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800FECEC` | `AEnAtSkull_Dtor` | destructor shape (null check, stores __vt__10AEnAtSkull first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `800FEDB8` | `AEnAtSkull_ExecState` | vtable slot 7 of AEnAtSkull (AEnAtSkull); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800FEE1C` | `AEnAtSkull_EnterState` | vtable slot 8 of AEnAtSkull (AEnAtSkull); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800FF8B0` | `AEnAtCar_ExecState` | vtable slot 7 of AEnAtCar (AEnAtCar); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `800FF914` | `AEnAtCar_EnterState` | vtable slot 8 of AEnAtCar (AEnAtCar); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `800FFED4` | `AEnAtCar_Dtor` | destructor shape (null check, stores __vt__8AEnAtCar first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80100198` | `AEnAtPlane_ExecState` | vtable slot 7 of AEnAtPlane (AEnAtPlane); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801001FC` | `AEnAtPlane_EnterState` | vtable slot 8 of AEnAtPlane (AEnAtPlane); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80100E0C` | `AEnAtPlane_Dtor` | destructor shape (null check, stores __vt__10AEnAtPlane first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80100FEC` | `AEnHustler_Ctor` | constructor called by the factory fn_800EF554: stores __vt__AEnHustler (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, __ct__13EnemyStrategyFv, __ct |
| `801010AC` | `AEnHustler_Dtor` | destructor shape (null check, stores __vt__10AEnHustler first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801011D8` | `AEnHustler_ExecState` | vtable slot 7 of AEnHustler (AEnHustler); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801012CC` | `AEnHustler_EnterState` | vtable slot 8 of AEnHustler (AEnHustler); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8010302C` | `AEnFamily_Ctor` | constructor called by the factory fn_800EF2D4: stores __vt__AEnFamily (the most-derived of the vtables it stores) at this+0x00; base calls fn_80098EDC, Param_Load, GameArc_Get, __ct__13EnemyStrategyFv |
| `80103238` | `AEnFamily_ExecState` | vtable slot 7 of AEnFamily (AEnFamily); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801033D0` | `AEnFamily_EnterState` | vtable slot 8 of AEnFamily (AEnFamily); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801062B4` | `AEnBarbell_ExecState` | vtable slot 7 of AEnBarbell (AEnBarbell); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801063EC` | `AEnBarbell_EnterState` | vtable slot 8 of AEnBarbell (AEnBarbell); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80106B7C` | `AEnDog_Ctor` | constructor called by the factory fn_800EF30C: stores __vt__AEnDog (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, Param_Load, GameArc_Get, __ct__13 |
| `80106C50` | `AEnDog_ExecState` | vtable slot 7 of AEnDog (AEnDog); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80106D18` | `AEnDog_EnterState` | vtable slot 8 of AEnDog (AEnDog); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80108F68` | `AEnDog_Dtor` | destructor shape (null check, stores __vt__6AEnDog first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801098C4` | `AEnSkull_Ctor` | constructor: calls base constructor(s) EnemyTypicalStrategy_Ctor, then stores __vt__AEnSkull as the final vtable at this+0x00 |
| `80109908` | `AEnSkull_ExecState` | vtable slot 7 of AEnSkull (AEnSkull); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801099C0` | `AEnSkull_EnterState` | vtable slot 8 of AEnSkull (AEnSkull); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80109CF8` | `AEnSkull_Dtor` | destructor shape (null check, stores __vt__8AEnSkull first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80109FE8` | `AEnESkull_Ctor` | constructor: calls base constructor(s) fn_801098C4, then stores __vt__AEnESkull as the final vtable at this+0x00 |
| `8010A02C` | `AEnESkull_ExecState` | vtable slot 7 of AEnESkull (AEnESkull); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8010A0B8` | `AEnESkull_EnterState` | vtable slot 8 of AEnESkull (AEnESkull); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8010A530` | `AEnESkull_Dtor` | destructor shape (null check, stores __vt__9AEnESkull first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8010A630` | `AEnEBone_ExecState` | vtable slot 7 of AEnEBone (AEnEBone); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8010A694` | `AEnEBone_EnterState` | vtable slot 8 of AEnEBone (AEnEBone); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8010AB08` | `AEnTwins_Ctor` | constructor called by the factory fn_800EF6A4: stores __vt__AEnTwins (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, AEnAtPlane_Ctor, Param_Load, __ |
| `8010ABF4` | `AEnTwins_ExecState` | vtable slot 7 of AEnTwins (AEnTwins); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8010AC58` | `AEnTwins_EnterState` | vtable slot 8 of AEnTwins (AEnTwins); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8010BED8` | `AEnTwins_Dtor` | destructor shape (null check, stores __vt__8AEnTwins first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8010C44C` | `AEnToy_Ctor` | constructor called by the factory fn_800F0030: stores __vt__AEnToy (the most-derived of the vtables it stores) at this+0x00; base calls EnHeyMask_Ctor, fn_8010C808 |
| `8010C4A0` | `AEnToy_ExecState` | vtable slot 7 of AEnToy (AEnToy); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8010C548` | `AEnToy_EnterState` | vtable slot 8 of AEnToy (AEnToy); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8010C814` | `AEnToy_Dtor` | destructor shape (null check, stores __vt__6AEnToy first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8010C908` | `AEnBuilder_Ctor` | constructor called by the factory fn_800EF264: stores __vt__AEnBuilder (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, __ct__13EnemyStrategyFv, __ct |
| `8010C9C8` | `AEnBuilder_Dtor` | destructor shape (null check, stores __vt__10AEnBuilder first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8010CAC8` | `AEnBuilder_ExecState` | vtable slot 7 of AEnBuilder (AEnBuilder); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8010CC58` | `AEnBuilder_EnterState` | vtable slot 8 of AEnBuilder (AEnBuilder); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8010F15C` | `AEnPoltergeist_Ctor` | constructor called by the factory fn_800F05EC: stores __vt__AEnPoltergeist (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, GameArc_Get, Param_Load |
| `8010F290` | `AEnPoltergeist_ExecState` | vtable slot 7 of AEnPoltergeist (AEnPoltergeist); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8010F370` | `AEnPoltergeist_EnterState` | vtable slot 8 of AEnPoltergeist (AEnPoltergeist); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8010FED8` | `AEnItemBomb_Ctor` | constructor called by the factory fn_800F06CC: stores __vt__AEnItemBomb (the most-derived of the vtables it stores) at this+0x00; base calls GameArc_Get, EnFiniteItem_Ctor, Param_Load |
| `8010FF54` | `AEnItemBomb_Dtor` | destructor shape (null check, stores __vt__11AEnItemBomb first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80110AD0` | `AEnNegativeItemRandom_Dtor` | slot 2 of __vt__21AEnNegativeItemRandom with destructor shape (null check, base vtable stores, extsh. flag test, operator delete) |
| `80110E54` | `AGeSimple1_Ctor` | constructor: calls base constructor(s) fn_80144158, then stores __vt__AGeSimple1 as the final vtable at this+0x00 |
| `80110F04` | `AGeSimple1_ExecState` | vtable slot 7 of AGeSimple1 (AGeSimple1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80110F68` | `AGeSimple1_EnterState` | vtable slot 8 of AGeSimple1 (AGeSimple1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801115DC` | `AGeSimple2_Ctor` | constructor: calls base constructor(s) fn_80144158, then stores __vt__AGeSimple2 as the final vtable at this+0x00 |
| `8011168C` | `AGeSimple2_ExecState` | vtable slot 7 of AGeSimple2 (AGeSimple2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801116F0` | `AGeSimple2_EnterState` | vtable slot 8 of AGeSimple2 (AGeSimple2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80111D10` | `AGeMinigame1_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__AGeMinigame1 as the final vtable at this+0x00 |
| `80111DCC` | `AGeMinigame1_ExecState` | vtable slot 7 of AGeMinigame1 (AGeMinigame1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80111E30` | `AGeMinigame1_EnterState` | vtable slot 8 of AGeMinigame1 (AGeMinigame1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801125B8` | `AGeHideSeek_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__AGeHideSeek as the final vtable at this+0x00 |
| `80112698` | `AGeHideSeek_ExecState` | vtable slot 7 of AGeHideSeek (AGeHideSeek); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801126FC` | `AGeHideSeek_EnterState` | vtable slot 8 of AGeHideSeek (AGeHideSeek); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801252F4` | `SaEnDust_Ctor` | constructor called by the factory fn_800F073C: stores __vt__SaEnDust (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, CharMessage_Init, __ct__22EnemyStrat |
| `801253B0` | `SaEnDust_Dtor` | destructor shape (null check, stores __vt__8SaEnDust first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80125468` | `SaEnDust_ExecState` | vtable slot 7 of SaEnDust (SaEnDust); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801254E4` | `SaEnDust_EnterState` | vtable slot 8 of SaEnDust (SaEnDust); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801259A0` | `SaEnCandle_Ctor` | constructor called by the factory fn_800F0624: stores __vt__SaEnCandle (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, CharMessage_Init, __ct__22EnemyStr |
| `80125A4C` | `SaEnCandle_Dtor` | destructor shape (null check, stores __vt__10SaEnCandle first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80125B04` | `SaEnCandle_ExecState` | vtable slot 7 of SaEnCandle (SaEnCandle); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80125B94` | `SaEnCandle_EnterState` | vtable slot 8 of SaEnCandle (SaEnCandle); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80125DEC` | `SaEnKoopaTelesa_Ctor` | constructor called by the factory fn_800F0544: stores __vt__SaEnKoopaTelesa (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, CharMessage_Init, __ct__22Ene |
| `80125EB4` | `SaEnKoopaTelesa_Dtor` | destructor shape (null check, stores __vt__15SaEnKoopaTelesa first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80125F84` | `SaEnKoopaTelesa_ExecState` | vtable slot 7 of SaEnKoopaTelesa (SaEnKoopaTelesa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80126014` | `SaEnKoopaTelesa_EnterState` | vtable slot 8 of SaEnKoopaTelesa (SaEnKoopaTelesa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8012DB80` | `SaEnDancer2_Ctor` | constructor called by the factory fn_800F0384: stores __vt__SaEnDancer2 (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, CharMessage_Init, __ct__22EnemySt |
| `8012DC34` | `SaEnDancer2_Dtor` | destructor shape (null check, stores __vt__11SaEnDancer2 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8012DCF8` | `SaEnDancer2_ExecState` | vtable slot 7 of SaEnDancer2 (SaEnDancer2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8012DD90` | `SaEnDancer2_EnterState` | vtable slot 8 of SaEnDancer2 (SaEnDancer2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80130C14` | `SaEnTelesa_Ctor` | constructor called by the factory fn_800EFEE0: stores __vt__SaEnTelesa (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, CharMessage_Init, __ct__22EnemyStr |
| `80130CEC` | `SaEnTelesa_Dtor` | destructor shape (null check, stores __vt__10SaEnTelesa first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80130DE8` | `SaEnTelesa_ExecState` | vtable slot 7 of SaEnTelesa (SaEnTelesa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80130EE0` | `SaEnTelesa_EnterState` | vtable slot 8 of SaEnTelesa (SaEnTelesa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80135500` | `LeafManager_Dtor` | destructor shape: null check, stores __vt__11LeafManager first, extsh. flag test, then operator delete |
| `8013642C` | `SaEnRat3_Ctor` | constructor called by the factory fn_800EFE9C: stores __vt__SaEnRat3 (the most-derived of the vtables it stores) at this+0x00; base calls SaEnRatBase_Ctor |
| `801364EC` | `SaEnRat3_ExecState` | target of the slot-7 thunk in the SaEnRat3 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `801365DC` | `SaEnRat3_EnterState` | target of the slot-8 thunk in the SaEnRat3 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `801370C4` | `SaEnRat3_EnterStateThunk` | strategy vtable slot 8 of SaEnRat3 is this this-adjusting thunk (subi r3, 0x64) to 801365DC |
| `801370CC` | `SaEnRat3_ExecStateThunk` | strategy vtable slot 7 of SaEnRat3 is this this-adjusting thunk (subi r3, 0x64) to 801364EC |
| `801370D4` | `SaEnRat3_DtorThunk` | this-adjusting thunk (subi r3, 0x64) branching to __dt__8SaEnRat3Fv, found in a secondary vtable |
| `801370DC` | `SaEnBossTelesa_Ctor` | constructor called by the factory fn_800EFDBC: stores __vt__SaEnBossTelesa (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, CharMessage_Init, __ct__22Enem |
| `8013722C` | `SaEnBossTelesa_Dtor` | destructor shape (null check, stores __vt__14SaEnBossTelesa first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80137310` | `SaEnBossTelesa_ExecState` | vtable slot 7 of SaEnBossTelesa (SaEnBossTelesa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801374E0` | `SaEnBossTelesa_EnterState` | vtable slot 8 of SaEnBossTelesa (SaEnBossTelesa); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8013A6A0` | `SaEnBossMiniTelesa_Ctor` | constructor called by the factory fn_800EFC98: stores __vt__SaEnBossMiniTelesa (the most-derived of the vtables it stores) at this+0x00; base calls __ct__22EnemyStrategyDecoratorFv, __ct__19EnStrategy |
| `8013A858` | `SaEnBossMiniTelesa_ExecState` | target of the slot-7 thunk in the SaEnBossMiniTelesa vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `8013A924` | `SaEnBossMiniTelesa_EnterState` | target of the slot-8 thunk in the SaEnBossMiniTelesa vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `8013D7B4` | `SaEnBossMiniTelesa_EnterStateThunk` | strategy vtable slot 8 of SaEnBossMiniTelesa is this this-adjusting thunk (subi r3, 0x64) to 8013A924 |
| `8013D7BC` | `SaEnBossMiniTelesa_ExecStateThunk` | strategy vtable slot 7 of SaEnBossMiniTelesa is this this-adjusting thunk (subi r3, 0x64) to 8013A858 |
| `8013D7D4` | `SaEnBossMiniTelesa_DtorThunk` | this-adjusting thunk (subi r3, 0x64) branching to __dt__18SaEnBossMiniTelesaFv, found in a secondary vtable |
| `8014169C` | `SaEnDancer_Ctor` | constructor called by the factory fn_800EFB48: stores __vt__SaEnDancer (the most-derived of the vtables it stores) at this+0x00; base calls CharMessage_Init, fn_8014D0BC |
| `80141794` | `SaEnDancer_ExecState` | vtable slot 7 of SaEnDancer (SaEnDancer); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80141834` | `SaEnDancer_EnterState` | vtable slot 8 of SaEnDancer (SaEnDancer); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80142F80` | `SaEnDancer_DtorThunk` | this-adjusting thunk (subi r3, 0x2e0) branching to __dt__10SaEnDancerFv, found in a secondary vtable |
| `80144158` | `SaEnGenUtility_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__SaEnGenUtility as the final vtable at this+0x00 |
| `801458B0` | `SaEnSituji_Ctor` | constructor called by the factory fn_800EF97C: stores __vt__SaEnSituji (the most-derived of the vtables it stores) at this+0x00; base calls CharMessage_Init, fn_8014D0BC |
| `801459EC` | `SaEnSituji_ExecState` | vtable slot 7 of SaEnSituji (SaEnSituji); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80145A98` | `SaEnSituji_EnterState` | vtable slot 8 of SaEnSituji (SaEnSituji); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801474F8` | `SaEnSituji_DtorThunk` | this-adjusting thunk (subi r3, 0x2e0) branching to __dt__10SaEnSitujiFv, found in a secondary vtable |
| `80148584` | `SaEnCook_Ctor` | constructor called by the factory fn_800EEF00: stores __vt__SaEnCook (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, __ct__13EnemyStrategyFv, __ct__ |
| `8014872C` | `SaEnCook_Dtor` | destructor shape (null check, stores __vt__8SaEnCook first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8014891C` | `SaEnCook_ExecState` | vtable slot 7 of SaEnCook (SaEnCook); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80148980` | `SaEnCook_EnterState` | vtable slot 8 of SaEnCook (SaEnCook); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80149C28` | `SaEnEater_Ctor` | constructor called by the factory fn_800EF82C: stores __vt__SaEnEater (the most-derived of the vtables it stores) at this+0x00; base calls __ct__13EnemyStrategyFv, fn_8014758C, fn_80098EDC |
| `80149D84` | `SaEnEater_ExecState` | vtable slot 7 of SaEnEater (SaEnEater); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80149E00` | `SaEnEater_EnterState` | vtable slot 8 of SaEnEater (SaEnEater); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8014BA3C` | `SaEnFood_Ctor` | constructor called by the factory fn_800EF66C: stores __vt__SaEnFood (the most-derived of the vtables it stores) at this+0x00; base calls __ct__19EnStrategyContainerFv, CharMessage_Init, __ct__22EnemyStrat |
| `8014BAF8` | `SaEnFood_Dtor` | destructor shape (null check, stores __vt__8SaEnFood first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8014BBCC` | `SaEnFood_ExecState` | vtable slot 7 of SaEnFood (SaEnFood); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8014BC58` | `SaEnFood_EnterState` | vtable slot 8 of SaEnFood (SaEnFood); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8014C6E4` | `SaEnBatBase_Dtor` | destructor shape (null check, stores __vt__11SaEnBatBase first, extsh. flag test, then operator delete) and slot 3 of that vtable |
| `8014C784` | `SaEnBatBase_ExecState` | target of the slot-7 thunk in the SaEnBatBase vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `8014C800` | `SaEnBatBase_EnterState` | target of the slot-8 thunk in the SaEnBatBase vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `8014D0A4` | `SaEnBatBase_EnterStateThunk` | strategy vtable slot 8 of SaEnBatBase is this this-adjusting thunk (subi r3, 0x64) to 8014C800 |
| `8014D0AC` | `SaEnBatBase_ExecStateThunk` | strategy vtable slot 7 of SaEnBatBase is this this-adjusting thunk (subi r3, 0x64) to 8014C784 |
| `8014D0BC` | `SaEnKeito1_Ctor` | constructor called by the factory fn_800EF5C4: stores __vt__SaEnKeito1 (the most-derived of the vtables it stores) at this+0x00; base calls fn_80148584, SaEnZakoUtility_Ctor |
| `8014D1A8` | `SaEnKeito1_ExecState` | vtable slot 7 of SaEnKeito1 (SaEnKeito1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8014D234` | `SaEnKeito1_EnterState` | vtable slot 8 of SaEnKeito1 (SaEnKeito1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8014E0D8` | `SaEnKeito1_DtorThunk` | this-adjusting thunk (subi r3, 0x2e0) branching to __dt__10SaEnKeito1Fv, found in a secondary vtable |
| `8014E0E0` | `SaEnWaiter_Ctor` | constructor called by the factory fn_800EF58C: stores __vt__SaEnWaiter (the most-derived of the vtables it stores) at this+0x00; base calls CharMessage_Init, fn_8014D0BC |
| `8014E1C4` | `SaEnWaiter_ExecState` | vtable slot 7 of SaEnWaiter (SaEnWaiter); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8014E250` | `SaEnWaiter_EnterState` | vtable slot 8 of SaEnWaiter (SaEnWaiter); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8014F63C` | `SaEnWaiter_DtorThunk` | this-adjusting thunk (subi r3, 0x2e0) branching to __dt__10SaEnWaiterFv, found in a secondary vtable |
| `8014F6D0` | `SaEnTelephone_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__SaEnTelephone as the final vtable at this+0x00 |
| `8014F780` | `SaEnTelephone_ExecState` | vtable slot 7 of SaEnTelephone (SaEnTelephone); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8014F828` | `SaEnTelephone_EnterState` | vtable slot 8 of SaEnTelephone (SaEnTelephone); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8014FEFC` | `SaEnCheckTime_ExecState` | vtable slot 7 of SaEnCheckTime (SaEnCheckTime); EnemyStrategy slot 7 (per-frame execute, called by EnemyStrategy_Update) |
| `8015011C` | `BillManager_Dtor` | destructor shape: null check, stores __vt__11BillManager first, extsh. flag test, then operator delete |
| `80151FB4` | `Bill3Manager_Dtor` | destructor shape: null check, stores __vt__12Bill3Manager first, extsh. flag test, then operator delete |
| `80152028` | `Bill2Manager_Dtor` | destructor shape: null check, stores __vt__12Bill2Manager first, extsh. flag test, then operator delete |
| `80152874` | `SaEnRatBase_Dtor` | destructor shape (null check, stores __vt__11SaEnRatBase first, extsh. flag test, then operator delete) and slot 3 of that vtable |
| `80152914` | `SaEnRatBase_ExecState` | target of the slot-7 thunk in the SaEnRatBase vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `801529A0` | `SaEnRatBase_EnterState` | target of the slot-8 thunk in the SaEnRatBase vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `80153114` | `SaEnRatBase_EnterStateThunk` | strategy vtable slot 8 of SaEnRatBase is this this-adjusting thunk (subi r3, 0x64) to 801529A0 |
| `8015311C` | `SaEnRatBase_ExecStateThunk` | strategy vtable slot 7 of SaEnRatBase is this this-adjusting thunk (subi r3, 0x64) to 80152914 |
| `8015312C` | `TelesaGenerator_Ctor` | constructor: calls base constructor(s) fn_80144158, then stores __vt__TelesaGenerator as the final vtable at this+0x00 |
| `801531DC` | `TelesaGenerator_ExecState` | vtable slot 7 of TelesaGenerator (TelesaGenerator); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80153240` | `TelesaGenerator_EnterState` | vtable slot 8 of TelesaGenerator (TelesaGenerator); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80153774` | `SaEnTakara1_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__SaEnTakara1 as the final vtable at this+0x00 |
| `8015387C` | `SaEnTakara1_ExecState` | vtable slot 7 of SaEnTakara1 (SaEnTakara1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8015393C` | `SaEnTakara1_EnterState` | vtable slot 8 of SaEnTakara1 (SaEnTakara1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80155854` | `SaEnTelesa2_Ctor` | constructor called by the factory fn_800EF344: stores __vt__SaEnTelesa2 (the most-derived of the vtables it stores) at this+0x00; base calls AEnZakoBase_Ctor |
| `801558A8` | `SaEnTelesa2_Dtor` | destructor shape (null check, stores __vt__11SaEnTelesa2 first, extsh. flag test, then operator delete) and slot 3 of that vtable |
| `80155948` | `SaEnTelesa2_ExecState` | target of the slot-7 thunk in the SaEnTelesa2 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `801559C4` | `SaEnTelesa2_EnterState` | target of the slot-8 thunk in the SaEnTelesa2 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `80156B2C` | `SaEnTelesa2_EnterStateThunk` | strategy vtable slot 8 of SaEnTelesa2 is this this-adjusting thunk (subi r3, 0x64) to 801559C4 |
| `80156B34` | `SaEnTelesa2_ExecStateThunk` | strategy vtable slot 7 of SaEnTelesa2 is this this-adjusting thunk (subi r3, 0x64) to 80155948 |
| `80156B44` | `CoinManager_Dtor` | destructor shape: null check, stores __vt__11CoinManager first, extsh. flag test, then operator delete |
| `80158D1C` | `SaEnRat_Ctor` | constructor called by the factory fn_800EEF38: stores __vt__SaEnRat (the most-derived of the vtables it stores) at this+0x00; base calls SaEnRatBase_Ctor |
| `80158DDC` | `SaEnRat_ExecState` | target of the slot-7 thunk in the SaEnRat vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `80158E58` | `SaEnRat_EnterState` | target of the slot-8 thunk in the SaEnRat vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `801593D4` | `SaEnRat_EnterStateThunk` | strategy vtable slot 8 of SaEnRat is this this-adjusting thunk (subi r3, 0x64) to 80158E58 |
| `801593DC` | `SaEnRat_ExecStateThunk` | strategy vtable slot 7 of SaEnRat is this this-adjusting thunk (subi r3, 0x64) to 80158DDC |
| `801593E4` | `SaEnRat_DtorThunk` | this-adjusting thunk (subi r3, 0x64) branching to __dt__7SaEnRatFv, found in a secondary vtable |
| `801593EC` | `SaEnRat2_Ctor` | constructor called by the factory fn_800EF080: stores __vt__SaEnRat2 (the most-derived of the vtables it stores) at this+0x00; base calls SaEnRatBase_Ctor |
| `801594C4` | `SaEnRat2_ExecState` | target of the slot-7 thunk in the SaEnRat2 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `80159540` | `SaEnRat2_EnterState` | target of the slot-8 thunk in the SaEnRat2 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `80159C8C` | `SaEnRat2_EnterStateThunk` | strategy vtable slot 8 of SaEnRat2 is this this-adjusting thunk (subi r3, 0x64) to 80159540 |
| `80159C94` | `SaEnRat2_ExecStateThunk` | strategy vtable slot 7 of SaEnRat2 is this this-adjusting thunk (subi r3, 0x64) to 801594C4 |
| `80159C9C` | `SaEnRat2_DtorThunk` | this-adjusting thunk (subi r3, 0x64) branching to __dt__8SaEnRat2Fv, found in a secondary vtable |
| `8015A88C` | `SaEnBat_Ctor` | constructor called by the factory fn_800EF134: stores __vt__SaEnBat (the most-derived of the vtables it stores) at this+0x00; base calls SaEnBatBase_Ctor |
| `8015A94C` | `SaEnBat_ExecState` | target of the slot-7 thunk in the SaEnBat vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `8015A9D8` | `SaEnBat_EnterState` | target of the slot-8 thunk in the SaEnBat vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `8015AF00` | `SaEnBat_EnterStateThunk` | strategy vtable slot 8 of SaEnBat is this this-adjusting thunk (subi r3, 0x64) to 8015A9D8 |
| `8015AF08` | `SaEnBat_ExecStateThunk` | strategy vtable slot 7 of SaEnBat is this this-adjusting thunk (subi r3, 0x64) to 8015A94C |
| `8015AF10` | `SaEnBat_DtorThunk` | this-adjusting thunk (subi r3, 0x64) branching to __dt__7SaEnBatFv, found in a secondary vtable |
| `8015AF18` | `SaEnBat2_Ctor` | constructor called by the factory fn_800EF178: stores __vt__SaEnBat2 (the most-derived of the vtables it stores) at this+0x00; base calls SaEnBatBase_Ctor |
| `8015AFF0` | `SaEnBat2_ExecState` | target of the slot-7 thunk in the SaEnBat2 vtable (EnemyStrategy slot 7: per-frame state execute, called by EnemyStrategy_Update) |
| `8015B07C` | `SaEnBat2_EnterState` | target of the slot-8 thunk in the SaEnBat2 vtable (EnemyStrategy slot 8: state entry, called on a state change) |
| `8015B848` | `SaEnBat2_EnterStateThunk` | strategy vtable slot 8 of SaEnBat2 is this this-adjusting thunk (subi r3, 0x64) to 8015B07C |
| `8015B850` | `SaEnBat2_ExecStateThunk` | strategy vtable slot 7 of SaEnBat2 is this this-adjusting thunk (subi r3, 0x64) to 8015AFF0 |
| `8015B858` | `SaEnBat2_DtorThunk` | this-adjusting thunk (subi r3, 0x64) branching to __dt__8SaEnBat2Fv, found in a secondary vtable |
| `8015B860` | `BatGenerator1_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__BatGenerator1 as the final vtable at this+0x00 |
| `8015B900` | `BatGenerator1_ExecState` | vtable slot 7 of BatGenerator1 (BatGenerator1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8015B964` | `BatGenerator1_EnterState` | vtable slot 8 of BatGenerator1 (BatGenerator1); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8015BE78` | `BatGenerator2_Ctor` | constructor: calls base constructor(s) fn_8015B860, then stores __vt__BatGenerator2 as the final vtable at this+0x00 |
| `8015BF18` | `BatGenerator2_ExecState` | vtable slot 7 of BatGenerator2 (BatGenerator2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8015BFA4` | `BatGenerator2_EnterState` | vtable slot 8 of BatGenerator2 (BatGenerator2); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8015C438` | `SaEnAtBodyPress_Dtor` | destructor shape (null check, stores __vt__15SaEnAtBodyPress first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8015C4BC` | `SaEnAtBodyPress_ExecState` | vtable slot 7 of SaEnAtBodyPress (SaEnAtBodyPress); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8015C520` | `SaEnAtBodyPress_EnterState` | vtable slot 8 of SaEnAtBodyPress (SaEnAtBodyPress); looks up the current state (+0x0E) in its 0x1C-stride state table and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80160F80` | `LPSDrawOrm_Dtor` | destructor shape (null check, stores __vt__10LPSDrawOrm first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80160FDC` | `LPSDrawBbm_Dtor` | destructor shape (null check, stores __vt__10LPSDrawBbm first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80162FEC` | `PEQuadruple_Dtor` | destructor shape (null check, stores __vt__11PEQuadruple first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80163078` | `PETriple_Dtor` | destructor shape (null check, stores __vt__8PETriple first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80163100` | `PEDouble_Dtor` | destructor shape (null check, stores __vt__8PEDouble first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801631E8` | `MdlImpulseWave_Dtor` | destructor shape (null check, stores __vt__14MdlImpulseWave first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8016A908` | `PETraceKoopaFire_Dtor` | destructor shape: null check, stores __vt__16PETraceKoopaFire first, extsh. flag test, then operator delete |
| `8016A95C` | `PEGetCoin_Dtor` | destructor shape: null check, stores __vt__9PEGetCoin first, extsh. flag test, then operator delete |
| `8016A9A8` | `PEWashing_Dtor` | destructor shape: null check, stores __vt__9PEWashing first, extsh. flag test, then operator delete |
| `8016A9F4` | `PEFoodResponse_Dtor` | destructor shape: null check, stores __vt__14PEFoodResponse first, extsh. flag test, then operator delete |
| `8016AA40` | `PEVacuum_Dtor` | destructor shape: null check, stores __vt__8PEVacuum first, extsh. flag test, then operator delete |
| `8016EC88` | `PEBurstVacuum_Dtor` | destructor shape (null check, stores __vt__13PEBurstVacuum first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801722A0` | `MdlIcicle_Dtor` | destructor shape (null check, stores __vt__9MdlIcicle first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017230C` | `MdlDataIceBarrier_Dtor` | destructor shape (null check, stores __vt__17MdlDataIceBarrier first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801723A8` | `MdlIceBarrier_Dtor` | destructor shape (null check, stores __vt__13MdlIceBarrier first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172414` | `MdlDataIcicles_Dtor` | destructor shape (null check, stores __vt__14MdlDataIcicles first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172470` | `MdlDataFreezing_Dtor` | destructor shape (null check, stores __vt__15MdlDataFreezing first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017250C` | `MdlFreezing_Dtor` | destructor shape (null check, stores __vt__11MdlFreezing first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801725BC` | `MdlEffectBase_Dtor` | destructor shape (null check, stores __vt__13MdlEffectBase first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172734` | `MdlDataRiver_Dtor` | destructor shape (null check, stores __vt__12MdlDataRiver first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801727D0` | `MdlRiver_Dtor` | destructor shape (null check, stores __vt__8MdlRiver first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017283C` | `MdlDataCascade_Dtor` | destructor shape (null check, stores __vt__14MdlDataCascade first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801728D8` | `MdlCascade_Dtor` | destructor shape (null check, stores __vt__10MdlCascade first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172A08` | `MdlDataCosmosBridge_Dtor` | destructor shape (null check, stores __vt__19MdlDataCosmosBridge first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172AA4` | `MdlCosmosBridge_Dtor` | destructor shape (null check, stores __vt__15MdlCosmosBridge first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172B10` | `MdlDataCrystal_Dtor` | destructor shape (null check, stores __vt__14MdlDataCrystal first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172BAC` | `MdlCrystal_Dtor` | destructor shape (null check, stores __vt__10MdlCrystal first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172C18` | `MdlDataKekkai_Dtor` | destructor shape (null check, stores __vt__13MdlDataKekkai first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172CB4` | `MdlKekkai_Dtor` | destructor shape (null check, stores __vt__9MdlKekkai first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172E1C` | `MdlDataCobweb_Dtor` | destructor shape (null check, stores __vt__13MdlDataCobweb first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80172EB8` | `MdlDataPeObakeP_Dtor` | destructor shape: null check, stores __vt__15MdlDataPeObakeP first, extsh. flag test, then operator delete |
| `80173DB0` | `MdlGeneral_Dtor` | destructor shape (null check, stores __vt__10MdlGeneral first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80173E44` | `MdlDataGeneral_Dtor` | destructor shape (null check, stores __vt__14MdlDataGeneral first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80174694` | `MdlPeObakeP_Dtor` | destructor shape (null check, stores __vt__11MdlPeObakeP first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80175A40` | `MdlCobweb_Dtor` | destructor shape (null check, stores __vt__9MdlCobweb first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017A638` | `ElemObake_Dtor` | destructor shape (null check, stores __vt__9ElemObake first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017B8C8` | `ElemBullet_Dtor` | destructor shape (null check, stores __vt__10ElemBullet first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017D678` | `khGenElFire_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__khGenElFire as the final vtable at this+0x00 |
| `8017D6D4` | `khGenElFire_Dtor` | destructor shape (null check, stores __vt__11khGenElFire first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017E520` | `khEnElFire_Dtor` | destructor shape (null check, stores __vt__10khEnElFire first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017E90C` | `khGenElIce_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__khGenElIce as the final vtable at this+0x00 |
| `8017E95C` | `khGenElIce_Dtor` | destructor shape (null check, stores __vt__10khGenElIce first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017EF84` | `khEnElIce_Dtor` | destructor shape (null check, stores __vt__9khEnElIce first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017F370` | `khGenElWater_Dtor` | destructor shape (null check, stores __vt__12khGenElWater first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017FAF4` | `khEnElWater_Dtor` | destructor shape (null check, stores __vt__11khEnElWater first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8017FC98` | `khEnElDoorBase_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__khEnElDoorBase as the final vtable at this+0x00 |
| `8017FD48` | `khEnElDoorBase_Dtor` | destructor shape (null check, stores __vt__14khEnElDoorBase first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801805E8` | `khEnKekkai_Ctor` | constructor: calls base constructor(s) __ct__19EnStrategyContainerFv, __ct__22EnemyStrategyDecoratorFv, then stores __vt__khEnKekkai as the final vtable at this+0x00 |
| `8018068C` | `khEnKekkai_Dtor` | destructor shape (null check, stores __vt__10khEnKekkai first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80181218` | `khEnStar_Dtor` | destructor shape (null check, stores __vt__8khEnStar first, extsh. flag test, then operator delete) and slot 3 of that vtable |
| `80181ED4` | `khGenStar_Ctor` | constructor: calls base constructor(s) __ct__13EnemyStrategyFv, then stores __vt__khGenStar as the final vtable at this+0x00 |
| `80182DB4` | `khEnDemoTelesa_Dtor` | destructor shape (null check, stores __vt__14khEnDemoTelesa first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `80184034` | `khEnDemoTelesaBig_Dtor` | destructor shape (null check, stores __vt__17khEnDemoTelesaBig first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `8018503C` | `khEnDemoTelesa2_Dtor` | destructor shape (null check, stores __vt__15khEnDemoTelesa2 first, extsh. flag test, then operator delete) and slot 2 of that vtable |
| `801850F4` | `khEnGoldRat_Ctor` | constructor called by the factory fn_800EFB04: stores __vt__khEnGoldRat (the most-derived of the vtables it stores) at this+0x00; base calls Sound_PlaySeNoPos, fn_8013642C |

</details>

### JSystem and JAudio functions, by behaviour

Descriptive names (ours) for the JSystem libraries (J2D, J3D, JKR, JSU, JUT)
and the JAudio code in `0x8019C000`-`0x801D9F7C`. The class part comes from the
RTTI class name of the vtable a function sits in or stores; where there is no
RTTI (the ARAM DMA pieces, JAudio, a rectangle type in JUT) the prefix is our own.
The method part describes what the code does, from its strings, SDK calls,
chunk magics (`JNT1`, `MAT3`, `SCRN`, `INF1`, ...) and data access.

Virtual-slot names were only kept when the code behind the slot was read. A
batch of material-block slot names (Tev/Color/TexGen/Ind/PE blocks) was
rejected because its slot-to-method table did not come from this binary.

849 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `8019C0C0` | `AudioMix_MonoWide` | mixes the DSP output buffer into the DAC buffer in mono-wide mode (profiler label 'MONO(W)-MIX') |
| `8019C1A0` | `AudioMix_DspMix` | mixes the DSP output buffer into the DAC buffer (profiler labels 'DSPMIX'/'MIXING') |
| `8019C360` | `AudioDac_MixNextBuffer` | selects the next DAC buffer, runs the mix function for the output mode and DCStoreRange |
| `8019C500` | `AudioDac_Update` | starts the next AI DMA (AIInitDMA) with the mixed buffer and updates the DVD stream |
| `8019CA80` | `AudioDsp_OnFrameDone` | sends a message to the audio thread queue, or syncs the DSP mailbox when the thread is not running |
| `8019CAE0` | `AudioDac_DmaCallback` | AI DMA callback registered by AudioThread_Main (label 'UPDATE-DAC'); sends a message to the audio thread |
| `8019CB60` | `AudioDsp_InterruptHandler` | DSP interrupt handler: acknowledges the DSP interrupt bit at 0xCC00500A and calls AudioDsp_OnFrameDone in a clean context |
| `8019CBE0` | `AudioDsp_InstallInterruptHandler` | __OSSetInterruptHandler(7, AudioDsp_InterruptHandler) with interrupts disabled |
| `8019CC40` | `AudioThread_Main` | audio thread: initialises mixer, DSP (boot), AI sample rate and DMA callback, then loops on DAC/DSP messages |
| `8019CDC0` | `AudioThread_Create` | computes priorities from the current thread, sets up heaps and ARAM, creates and resumes the audio and DVD loader threads |
| `8019CEC0` | `AudioStream_Update` | streams "/stream00.adp" through DVD/AI streaming (DVDPrepareStreamAsync, AISetStreamPlayState/volume) |
| `8019D260` | `AudioDsp_RunFrame` | per-frame DSP update (label 'DSP-MAIN'): flushes channel data and sends the DSP commands |
| `8019D4C0` | `AudioDsp_SfrUpdate` | sound-frame update (label 'SFR-UPDATE'): syncs the DSP, updates channels and invalidates the DSP buffers |
| `8019DAA0` | `AudioDvd_ReadPrio` | DVDReadPrio that sleeps while loading is paused and retries on error |
| `8019DB40` | `AudioDvd_MakePath` | prefixes the audio root directory to a path (strcpy/strcat) |
| `8019DBC0` | `AudioDvd_SendCommand` | copies a command into the loader ring buffer and sends it to the loader message queue |
| `8019DCA0` | `AudioDvd_InitQueue` | OSInitMessageQueue for the audio DVD loader |
| `8019DCE0` | `AudioDvd_ThreadMain` | DVD loader thread: receives commands and runs their callbacks |
| `8019DE80` | `AudioDvd_LoadToRamCmd` | loader command: DVDOpen, reads the whole file into RAM, DCInvalidateRange |
| `8019DF40` | `AudioDvd_LoadToRamAsync` | builds the path and queues AudioDvd_LoadToRamCmd |
| `8019E0C0` | `AudioDvd_LoadToAramCmd` | loader command: DVDOpen and reads the file in chunks, posting each to ARAM with ARQPostRequest |
| `8019E2E0` | `AudioDvd_LoadToAramAsync` | builds the path and queues AudioDvd_LoadToAramCmd |
| `8019E380` | `AudioDvd_GetFileSize` | builds the path, DVDOpen and returns the file length |
| `8019E480` | `AudioDvd_QueueCallback` | queues a loader command that only calls a user callback |
| `8019E4C0` | `AudioDvd_GetFileSizeRaw` | DVDOpen of an unprefixed path and returns the file length |
| `8019E540` | `AudioDvd_ReadFileSync` | DVDOpen and DVDReadPrio of a whole unprefixed file into a buffer |
| `8019E600` | `AudioDvd_Pause` | sets the loader pause flag (0x804D93B8) |
| `8019E620` | `AudioDvd_Resume` | clears the pause flag and OSWakeupThread for the sleeping loader |
| `8019E740` | `AudioDsp_Boot` | builds the DSP task descriptor for the audio microcode (0x17E0 bytes), boots it and sends the start mail |
| `8019E7C0` | `AudioDsp_UploadMicrocode` | mailbox handshake that transfers the microcode and task parameters to the DSP |
| `8019EA60` | `AudioDsp_Init` | boots the DSP via the mailbox; panics "DSPInit(): MXIC Boot failed." (mxic.c) |
| `8019EB00` | `AudioDsp_SendMailBlock` | sends n words with DSPSendMailToDSP when both mailboxes are idle, -1 if busy |
| `8019EBA0` | `AudioDsp_SyncMail` | sends a 0 mail and consumes a pending reply |
| `8019EC00` | `AudioDsp_WaitAck` | spins on DSPReadMailFromDSP until the acknowledge word 0x88881357 |
| `8019EC40` | `AudioDsp_SendCmd81` | sends command 0x8100xxxx with four parameter words and waits for the ack |
| `8019ECE0` | `AudioDsp_SendCmd82` | sends command 0x82xx0000\|volume with two parameter words and waits for the ack |
| `8019ED40` | `AudioDsp_SendCmd80` | sends command 0x80000000 and waits for the ack |
| `8019ED80` | `AudioDsp_SendCmd8B` | sends command 0x8B000008 with one parameter and waits for the ack |
| `8019EDC0` | `AudioDsp_FlushPendingCmd8B` | sends a pending 0x8B command and calls its completion callback |
| `8019EF40` | `DspCardUnlock_ExiTransfer` | EXISelect/EXIImmEx/EXIDeselect transfer for the card unlock sequence; asserts the channel (dsp_cardunlock.c) |
| `8019F1C0` | `DspCardUnlock_Start` | builds the DSP card-unlock task with random values and starts it; called from the CARD mount code |
| `8019F480` | `DspCardUnlock_DspDone` | DSP completion callback of the card unlock: EXI transfer, EXIUnlock and continues the mount (dsp_cardunlock.c) |
| `801A35E0` | `AudioRand_Next` | byte-state pseudo-random generator mixing the state at 0x804D7930/0x804D7934 |
| `801A37A0` | `AudioRand_NextPositive` | AudioRand_Next with the sign bit cleared; used by game sound code |
| `801A37E0` | `AudioRand_NextFloat` | AudioRand_Next converted to a signed float in [-1,1] |
| `801A3940` | `AudioBank_SetDirectory` | strcpy of the bank directory name (default '/Banks/') |
| `801A3980` | `AudioBank_LoadWaveBank` | builds a '/Banks/' path and loads a wave bank to RAM or ARAM |
| `801A3B60` | `AudioMath_InitSinTable` | fills a 257-entry float table (0x804588A0) with sin over a quarter period |
| `801A3C00` | `AudioMath_SinLookup` | scales the argument to an index into the sine table and returns the entry |
| `801A3EC0` | `AudioSeqData_GetPagedPtr` | maps a page id and offset through the page table at 0x80458CA8 to a pointer (0 if not resident) |
| `801A3F20` | `AudioSeqData_ReadPagedByte` | byte at a paged address, 0 if not resident |
| `801A4040` | `AudioCallbackList_Register` | AudioCallbackList_Append on the list at 0x804D9420 |
| `801A4080` | `AudioCallbackNode_Init` | stores the callback and argument and clears the list link |
| `801A40A0` | `AudioCallbackList_Append` | appends a node to a callback list with interrupts disabled; fails if the node is already linked |
| `801A4B40` | `AudioSeqTrack_GetDataPtr` | pointer into the track's sequence data (direct or paged by mode +0x3D) |
| `801A4BA0` | `AudioSeqTrack_ReadByteAt` | sequence byte at an offset (direct or paged) |
| `801A4C00` | `AudioSeqTrack_ReadU16At` | big-endian u16 at an offset via AudioSeqTrack_ReadByteAt |
| `801A4C60` | `AudioSeqTrack_ReadU24At` | big-endian 24-bit value at an offset |
| `801A4CE0` | `AudioSeqTrack_ReadU32At` | big-endian u32 at an offset via two u16 reads |
| `801A4D40` | `AudioSeqTrack_ReadByte` | reads the next sequence byte and advances the cursor (+4) |
| `801A4DC0` | `AudioSeqTrack_ReadU16` | reads the next big-endian u16 |
| `801A4E20` | `AudioSeqTrack_ReadU24` | reads the next big-endian 24-bit value |
| `801A6240` | `AudioSeqTrack_ReadRegister32` | combines registers 5 and 4 into a 32-bit value |
| `801A62A0` | `AudioSeqTrack_ReadRegister` | track register read: 0x28-0x2B from +0x1E8 table, 0x23 as 32-bit pair, others via the register switch |
| `801A6360` | `AudioSeqTrack_ReadRegOrPort` | register (<0x40) or port value (+0x1EE table) |
| `801A76A0` | `AudioSeq_CmdC1` | handler for sequence opcode 0xC1 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A76E0` | `AudioSeq_CmdC2` | handler for sequence opcode 0xC2 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7740` | `AudioSeq_CmdC3` | handler for sequence opcode 0xC3 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7780` | `AudioSeq_CmdC4` | handler for sequence opcode 0xC4 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7880` | `AudioSeq_CmdC5` | handler for sequence opcode 0xC5 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A78C0` | `AudioSeq_CmdC6` | handler for sequence opcode 0xC6 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7920` | `AudioSeq_CmdC7` | handler for sequence opcode 0xC7 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7940` | `AudioSeq_CmdC8` | handler for sequence opcode 0xC8 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7960` | `AudioSeq_CmdC9` | handler for sequence opcode 0xC9 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A79C0` | `AudioSeq_CmdCA` | handler for sequence opcode 0xCA in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7A40` | `AudioSeq_CmdCB` | handler for sequence opcode 0xCB in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7AA0` | `AudioSeq_CmdCC` | handler for sequence opcode 0xCC in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7AE0` | `AudioSeq_CmdCD` | handler for sequence opcode 0xCD in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7B40` | `AudioSeq_CmdCE` | handler for sequence opcode 0xCE in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7BA0` | `AudioSeq_CmdCF` | handler for sequence opcode 0xCF in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7BE0` | `AudioSeq_CmdD0` | handler for sequence opcode 0xD0 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7C20` | `AudioSeq_CmdD1` | handler for sequence opcode 0xD1 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7C60` | `AudioSeq_CmdD2` | handler for sequence opcode 0xD2 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7CC0` | `AudioSeq_CmdD4` | handler for sequence opcode 0xD4 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7D00` | `AudioSeq_CmdD5` | handler for sequence opcode 0xD5 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7D20` | `AudioSeq_CmdD6` | handler for sequence opcode 0xD6 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7D60` | `AudioSeq_CmdD7` | handler for sequence opcode 0xD7 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7DA0` | `AudioSeq_CmdD8` | handler for sequence opcode 0xD8 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7E20` | `AudioSeq_CmdD9` | handler for sequence opcode 0xD9 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7E80` | `AudioSeq_CmdDA` | handler for sequence opcode 0xDA in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7F00` | `AudioSeq_CmdDB` | handler for sequence opcode 0xDB in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7F40` | `AudioSeq_CmdDC` | handler for sequence opcode 0xDC in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7F80` | `AudioSeq_CmdDD` | handler for sequence opcode 0xDD in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7FC0` | `AudioSeq_CmdDE` | handler for sequence opcode 0xDE in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A7FE0` | `AudioSeq_CmdDF` | handler for sequence opcode 0xDF in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8040` | `AudioSeq_CmdE0` | handler for sequence opcode 0xE0 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8080` | `AudioSeq_CmdE1` | handler for sequence opcode 0xE1 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A80A0` | `AudioSeq_CmdE2` | handler for sequence opcode 0xE2 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A80C0` | `AudioSeq_CmdE3` | handler for sequence opcode 0xE3 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8100` | `AudioSeq_CmdE4` | handler for sequence opcode 0xE4 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8140` | `AudioSeq_CmdE5` | handler for sequence opcode 0xE5 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8180` | `AudioSeq_CmdE6` | handler for sequence opcode 0xE6 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A81C0` | `AudioSeq_CmdE7` | handler for sequence opcode 0xE7 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8220` | `AudioSeq_CmdE8` | handler for sequence opcode 0xE8 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8260` | `AudioSeq_CmdE9` | handler for sequence opcode 0xE9 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A82A0` | `AudioSeq_CmdEA` | handler for sequence opcode 0xEA in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A82E0` | `AudioSeq_CmdFE` | handler for sequence opcode 0xFE in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8340` | `AudioSeq_CmdFD` | handler for sequence opcode 0xFD in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A83A0` | `AudioSeq_CmdFF` | handler for sequence opcode 0xFF in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8480` | `AudioSeq_CmdFC` | handler for sequence opcode 0xFC in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A84A0` | `AudioSeq_CmdEB` | handler for sequence opcode 0xEB in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8560` | `AudioSeq_CmdEC` | handler for sequence opcode 0xEC in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8600` | `AudioSeq_CmdED` | handler for sequence opcode 0xED in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8660` | `AudioSeq_CmdEE` | handler for sequence opcode 0xEE in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A86C0` | `AudioSeq_CmdEF` | handler for sequence opcode 0xEF in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A87A0` | `AudioSeq_CmdF0` | handler for sequence opcode 0xF0 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A87E0` | `AudioSeq_CmdF1` | handler for sequence opcode 0xF1 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8880` | `AudioSeq_CmdF2` | handler for sequence opcode 0xF2 in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A88C0` | `AudioSeq_CmdFB` | handler for sequence opcode 0xFB in the dispatch table at 0x80391444 (index = opcode-0xC0), called by AudioSeq_ExecCommand |
| `801A8AA0` | `AudioSeq_ExecCommand` | reads the arguments of an 0xC0-0xFF opcode by its format table (0x80391344) and calls its handler from 0x80391444 |
| `801A8BE0` | `AudioSeq_ExecCommandRegArgs` | reads an opcode and a register-argument mask, then AudioSeq_ExecCommand |
| `801ADEE4` | `J2DGrafContext_Ctor` | sets __vt__14J2DGrafContext, bounds and scissor rectangles from x,y,w,h, white colours and line width 6 |
| `801ADFB8` | `J2DGrafContext_SetPort` | slot 0x14 of __vt__14J2DGrafContext; GXSetViewport from the bounds rectangle |
| `801AE084` | `J2DGrafContext_Setup2D` | slot 0x18 of __vt__14J2DGrafContext; identity position matrix and GX vertex/TEV/channel/Z state for flat 2D drawing |
| `801AE1F8` | `J2DGrafContext_SetScissor` | slot 0x1C of __vt__14J2DGrafContext; normalises and clips the scissor rectangle then GXSetScissor |
| `801AE298` | `J2DGrafContext_SetScissorRect` | copies a rectangle into the scissor bounds (+0x18) |
| `801AE2BC` | `J2DGrafContext_Place` | slot 0x0C of __vt__14J2DGrafContext; sets both the bounds (+0x8) and scissor (+0x18) rectangles |
| `801AE300` | `J2DGrafContext_SetColor` | stores four corner colours and picks blend modes from their alpha values |
| `801AE3BC` | `J2DGrafContext_SetLineWidth` | stores the line width and GXSetLineWidth |
| `801AE3E8` | `J2DGrafContext_FillBox` | GXSetBlendMode, GXLoadPosMtxImm and one GXBegin quad with the four corner colours |
| `801AE510` | `J2DGrafContext_PlaceXYWH` | slot 0x10 of __vt__14J2DGrafContext; builds a rectangle from x,y,w,h and calls the place slot |
| `801AE564` | `J2DOrthoGraph_Ctor` | J2DGrafContext_Ctor, __vt__13J2DOrthoGraph, ortho rectangle with near -1/far 1, then the set-lookat slot; 19 callers |
| `801AE638` | `J2DOrthoGraph_SetPort` | slot 0x14 of __vt__13J2DOrthoGraph; viewport then an orthographic projection (GXSetProjection) |
| `801AE718` | `J2DOrthoGraph_SetOrtho` | stores the ortho rectangle (+0xD8) and the negated near/far values; 13 callers |
| `801AE74C` | `J2DOrthoGraph_SetLookat` | slot 0x20 of __vt__13J2DOrthoGraph; PSMTXIdentity and GXLoadPosMtxImm |
| `801AE788` | `J2DOrthoGraph_CalcScreenRect` | maps a rectangle from ortho coordinates to screen coordinates using the bounds and ortho rectangle; used by J2DPane_Draw |
| `801AE9E4` | `J2D_FillBoxXYWH` | fills a box given by x,y,w,h and a colour (wrapper of J2D_FillBox) |
| `801AEA48` | `J2D_FillBox` | constructs a temporary J2DOrthoGraph, sets the colour and fills a rectangle |
| `801AEB28` | `J2DPrint_PrintImpl` | vsnprintf into the shared text buffer under the mutex, then parses and draws the text |
| `801AEBE8` | `J2DPrint_Ctor` | sets __vt__8J2DPrint and white colours, then J2DPrint_Initiate with the font and default spacing |
| `801AEC5C` | `J2DPrint_CtorWithSpacing` | like J2DPrint_Ctor but passes the caller's spacing argument through to J2DPrint_Initiate |
| `801AECCC` | `J2DPrint_CtorWithColors` | like J2DPrint_Ctor but with caller-supplied top/bottom colours; used by J2DTextBox_DrawSelfMtx |
| `801AED88` | `J2DPrint_Initiate` | creates the 0x400 shared text buffer and mutex on first use, stores font, spacing and line height (font slots) and resets state |
| `801AEEE0` | `J2DPrint_SetBuffer` | (re)allocates the shared text buffer on the system heap and records its size |
| `801AEF4C` | `J2DPrint_SetFontSize` | reads the glyph width and height from the font (slots 0x28/0x24) |
| `801AEFAC` | `J2DPrint_Locate` | sets the integer and float cursor positions and clears the line advance |
| `801AF000` | `J2DPrint_Print` | printf-style print at x,y (locate then J2DPrint_PrintImpl) |
| `801AF0D4` | `J2DPrint_PrintfGetWidth` | printf-style print at the cursor under the mutex; returns the drawn width |
| `801AF1E0` | `J2DPrint_PrintfGetHeight` | same as J2DPrint_PrintfGetWidth but returns the drawn height |
| `801AF2EC` | `J2DPrint_PrintBox` | draws a string inside a box with horizontal/vertical alignment; used by J2DTextBox |
| `801AF530` | `J2DPrint_ParseAndDraw` | walks the text handling control and escape codes, measuring or drawing each glyph with the font |
| `801AFD60` | `J2DPrint_DoCtrlCode` | jump table for control characters 0x08-0x1F (backspace, tab, newline, ...) |
| `801AFED4` | `J2DPrint_DoEscapeCode` | handles ESC sequences (colour, gradient, size, position) using J2DPrint_GetNumber |
| `801B0440` | `J2DPrint_ResetState` | copies the initial colours, spacing and size into the current drawing state |
| `801B0484` | `J2DPrint_GetNumber` | parses a bracketed decimal or hex number from an escape sequence |
| `801B058C` | `J2DPane_CtorDefault` | sets __vt__7J2DPane, JSULink/JSUList and an empty rectangle |
| `801B06B8` | `J2DPane_Ctor` | sets __vt__7J2DPane, tag, rectangle and appends to the parent pane; 10 game callers |
| `801B0810` | `J2DPane_CtorFromStream` | reads pane tag, visibility, anchor and rectangle from a screen stream and appends to the parent |
| `801B0CB0` | `J2DPane_Draw` | clips against the parent, builds the matrix, calls the draw-self slot and recurses into children |
| `801B1094` | `J2DPane_CalcClippedBounds` | pane rectangle moved by the global offset and intersected with the clip rectangle |
| `801B10E0` | `J2DPane_Search` | slot 0x24 of __vt__7J2DPane; returns the pane with a tag, searching children recursively |
| `801B1174` | `J2DPane_MakeMatrix` | slot 0x28 of __vt__7J2DPane; rotation about the anchor point and translation concatenated with the parent matrix |
| `801B12F0` | `J2DPane_SetBasePosition` | stores the anchor (0-8) and derives the x/y anchor offsets from the width and height |
| `801B1424` | `J2DScreen_Set` | loads a screen from a resource stream (J2DScreen_MakeHierarchy with default flags); 10 game callers |
| `801B145C` | `J2DScreen_MakeHierarchy` | parses SCRN blocks, constructing panes, windows, pictures and text boxes; asserts in J2DScreen.cpp |
| `801B1A3C` | `J2DScreen_CreateUserPane` | slot 0x2C of __vt__9J2DScreen; panics "There is a unknown pane in SCRN resource" |
| `801B1A80` | `J2DScreen_PanicUnknownPane` | panics "There is a unknown pane in SCRN resource" (J2DScreen.cpp); called by the hierarchy parser |
| `801B1ABC` | `J2DScreen_Draw` | sets ortho/GX state and draws the pane tree; 12 game callers |
| `801B1D64` | `J2DScreen_Search` | slot 0x24 of __vt__9J2DScreen; returns 0 for tag 0, else J2DPane_Search |
| `801B1D94` | `J2DScreen_DrawSelfMtx` | slot 0x20 of __vt__9J2DScreen; fills the screen background with a GXBegin quad |
| `801B1EC0` | `J2DWindow_CtorFromStream` | J2DPane_CtorFromStream, __vt__9J2DWindow and four frame textures plus palette from the stream |
| `801B26F0` | `J2DWindow_DrawFrame` | draws the contents then the four corner textures and edges |
| `801B2B84` | `J2DWindow_Resize` | slot 0x14 of __vt__9J2DWindow; resizes and keeps the content rectangle inside the frame |
| `801B2C64` | `J2DWindow_DrawSelf` | slot 0x1C of __vt__9J2DWindow; identity matrix then the matrix draw slot |
| `801B2CCC` | `J2DWindow_DrawSelfMtx` | slot 0x20 of __vt__9J2DWindow; computes the clipped bounds and draws the frame |
| `801B2D64` | `J2DWindow_DrawContents` | fills the content rectangle (texture or colour quad) |
| `801B303C` | `J2DWindow_DrawFrameTexture` | loads one frame texture and draws it as a quad |
| `801B3218` | `J2DWindow_DrawContentsTexture` | loads the content texture and draws it with GXBegin |
| `801B3400` | `J2DWindow_SetTevMode` | texture coordinate generation, channel colour and TEV setup for window drawing |
| `801B37BC` | `J2DPicture_CtorDefault` | J2DPane_CtorDefault, __vt__10J2DPicture and texture array construction |
| `801B3850` | `J2DPicture_CtorFromStream` | J2DPane_CtorFromStream, __vt__10J2DPicture, textures and palette from the stream |
| `801B3C3C` | `J2DPicture_Ctor` | J2DPane_CtorDefault, __vt__10J2DPicture and a texture from a BTI image; 6 game callers |
| `801B3D00` | `J2DPicture_InitBlend` | resets the blend colour/alpha ratios and normalises them |
| `801B3ECC` | `J2DPicture_InsertTexture` | creates a JUTTexture from a BTI image and inserts it at an index (max 4) |
| `801B4048` | `J2DPicture_DrawSelf` | slot 0x1C of __vt__10J2DPicture; identity matrix then the matrix draw slot |
| `801B40B0` | `J2DPicture_DrawSelfMtx` | slot 0x20 of __vt__10J2DPicture; draws the picture with its matrix |
| `801B4128` | `J2DPicture_DrawFullSet` | computes texture coordinates for the binding/mirror flags and draws |
| `801B47E4` | `J2DPicture_Draw` | immediate textured quad at x,y,w,h with identity matrix; 6 game callers |
| `801B4BE4` | `J2DPicture_DrawTexCoord` | loads the textures and draws a quad with explicit texture coordinates |
| `801B4DE4` | `J2DPicture_SetTevMode` | texture coordinate generation, channel and multi-texture TEV blend setup |
| `801B5228` | `J2D_SwapFloats` | swaps two floats through pointers |
| `801B523C` | `J2DPicture_NormalizeBlendColorRatio` | normalises the per-texture colour blend ratios (+0x104) |
| `801B5380` | `J2DPicture_NormalizeBlendAlphaRatio` | normalises the per-texture alpha blend ratios (+0x114) |
| `801B54C4` | `J2DTextBox_CtorFromStream` | J2DPane_CtorFromStream, __vt__10J2DTextBox, font (JUTResFont_Ctor), colours and string from the stream |
| `801B596C` | `J2DTextBox_SetFont` | replaces the font, deleting the old one if owned |
| `801B59DC` | `J2DTextBox_SetString` | printf-style: formats into a temporary buffer and copies into a newly allocated string |
| `801B5AE4` | `J2DTextBox_DrawSelf` | slot 0x1C of __vt__10J2DTextBox; identity matrix then the matrix draw slot |
| `801B5B4C` | `J2DTextBox_DrawSelfMtx` | slot 0x20 of __vt__10J2DTextBox; loads the matrix and prints the string with a J2DPrint |
| `801B5C68` | `J2DTextBox_Resize` | slot 0x14 of __vt__10J2DTextBox; JUTRect_Resize of the box |
| `801B5D64` | `J3DSys_Ctor` | only caller is the static initializer fn_801B66A0 which passes the J3D system global 0x804C8898; sets identity matrices and calls sub-object ctors |
| `801B5DF4` | `J3D_NextMtxBufIndex` | function-local static counter incremented and wrapped modulo 10; used by the shape-matrix load routines |
| `801B5E4C` | `J3DSys_LoadPosMtx` | GXLoadPosMtxImm(mtx, slot*3) |
| `801B5E74` | `J3DSys_LoadPosMtxIndexed` | GXLoadPosMtxImm of entry n (0x30 stride) of the matrix array at +0x104 of the J3D system object |
| `801B5EA8` | `J3DSys_LoadNrmMtx` | GXLoadNrmMtxImm(mtx, slot*3) |
| `801B5ED0` | `J3DSys_LoadNrmMtx33` | calls the 3x3 normal-matrix loader GXInternal_LoadNrmMtxImm3x3 with slot*3 |
| `801B5EF8` | `J3DSys_LoadNrmMtx33Indexed` | 3x3 normal-matrix load of entry n (0x24 stride) of the array at +0x108 of the J3D system object |
| `801B5F2C` | `J3DSys_InitGXState` | resets GX to J3D defaults: vertex formats, texgens, chan ctrl, TEV, indirect, cull, tex cache regions |
| `801B66A0` | `J3DSys_StaticInit` | listed in the static constructor table (__init_cpp_exceptions_reference area); constructs the global at 0x804C8898 |
| `801B679C` | `J3D_MtxTransformZ` | returns m[2][0]*x + m[2][1]*y + m[2][2]*z + m[2][3] (view-space depth of a point) |
| `801B67D4` | `J3D_PSMtx34InvXpose` | 3x4 inverse-transpose via determinant (returns 0 if singular), translation column set to 0 |
| `801B69B0` | `J3D_PSMtx34InvXposeTo33` | same determinant-based inverse-transpose but writes a 3x3 result |
| `801B6B80` | `J3D_MtxFromTransformInfoRT` | builds a 3x4 matrix from s16 rotation (+0xC) via sin/cos tables and translation (+0x14) of a transform record |
| `801B6C5C` | `J3D_MtxFromRotXYZTrans` | builds a 3x4 matrix from three s16 angles (sin/cos tables) and a translation |
| `801B6D3C` | `J3D_CalcTexSRTMtx` | builds a texture matrix from scale, s16 rotation (+8) and translation of a texture-SRT record |
| `801B6E9C` | `J3D_Mtx34ScaleCols` | multiplies each 3x4 matrix column by the x/y/z of a scale vector |
| `801B6F68` | `J3D_Mtx33ScaleCols` | multiplies each 3x3 matrix column by the x/y/z of a scale vector |
| `801B7034` | `J3D_Mtx44Concat` | 4x4 matrix multiply (16 dot products) |
| `801B7338` | `J3D_PSMtx34Copy` | paired-single copy of a 3x4 matrix (6 psq_l/psq_st) |
| `801B736C` | `J3D_PSMtx33Copy` | paired-single copy of a 3x3 matrix |
| `801B7398` | `J3D_PSMtx34To33` | copies the rotation part of a 3x4 matrix into a 3x3 matrix |
| `801B7484` | `J3DCallBackPacket_AddPacket` | pushes a packet onto the list at +0x10 that J3DCallBackPacket_Draw walks |
| `801B74A4` | `J3DCallBackPacket_Draw` | slot 0x10 of __vt__17J3DCallBackPacket; calls the callback (arg 0), draws the child packets, calls the callback (arg 1) |
| `801B7590` | `J3DDrawPacket_Draw` | slot 0x10 of __vt__13J3DDrawPacket; calls its display list |
| `801B75B0` | `J3DDrawPacket_CallDL` | GXCallDisplayList(+0x10, +0x18) |
| `801B75DC` | `J3DDrawPacket_NewDL` | rounds size up to 32 and allocates two 32-aligned display-list buffers (+0x10, +0x14) |
| `801B7638` | `J3DDrawPacket_BeginDL` | disables interrupts and GXBeginDisplayList into the packet buffer |
| `801B7684` | `J3DDrawPacket_EndDL` | GXEndDisplayList, DCFlushRange, restores interrupts |
| `801B7790` | `J3DMatPacket_AddShapePacket` | pushes a packet onto the shape-packet list at +0x2C |
| `801B77B0` | `J3DMatPacket_IsSame` | slot 0x08 of __vt__12J3DMatPacket; compares the +0x34 keys of two packets |
| `801B77D4` | `J3DMatPacket_Draw` | slot 0x10 of __vt__12J3DMatPacket; loads material display list then draws the shape packets, GXFlush |
| `801B791C` | `J3DShapePacket_Draw` | slot 0x10 of __vt__14J3DShapePacket; calls the shape draw fn_801B87B4 |
| `801B7980` | `J3DPacket_ResetLink` | slot 0x14 of __vt__9J3DPacket; clears the next-packet link at +4 |
| `801B798C` | `J3DMatPacket_Entry` | slot 0x0C of __vt__12J3DMatPacket; calls the draw-buffer insert method chosen from the table at 0x80392F34 by sort type |
| `801B79EC` | `J3DCallBackPacket_ResetLink` | slot 0x14 of __vt__17J3DCallBackPacket; clears +4 and +0x10 |
| `801B79FC` | `J3DShapeMtx_LoadPosNrmIndexed` | pointer-to-member table entry at 0x80392168; loads indexed position and 3x3 normal matrices from the J3D system arrays |
| `801B7A58` | `J3DShapeMtx_LoadPosImmNrmIndexed` | table entry at 0x80392168; immediate position matrix, indexed 3x3 normal matrix |
| `801B7AB8` | `J3DShapeMtx_LoadPosIndexedNrmImm` | table entry at 0x80392168; indexed position matrix, immediate normal matrix |
| `801B7B08` | `J3DShapeMtx_LoadPosNrmImm` | table entry at 0x80392168; immediate position and normal matrices |
| `801B7B5C` | `J3DShapeMtx_Load` | slot 0x18 of __vt__11J3DShapeMtx; loads the single position/normal matrix and sets the current matrix |
| `801B7C50` | `J3DShapeMtxBBoard_Load` | slot 0x18 of __vt__17J3DShapeMtxBBoard; billboard matrix built from the view matrix then loaded |
| `801B7F80` | `J3DShapeMtxYBBoard_Load` | slot 0x18 of __vt__18J3DShapeMtxYBBoard; Y-axis billboard (cross products, normalize) then loaded |
| `801B8370` | `J3DShapeMtxMulti_Load` | slot 0x18 of __vt__16J3DShapeMtxMulti; loads each used matrix slot from the index table |
| `801B8484` | `J3DShapeDraw_Ctor` | stores __vt__12J3DShapeDraw and the display-list pointer/size |
| `801B849C` | `J3DShape_Init` | clears a shape record: index 0xFFFF, bbox floats, pointer fields; called by the SHP1 shape factory |
| `801B84FC` | `J3DShape_SetVtxArrays` | GXSetVtxAttrFmt/GXSetVtxAttrFmtv and GXSetArray for the shape's vertex attributes |
| `801B87B4` | `J3DShape_Draw` | sets vertex arrays and descriptors, then calls each matrix group's display list |
| `801B8954` | `J3DShapeMtx_StaticInit` | static constructor table entry; copies the 0x80392168 load-function table into its second half |
| `801B8A68` | `J3DShapeMtxMulti_GetType` | slot 0x0C of __vt__16J3DShapeMtxMulti; returns 'SMML' |
| `801B8A74` | `J3DShapeMtxMulti_GetUseMtxNum` | slot 0x10 of __vt__16J3DShapeMtxMulti; returns the u16 count at +8 |
| `801B8A7C` | `J3DShapeMtxMulti_GetUseMtxIndex` | slot 0x14 of __vt__16J3DShapeMtxMulti; returns entry i of the u16 table at +0xC |
| `801B8A8C` | `J3DShapeMtxYBBoard_GetType` | slot 0x0C of __vt__18J3DShapeMtxYBBoard; returns 'SMYB' |
| `801B8A98` | `J3DShapeMtx_GetUseMtxNum` | slot 0x10 of __vt__11J3DShapeMtx; returns 1 |
| `801B8AA0` | `J3DShapeMtx_GetUseMtxIndex` | slot 0x14 of __vt__11J3DShapeMtx; returns the u16 at +4 |
| `801B8AA8` | `J3DShapeMtxBBoard_GetType` | slot 0x0C of __vt__17J3DShapeMtxBBoard; returns 'SMBB' |
| `801B8B00` | `J3DShapeMtx_GetType` | slot 0x0C of __vt__11J3DShapeMtx; returns 'SMTX' |
| `801B8B0C` | `J3DColorBlockLightOff_Ctor` | called by J3DMat_NewColorBlock; initializes the LightOff colour block fields |
| `801B8B78` | `J3DColorBlockLightOn_Ctor` | called by J3DMat_NewColorBlock; initializes the LightOn colour block fields |
| `801B8C4C` | `J3DTexGenBlockFull_Ctor` | called by J3DMat_NewTexGenBlock; initializes the texgen block fields |
| `801B8D20` | `J3DTevBlock2_Ctor` | called by J3DMat_NewTevBlock; initializes a TEV block |
| `801B8E50` | `J3DTevBlock4_Ctor` | called by J3DMat_NewTevBlock; initializes a TEV block |
| `801B8F98` | `J3DTevBlock16_Ctor` | called by J3DMat_NewTevBlock; initializes a TEV block |
| `801B9150` | `J3DMat_NewColorBlock` | allocates J3DColorBlockLightOn/LightOff/base by flag |
| `801B9294` | `J3DMat_NewTexGenBlock` | allocates J3DTexGenBlockFull/Basic/base by flag |
| `801B943C` | `J3DMat_NewTevBlock` | allocates J3DTevBlock1/2/4/16 by TEV stage count |
| `801B97E4` | `J3DMat_NewIndBlock` | allocates J3DIndBlockFull or the null block by flag |
| `801B98DC` | `J3DMat_NewPEBlock` | allocates J3DPEBlockOpa/TexEdge/Xlu/Full by the material flag byte |
| `801B9A24` | `J3DMat_Init` | clears a 0x34-byte material record (index 0xFFFF at +0xC); called by both material factories before filling blocks |
| `801B9AE0` | `J3DMat_CountDLSize` | sums the CountDLSize virtuals of the material's colour/texgen/TEV/ind/PE blocks |
| `801BC154` | `J3DMat_MakeDisplayList` | J3DDrawPacket_BeginDL, then each block's Load virtual (TEV slot 0x98 etc.), then J3DDrawPacket_EndDL |
| `801BC230` | `J3DMat_Load` | sets the J3D system current material, calls the material display list, then sets the NBT scale from the texgen block |
| `801BC2C8` | `J3DMat_LoadImmediate` | same as J3DMat_Load but calls each block's Load virtual directly instead of the display list |
| `801BC7A4` | `J3DMat_CalcTexMtx` | calls the texgen block's CalcTexMtx virtual (slot 0x0C) |
| `801BC80C` | `J3DColorChan_Ctor` | array-element ctor used by J3DMat_NewColorBlock; packs the default channel at 0x804D7B30 |
| `801BC870` | `J3DPostTexCoord_Ctor` | array-element ctor used by J3DMat_NewTexGenBlock; 3 bytes from default 0x80392D14 plus u16 0x100 (6-byte entry) |
| `801BC8B4` | `J3DTexCoord_Ctor` | array-element ctor used by J3DMat_NewTexGenBlock; 3 bytes from default 0x80392D14 |
| `801BC8D4` | `J3DTevBlock_KSelElemCtor` | array-element ctor used by J3DMat_NewTevBlock; one byte from default 0x804D7B38 |
| `801BC8E0` | `J3DIndTevStage_Ctor` | array-element ctor used by J3DMat_NewTevBlock; 9 bytes from default 0x80392E58 (same default as the MAT3 indirect-stage accessor) |
| `801BC930` | `J3DTevStage_Ctor` | array-element ctor used by J3DMat_NewTevBlock; packs the default TEV stage at 0x80392E44 through the colour/alpha op setters |
| `801BCA64` | `J3DTevStage_SetAlphaOp` | packs op/bias/scale into byte 4 of a packed TEV stage (compare ops handled separately) |
| `801BCAF4` | `J3DTevStage_SetColorOp` | packs op/bias/scale into byte 0 of a packed TEV stage (compare ops handled separately) |
| `801BCB84` | `J3DTevOrder_Ctor` | array-element ctor used by J3DMat_NewTevBlock; 3 bytes from the TEV-order default 0x80392DD8 |
| `801BCBA4` | `J3DIndBlock_ElemDtorA` | array-element destructor referenced by J3DMat_NewIndBlock (frees when flag > 0) |
| `801BCBE4` | `J3DIndTexCoordScale_Ctor` | array-element ctor used by J3DMat_NewIndBlock; 2 bytes from default 0x804D7B1C (same default as the MAT3 coord-scale accessor) |
| `801BCBFC` | `J3DIndBlock_ElemDtorB` | array-element destructor referenced by J3DMat_NewIndBlock (frees when flag > 0) |
| `801BCC3C` | `J3DIndTexMtx_Ctor` | array-element ctor used by J3DMat_NewIndBlock; 2x3 floats and scale byte from default 0x80392E28 |
| `801BCC7C` | `J3DIndTexOrder_Ctor` | array-element ctor used by J3DMat_NewIndBlock; 2 bytes from default 0x80392E18 |
| `801BCCE4` | `J3DColorChan_Pack` | packs enable/mat-src/light-mask/diffuse/attn/amb-src into the u16 channel control word |
| `801BCE60` | `J3D_EmptyElemCtorA` | empty array-element ctor referenced by J3DMat_NewColorBlock and J3DMat_NewTevBlock |
| `801BCE64` | `J3D_EmptyElemCtorB` | empty array-element ctor referenced by J3DMat_NewTevBlock |
| `801BCE68` | `J3DLightObj_Copy` | copies a light object (floats, colour bytes, attenuation) for J3DColorBlockLightOn_CopyFrom |
| `801BCEEC` | `J3DTexMtxInfo_Copy` | copies texture-matrix info (projection, SRT, effect matrix); used when creating J3DTexMtx objects |
| `801BCFC8` | `J3DIndTexMtx_Copy` | copies 2x3 float indirect matrix and scale byte |
| `801BD004` | `J3DFogInfo_Copy` | copies fog type, range, colour and adjustment table |
| `801BE964` | `__dt__20J3DColorBlockLightOnFv` | destructor slot 0x5C of __vt__20J3DColorBlockLightOn; resets vtable to J3DColorBlockLightOn then J3DColorBlock and frees |
| `801BED54` | `J3D_LoadCullMode` | wrapper around GXSetCullMode used by colour-block Load |
| `801BED78` | `J3D_LoadMatColor` | wrapper around GXSetChanMatColor used by colour-block Load |
| `801BEDAC` | `J3D_LoadAmbColor` | wrapper around GXSetChanAmbColor used by J3DColorBlockLightOn_Load |
| `801BEDE0` | `J3D_LoadNumChans` | wrapper around GXSetNumChans |
| `801BEE00` | `J3D_LoadColorChan` | unpacks the u16 channel word and calls GXSetChanCtrl |
| `801BEE88` | `J3D_LoadLight` | GXInitLightPos/Attn/Color/Dir then GXLoadLightObjImm |
| `801BEF2C` | `J3D_LoadNumTexGens` | wrapper around GXSetNumTexGens |
| `801BEF4C` | `J3D_LoadTexCoordGen` | GXSetTexCoordGen2 from a 3-byte texcoord entry |
| `801BEF88` | `J3D_LoadPostTexCoordGen` | GXSetTexCoordGen2 from a 6-byte entry including post matrix (skipped when 0xFFFF) |
| `801BEFD4` | `J3DTexMtx_Calc` | slot 0x0C of __vt__9J3DTexMtx; computes the texture matrix from SRT info and effect matrix (PSMTXConcat) |
| `801BF250` | `J3DTexMtx_Load` | slot 0x10 of __vt__9J3DTexMtx; GXLoadTexMtxImm at TEXMTX0 + 3*i |
| `801BF284` | `J3DTexMtx_LoadPost` | slot 0x14 of __vt__9J3DTexMtx; GXLoadTexMtxImm at the post-transform matrix base 0x40 + 3*i |
| `801BF2B8` | `J3D_LoadTexture` | GXInitTexObj/GXInitTexObjCI/LOD/GXLoadTexObj and TLUT for a TEX1 texture index |
| `801BF430` | `J3D_LoadTevOrder` | wrapper around GXSetTevOrder |
| `801BF464` | `J3D_LoadIndTexOrder` | wrapper around GXSetIndTexOrder |
| `801BF494` | `J3D_LoadIndTevStage` | wrapper around GXSetTevIndirect |
| `801BF4E8` | `J3D_LoadIndTexCoordScale` | wrapper around GXSetIndTexCoordScale |
| `801BF518` | `J3D_LoadIndTexMtx` | wrapper around GXSetIndTexMtx |
| `801BF548` | `J3D_LoadTevColor` | wrapper around GXSetTevColorS10 |
| `801BF584` | `J3D_LoadTevKColor` | wrapper around GXSetTevKColor |
| `801BF5B4` | `J3D_LoadTevKColorSel` | wrapper around GXSetTevKColorSel |
| `801BF5DC` | `J3D_LoadTevKAlphaSel` | wrapper around GXSetTevKAlphaSel |
| `801BF604` | `J3D_LoadTevSwapModeTable` | GXSetTevSwapModeTable from the swap table at 0x804CA7C8 |
| `801BF64C` | `J3D_LoadNumTevStages` | wrapper around GXSetNumTevStages |
| `801BF66C` | `J3D_LoadNumIndStages` | wrapper around GXSetNumIndStages |
| `801BF68C` | `J3D_LoadTevStage` | unpacks a TEV stage and calls GXSetTevColorIn/AlphaIn/ColorOp/AlphaOp/SwapMode |
| `801BF7AC` | `J3D_LoadFog` | GXSetFog and GXSetFogRangeAdj |
| `801BF808` | `J3D_LoadAlphaComp` | GXSetAlphaCompare from the table at 0x804CABC8 |
| `801BF850` | `J3D_LoadBlend` | wrapper around GXSetBlendMode |
| `801BF884` | `J3D_LoadZMode` | GXSetZMode from the table at 0x804CAEC8 |
| `801BF8C4` | `J3D_LoadZCompLoc` | wrapper around GXSetZCompLoc |
| `801BF8E4` | `J3D_LoadDither` | wrapper around GXSetDither |
| `801BF904` | `J3DSys_SetNBTScale` | stores the NBT scale pointer (or 0) at +0x11C of the J3D system object |
| `801BFB38` | `J3D_InitAlphaCompTable` | called by J3DSys_Ctor; fills the 3-byte alpha-compare table at 0x804CABC8 read by J3D_LoadAlphaComp |
| `801BFC5C` | `J3D_InitZModeTable` | called by J3DSys_Ctor; fills the 3-byte Z-mode table at 0x804CAEC8 read by J3D_LoadZMode |
| `801BFD90` | `J3D_InitSwapModeTable` | called by J3DSys_Ctor; fills the 4-byte swap table at 0x804CA7C8 read by J3D_LoadTevSwapModeTable |
| `801BFF44` | `J3DDrawBuf_Ctor` | allocates a 32-aligned bucket array of n pointers and sets default sort/zoom values |
| `801BFFEC` | `J3DDrawBuf_Dtor` | clears the buckets, frees the array, optionally deletes itself |
| `801C0050` | `J3DDrawBuf_Clear` | zeroes every bucket pointer |
| `801C0080` | `J3DDrawBuf_EntryMatSort` | entry routine in the table at 0x80392EF8; inserts a material packet merging equal materials (J3DMatPacket_AddShapePacket) |
| `801C01C0` | `J3DDrawBuf_EntryZSort` | entry routine in the table at 0x80392EF8; bucket chosen from view depth via J3D_MtxTransformZ |
| `801C02D0` | `J3DDrawBuf_EntryToCallBack` | entry routine in the table at 0x80392EF8; adds the packet to the callback packet at +0x20 |
| `801C034C` | `J3DDrawBuf_EntryShapeToCallBack` | entry routine in the table at 0x80392EF8; adds the packet's shape list to the callback packet at +0x20 |
| `801C03C8` | `J3DDrawBuf_EntryUnsorted` | entry routine in the table at 0x80392EF8; pushes onto bucket 0 |
| `801C043C` | `J3DDrawBuf_Draw` | calls the draw routine from the table at 0x80392F88 selected by the mode at +8 |
| `801C0490` | `J3DDrawBuf_DrawForward` | draw table entry; walks buckets 0..n-1 calling each packet's Draw |
| `801C051C` | `J3DDrawBuf_DrawReverse` | draw table entry; walks buckets n-1..0 calling each packet's Draw |
| `801C05AC` | `J3DDrawBuf_StaticInit` | static constructor table entry; copies the 0x80392EF8 entry table |
| `801C0660` | `J3DMat3_FactoryCtor` | called by the v26 MAT3 reader fn_801C4504; stores count and the 30 MAT3 table pointers |
| `801C08D4` | `J3DMat3_CalcTevStageNum` | reads the TEV-count and texNo fields of a MAT3 entry to size the TEV block; result compared with the requested count by J3DMat3_CreateMaterial |
| `801C09D0` | `J3DMat3_CreateMaterial` | creates a material (J3DMat_Init + J3DMat_New*Block) and fills each block through its vtable from the MAT3 accessors |
| `801C133C` | `J3DMat3_GetMatColor` | MAT3 material accessor called by J3DMat3_CreateMaterial; matColor index at entry+8 |
| `801C13CC` | `J3DMat3_GetColorChanNum` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+2 index into channel-count table (factory +0x14) |
| `801C1404` | `J3DMat3_GetColorChan` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0xC index into colour-channel table, packed with J3DColorChan_Pack |
| `801C14A0` | `J3DMat3_GetTexGenNum` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+3 index into texgen-count table |
| `801C14D8` | `J3DMat3_GetTexCoord` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x28 index into texcoord table, default 0x80392D14 |
| `801C154C` | `J3DMat3_GetPostTexCoord` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x38 index into post-texcoord table |
| `801C162C` | `J3DMat3_NewTexMtx` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x48 index; allocates a J3DTexMtx from the texture-matrix table |
| `801C16CC` | `J3DMat3_NewPostTexMtx` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x5C index; allocates a J3DTexMtx from the post-matrix table |
| `801C176C` | `J3DMat3_GetCullMode` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+1 index into cull-mode table (factory +0x3C), 0xFF if none |
| `801C17AC` | `J3DMat3_GetTexNo` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x84 index into the u16 texNo table |
| `801C17F4` | `J3DMat3_GetTevOrder` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0xBC index into TEV-order table, default 0x80392DD8 |
| `801C1868` | `J3DMat3_GetTevColor` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0xDC index into s16 TEV colour table |
| `801C1900` | `J3DMat3_GetKColor` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x94 index into konst colour table |
| `801C1990` | `J3DMat3_GetTevStageNum` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+4 index into TEV-count table |
| `801C19C8` | `J3DMat3_GetTevStage` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0xE4 index into 0x14-byte TEV stage table, packed with J3DTevStage_SetColorOp/SetAlphaOp |
| `801C1C34` | `J3DMat3_GetTevSwapModeTable` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x124 index into swap-table table |
| `801C1CD0` | `J3DMat3_GetIndTexStageNum` | MAT3 material accessor called by J3DMat3_CreateMaterial; indirect entry (0x138 stride at factory +0xC): stage count when enabled |
| `801C1CF8` | `J3DMat3_GetIndTexOrder` | MAT3 material accessor called by J3DMat3_CreateMaterial; indirect entry order fields, default 0x80392E18 |
| `801C1D6C` | `J3DMat3_GetIndTexMtx` | MAT3 material accessor called by J3DMat3_CreateMaterial; indirect entry matrix, default 0x80392E28 |
| `801C1E34` | `J3DMat3_GetIndTevStage` | MAT3 material accessor called by J3DMat3_CreateMaterial; indirect entry TEV-stage fields, default 0x80392E58 |
| `801C1F18` | `J3DMat3_GetIndTexCoordScale` | MAT3 material accessor called by J3DMat3_CreateMaterial; indirect entry +0x68 coord scale, default 0x804D7B1C |
| `801C1F78` | `J3DMat3_NewFog` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x144 index; allocates a J3DFog from the fog table |
| `801C2010` | `J3DMat3_GetAlphaComp` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x146 index into alpha-compare table |
| `801C2090` | `J3DMat3_GetBlend` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x148 index into blend table |
| `801C210C` | `J3DMat3_GetZMode` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+6 index into Z-mode table |
| `801C2170` | `J3DMat3_GetZCompLoc` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+5 index into Z-compare-location table |
| `801C21A8` | `J3DMat3_GetDither` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+7 index into dither table |
| `801C21E0` | `J3DMat3_GetNBTScale` | MAT3 material accessor called by J3DMat3_CreateMaterial; entry+0x14A index into NBT-scale table |
| `801C2288` | `J3DTexCoord_Copy` | copies a 3-byte texcoord entry; used by both post-texcoord accessors |
| `801C22A4` | `J3D_OffsetToPtr_NBTScale` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the NBT-scale table |
| `801C22BC` | `J3D_OffsetToPtr_ZMode` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the Z-mode table |
| `801C22D4` | `J3D_OffsetToPtr_Blend` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the blend table |
| `801C22EC` | `J3D_OffsetToPtr_AlphaComp` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the alpha-compare table |
| `801C2304` | `J3D_OffsetToPtr_Fog` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the fog table |
| `801C231C` | `J3D_OffsetToPtr_TevSwapTable` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the swap-table table |
| `801C2334` | `J3D_OffsetToPtr_TevSwapMode` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the swap-mode table |
| `801C234C` | `J3D_OffsetToPtr_TevStage` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the TEV-stage table |
| `801C2364` | `J3D_OffsetToPtr_TevColor` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the s16 TEV colour table |
| `801C237C` | `J3D_OffsetToPtr_TevOrder` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the TEV-order table |
| `801C2394` | `J3D_OffsetToPtr_TexMtx` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the texture-matrix tables |
| `801C23AC` | `J3D_OffsetToPtr_PostTexCoord` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the post-texcoord table |
| `801C23C4` | `J3D_OffsetToPtr_TexCoord` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the texcoord table |
| `801C23DC` | `J3D_OffsetToPtr_Light` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the light table |
| `801C23F4` | `J3D_OffsetToPtr_ColorChan` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the colour-channel table |
| `801C240C` | `J3D_OffsetToPtr_U8` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the u8 tables (counts, Z-comp-loc, dither; also EVP1/DRW1) |
| `801C2424` | `J3D_OffsetToPtr_Color` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the RGBA8 colour tables (matColor, ambColor, kColor) |
| `801C243C` | `J3D_OffsetToPtr_CullMode` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the cull-mode table |
| `801C2454` | `J3D_OffsetToPtr_IndInit` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the indirect table (factory +0xC) |
| `801C246C` | `J3D_OffsetToPtr_U16` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the u16 tables (remap, texNo; also EVP1/DRW1) |
| `801C2484` | `J3D_OffsetToPtr_MatInit` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the material entry table (factory +4) |
| `801C249C` | `J3DMat2_FactoryCtor` | called by the v21 MAT2 reader fn_801C4774; stores the 27 MAT2 table pointers |
| `801C267C` | `J3DMat2_CountUniqueEntries` | used by the MAT2 reader where the MAT3 reader uses J3DMat_CountUniqueEntries (result stored at +0x2C) |
| `801C26E8` | `J3DMat2_CalcTevStageNum` | MAT2 twin of J3DMat3_CalcTevStageNum |
| `801C27E4` | `J3DMat2_CreateMaterial` | MAT2 twin of J3DMat3_CreateMaterial using the 0x138-byte entries |
| `801C2FD4` | `J3DMat2_GetMatColor` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+8 |
| `801C3064` | `J3DMat2_GetColorChanNum` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+2 |
| `801C309C` | `J3DMat2_GetColorChan` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0xC |
| `801C3138` | `J3DMat2_GetTexGenNum` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+3 |
| `801C3170` | `J3DMat2_GetTexCoord` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x14 |
| `801C31E4` | `J3DMat2_GetPostTexCoord` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x24 |
| `801C32C4` | `J3DMat2_NewTexMtx` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x34, allocates J3DTexMtx |
| `801C3364` | `J3DMat2_NewPostTexMtx` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x48, allocates J3DTexMtx |
| `801C3404` | `J3DMat2_GetCullMode` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+1 |
| `801C348C` | `J3DMat2_GetTevOrder` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0xA8 |
| `801C3500` | `J3DMat2_GetTevColor` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0xC8 |
| `801C3598` | `J3DMat2_GetKColor` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x80 |
| `801C3628` | `J3DMat2_GetTevStageNum` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+4 |
| `801C3660` | `J3DMat2_GetTevStage` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0xD0 |
| `801C38CC` | `J3DMat2_GetTevSwapModeTable` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x110 |
| `801C3968` | `J3DMat2_NewFog` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x130, allocates J3DFog |
| `801C3A00` | `J3DMat2_GetAlphaComp` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x132 |
| `801C3A80` | `J3DMat2_GetBlend` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x134 |
| `801C3AFC` | `J3DMat2_GetZMode` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+6 |
| `801C3B60` | `J3DMat2_GetZCompLoc` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+5 |
| `801C3B98` | `J3DMat2_GetDither` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+7 |
| `801C3BD0` | `J3DMat2_GetNBTScale` | MAT2 (0x138-byte entry) accessor called by J3DMat2_CreateMaterial and fed to the same block slot as its MAT3 twin; entry+0x136 |
| `801C3C78` | `J3D_OffsetToPtr_Mat2Init` | returns base+offset or 0 when offset is 0; the instance the material factory ctor uses for the MAT2 material entry table |
| `801C3C90` | `J3D_OffsetToPtr_F32` | returns base+offset or 0 when offset is 0; instance used for f32 tables: EVP1 weights, ANK1/TTK1/ANF1/CLF1 value tables |
| `801C3CA8` | `J3D_OffsetToPtr_NameTab` | returns base+offset or 0 when offset is 0; instance used for name tables passed to the name-table ctor fn_801D5D80 (JNT1, MAT, SHP1, TEX1, anims) |
| `801C4410` | `J3DModelLoader_ReadJNT1` | JNT1 chunk: count +8, joint factory, joint table, name table (format_j3d.md) |
| `801C4504` | `J3DModelLoader_v26_ReadMAT3` | slot 0x10 of __vt__18J3DModelLoader_v26; builds the MAT3 factory and creates every material |
| `801C4774` | `J3DModelLoader_v21_ReadMAT2` | slot 0x14 of __vt__18J3DModelLoader_v21; MAT2 twin of the MAT3 reader |
| `801C49E4` | `J3DModelLoader_ReadSHP1` | SHP1 chunk: shape factory, then a shape per hierarchy node of type 0x12 (format_j3d.md) |
| `801C4D5C` | `J3DMtxCalc_Init` | first virtual of __vt__10J3DMtxCalc (empty); the derived Init lands in this slot |
| `801C4D60` | `J3DMtxCalc_RecursiveCalc` | second virtual of __vt__10J3DMtxCalc (empty) |
| `801C4D64` | `J3DMtxCalc_RecursiveCalcMtxOnly` | third virtual of __vt__10J3DMtxCalc (empty) |
| `801C4D68` | `J3DMtxCalc_RecursiveUpdateMaterials` | fourth virtual of __vt__10J3DMtxCalc (empty) |
| `801C4D6C` | `J3DMtxCalc_Calc` | fifth virtual of __vt__10J3DMtxCalc (empty) |
| `801C4D70` | `J3DMtxCalc_CalcJoint` | sixth virtual of __vt__10J3DMtxCalc (empty) |
| `801C4D74` | `J3DMat_ElemDtor` | array-element destructor passed with J3DMat_ElemCtor by both material readers |
| `801C4DB4` | `J3DMat_ElemCtor` | array-element ctor passed by both material readers; calls J3DMat_Init |
| `801C4E30` | `J3D_OffsetToPtr_TexImage` | returns base+offset or 0 when offset is 0; instance used for TEX1 texture header array |
| `801C4E48` | `J3D_OffsetToPtr_BindMtx` | returns base+offset or 0 when offset is 0; instance used for EVP1 inverse bind matrices |
| `801C4E60` | `J3D_OffsetToPtr_VtxArray` | returns base+offset or 0 when offset is 0; instance used for VTX1 vertex arrays |
| `801C4E78` | `J3D_OffsetToPtr_VtxFmtList` | returns base+offset or 0 when offset is 0; instance used for VTX1 vertex format list |
| `801C4E90` | `J3D_OffsetToPtr_Hierarchy` | returns base+offset or 0 when offset is 0; instance used for INF1 hierarchy |
| `801C4EA8` | `J3DJointFactory_Ctor` | stores the JNT1 entry and remap table pointers |
| `801C4F00` | `J3DJointFactory_CreateJoint` | allocates 0x64 bytes, J3DNode ctor, sets __vt__8J3DJoint and copies the JNT1 entry |
| `801C50A4` | `J3D_OffsetToPtr_IndexTable` | returns base+offset or 0 when offset is 0; instance used for JNT1/SHP1 u16 remap and matrix tables |
| `801C50BC` | `J3D_OffsetToPtr_JointInit` | returns base+offset or 0 when offset is 0; instance used for JNT1 joint entries |
| `801C50D4` | `J3DShapeFactory_Ctor` | stores the seven SHP1 table pointers |
| `801C517C` | `J3DShapeFactory_CreateShape` | allocates a 0x48-byte shape, J3DShape_Init, fills from the 0x28-byte SHP1 entry and creates its matrix and draw objects |
| `801C52FC` | `J3DShapeFactory_NewShapeMtx` | creates J3DShapeMtx/BBoard/YBBoard/Multi from the SHP1 matrix type |
| `801C5468` | `J3DShapeFactory_NewShapeDraw` | allocates 0xC bytes and calls J3DShapeDraw_Ctor with the display-list pointer and size |
| `801C54FC` | `J3D_OffsetToPtr_ShapeDrawInit` | returns base+offset or 0 when offset is 0; instance used for SHP1 DrawInit entries |
| `801C5514` | `J3D_OffsetToPtr_ShapeMtxInit` | returns base+offset or 0 when offset is 0; instance used for SHP1 MtxInit entries |
| `801C552C` | `J3D_OffsetToPtr_DisplayList` | returns base+offset or 0 when offset is 0; instance used for SHP1 display-list data |
| `801C5544` | `J3D_OffsetToPtr_VtxDescList` | returns base+offset or 0 when offset is 0; instance used for SHP1 vertex descriptor lists |
| `801C555C` | `J3D_OffsetToPtr_ShapeInit` | returns base+offset or 0 when offset is 0; instance used for SHP1 shape entries |
| `801C5CDC` | `J3DAnmFullLoader_ReadANF1` | dispatched for ANF1 by J3DAnmFullLoader_v15_Load; frame count, entry and value tables into the transform-full object |
| `801C5D70` | `J3DAnmFullLoader_ReadPAF1` | dispatched for PAF1; colour-full tables and material name table |
| `801C5E58` | `J3DAnmFullLoader_ReadTPT1` | dispatched for TPT1; texture-pattern entries, u16 texture indices and name table |
| `801C5F18` | `J3DAnmFullLoader_ReadCLF1` | dispatched for CLF1; cluster-full entry and value tables |
| `801C6714` | `J3DAnmColor_Ctor` | J3DAnmBase ctor, __vt__11J3DAnmColor, kind 1 (format_j3d_anim.md) |
| `801C67DC` | `J3DAnmColor_GetColorStub` | slot 0x0C of __vt__11J3DAnmColor (empty); J3DAnmColorKey_GetColor overrides it |
| `801C690C` | `J3DAnmCluster_GetWeightStub` | slot 0x0C of __vt__13J3DAnmCluster; returns a constant |
| `801C6918` | `J3DAnmLoader_Dtor` | destructor for the vtable at 0x803930F4 next to the J3DAnm*Loader_v15 vtables (base loader) |
| `801C6964` | `J3D_OffsetToPtr_TevKRegTable` | returns base+offset or 0 when offset is 0; instance used for TRK1 konst-register entry table (+0x24) |
| `801C697C` | `J3D_OffsetToPtr_TevCRegTable` | returns base+offset or 0 when offset is 0; instance used for TRK1 colour-register entry table (+0x20) |
| `801C6994` | `J3D_OffsetToPtr_ClusterKeyTable` | returns base+offset or 0 when offset is 0; instance used for CLK1 entry table |
| `801C69AC` | `J3D_OffsetToPtr_ColorKeyTable` | returns base+offset or 0 when offset is 0; instance used for PAK1 entry table |
| `801C69C4` | `J3D_OffsetToPtr_TexMtxIdTable` | returns base+offset or 0 when offset is 0; instance used for TTK1 u8 texture-matrix id tables |
| `801C69DC` | `J3D_OffsetToPtr_AnmKeyTable` | returns base+offset or 0 when offset is 0; instance used for ANK1/TTK1 entry tables |
| `801C69F4` | `J3D_OffsetToPtr_ClusterFullTable` | returns base+offset or 0 when offset is 0; instance used for CLF1 entry table |
| `801C6A0C` | `J3D_OffsetToPtr_TexPatternTable` | returns base+offset or 0 when offset is 0; instance used for TPT1 entry table |
| `801C6A24` | `J3D_OffsetToPtr_ColorFullTable` | returns base+offset or 0 when offset is 0; instance used for PAF1 entry table |
| `801C6A3C` | `J3D_OffsetToPtr_S16` | returns base+offset or 0 when offset is 0; instance used for s16 value tables (rotations, colours) |
| `801C6A54` | `J3D_OffsetToPtr_TransformFullTable` | returns base+offset or 0 when offset is 0; instance used for ANF1 entry table |
| `801C6A6C` | `J3DModelData_Clear` | zeroes the J3DModelData fields; also called by J3DModelLoader_Load |
| `801C6ADC` | `J3DModelData_Ctor` | sets __vt__12J3DModelData at +0xB0, initializes the sub-objects at +0x34 and +0x8C and clears the fields |
| `801C6BA0` | `J3DModelData_MakeHierarchy` | walks the INF1 hierarchy (jump table on node types 0x10/0x11/0x12) linking joints, materials and shapes |
| `801C71A4` | `J3DModel_Ctor` | sets __vt__8J3DModel at +0x9C, then J3DModel_Init and J3DModel_Setup; 25 game callers |
| `801C7254` | `J3DModel_Init` | clears the model, base scale 1.0 and PSMTXIdentity base matrix |
| `801C72FC` | `J3DModel_Setup` | allocates matrix buffers, material and shape packets and per-material display lists from the model data |
| `801C7594` | `J3DModel_CalcWeightEnvelopeMtx` | builds envelope matrices as weighted sums of joint matrices times inverse bind matrices (EVP1 data at +0x80/+0x84) |
| `801C7814` | `J3DModel_Calc` | per-frame model update: sets the J3D current model, runs the matrix calc and envelope/normal matrices; 20 game callers |
| `801C79F0` | `J3DModel_ViewCalc` | concatenates joint matrices with the view matrix and computes normal matrices for the draw |
| `801C7B34` | `J3DModel_CalcNrmMtx` | 3x3 inverse-transpose of each draw matrix (J3D_PSMtx34InvXposeTo33) |
| `801C7D34` | `J3DNode_GetType` | slot 0x20 of __vt__7J3DNode; returns NNON |
| `801C7D60` | `J3DAnmBase_CtorFrames` | sets __vt__10J3DAnmBase, frame 0.0 and the frame count |
| `801CA4EC` | `__dt__14J3DAnmColorKeyFv` | slot 0x08 of __vt__14J3DAnmColorKey; resets vtable to J3DAnmColorKey then J3DAnmColor |
| `801CA558` | `__dt__15J3DAnmColorFullFv` | slot 0x08 of __vt__15J3DAnmColorFull |
| `801CA5C4` | `__dt__16J3DAnmClusterKeyFv` | slot 0x08 of __vt__16J3DAnmClusterKey |
| `801CA630` | `__dt__17J3DAnmClusterFullFv` | slot 0x08 of __vt__17J3DAnmClusterFull |
| `801CA6CC` | `__dt__18J3DAnmTransformKeyFv` | slot 0x08 of __vt__18J3DAnmTransformKey |
| `801CA738` | `__dt__19J3DAnmTransformFullFv` | slot 0x08 of __vt__19J3DAnmTransformFull |
| `801CA7A4` | `J3DMatAnm_Init` | clears the 0xC0-byte material-animation block (colour, 10+20 texture-matrix, 8 texNo, TEV and konst slots; format_j3d_anim.md) |
| `801CA8BC` | `J3DMatAnm_Calc` | applies a material-animation block: texture SRT (J3DAnmTextureSRTKey_CalcTransform/CalcPostTransform), TEV and konst colours; called by J3DJoint_CalcIn/UpdateMaterials |
| `801CAB50` | `J3DDeform_CalcModel` | called by J3DModel_Calc; swaps the vertex buffers at +0x74/+0x78, runs the cluster deform and DCStoreRange |
| `801CAC28` | `J3DDeform_CalcCluster` | per-cluster loop calling J3DDeform_Deform with the cluster weights |
| `801CADAC` | `J3DDeform_Deform` | blends cluster key shapes by weight into positions/normals; normalizes the results |
| `801CB54C` | `J3DDeform_NormalizeVec` | normalizes a 3-float vector with frsqrte refinement (zero-length guard) |
| `801CB608` | `J3DDeform_NormalizeWeights` | divides n weights by their sum |
| `801CBBFC` | `J3DMtxCalcAnm_CalcJoint` | slot 0x0C of __vt__13J3DMtxCalcAnm; animated or rest transform of the joint passed to the J3DMtxCalc Calc slot |
| `801CBCE8` | `J3DMtxCalcBasic_Ctor` | sets __vt__15J3DMtxCalcBasic and the J3DMtxCalc virtual-base pointer (+0x50); called by J3DModelLoader_ReadINF1 and J3DMtxCalcAnm_Create |
| `801CBD30` | `J3DMtxCalcBasic_RecursiveCalc` | slot 0x10 of all J3DMtxCalc* vtables; walks the joint tree calling node slots 0x0C/0x10 and recursing into child (+0x10) and sibling (+0x14) |
| `801CBEEC` | `J3DMtxCalcBasic_RecursiveCalcMtxOnly` | slot 0x14 of all J3DMtxCalc* vtables; same walk using node slots 0x18/0x1C |
| `801CC0A8` | `J3DMtxCalcBasic_RecursiveUpdateMaterials` | slot 0x18 of all J3DMtxCalc* vtables; calls node slot 0x14 and recurses into child and sibling |
| `801CC124` | `J3DMtxCalcBasic_Calc` | slot 0x1C of __vt__15J3DMtxCalcBasic; joint matrix from J3D_MtxFromTransformInfoRT with scale, concatenated with the parent |
| `801CC310` | `J3DMtxCalcBasic_CalcJoint` | slot 0x20 of the non-animated calc vtables; passes the joint's rest transform (+0x1C) to the Calc slot |
| `801CC370` | `J3DMtxCalcSoftimage_Calc` | slot 0x1C of __vt__19J3DMtxCalcSoftimage; Softimage scale-compensation variant |
| `801CC5D4` | `J3DMtxCalcMaya_Calc` | slot 0x1C of __vt__14J3DMtxCalcMaya; Maya variant (uses the joint no-inherit-scale flag) |
| `801CCBD4` | `J3DJoint_Init` | called by J3DJointFactory_CreateJoint right after the J3DNode ctor; sets the default transform from 0x80391FF8, scale flag and bounding values |
| `801CCCC8` | `J3DJoint_AddMaterial` | pushes a material onto the joint material list at +0x60; called while building the hierarchy |
| `801CCCE8` | `J3DJoint_CalcIn` | slot 0x0C of __vt__8J3DJoint; saves the current-matrix pointer, calls the matrix calc (+0x58) Calc slot, then the joint materials (J3DMat_CalcTexMtx, J3DMat_MakeDisplayList) |
| `801CCECC` | `J3DJoint_CalcOut` | slot 0x10 of __vt__8J3DJoint; restores the J3D system matrix pointer saved at +0x5C |
| `801CCEF0` | `J3DJoint_CalcInMtxOnly` | slot 0x18 of __vt__8J3DJoint; matrix calc only |
| `801CCF70` | `J3DJoint_CalcOutMtxOnly` | slot 0x1C of __vt__8J3DJoint; restores the saved matrix pointer |
| `801CCF94` | `J3DJoint_UpdateMaterials` | slot 0x14 of __vt__8J3DJoint; material texture matrices and display lists for the joint material list (+0x60) |
| `801CD414` | `J3DMtxCalcAnm_CalcJoint_Thunk` | this-adjusting thunk in the J3DMtxCalc sub-vtable of __vt__13J3DMtxCalcAnm |
| `801CD428` | `J3DMtxCalcBasic_Calc_Thunk` | this-adjusting thunk in __vt__15J3DMtxCalcBasic |
| `801CD43C` | `J3DMtxCalcBasic_Init_Thunk` | this-adjusting thunk in the J3DMtxCalc sub-vtable of __vt__15J3DMtxCalcBasic; calls J3DMtxCalcBasic_Init |
| `801CD450` | `J3DMtxCalcSoftimage_Calc_Thunk` | this-adjusting thunk in __vt__19J3DMtxCalcSoftimage |
| `801CD464` | `J3DMtxCalcSoftimage_Init_Thunk` | this-adjusting thunk in __vt__19J3DMtxCalcSoftimage |
| `801CD478` | `J3DMtxCalcBasic_CalcJoint_Thunk` | this-adjusting thunk shared by the Basic/Softimage/Maya sub-vtables |
| `801CD48C` | `J3DMtxCalcMaya_Calc_Thunk` | this-adjusting thunk in __vt__14J3DMtxCalcMaya |
| `801CD4A0` | `J3DMtxCalcBasic_RecursiveUpdateMaterials_Thunk` | this-adjusting thunk shared by the Basic/Softimage/Maya sub-vtables |
| `801CD4B4` | `J3DMtxCalcBasic_RecursiveCalcMtxOnly_Thunk` | this-adjusting thunk shared by the Basic/Softimage/Maya sub-vtables |
| `801CD4C8` | `J3DMtxCalcBasic_RecursiveCalc_Thunk` | this-adjusting thunk shared by the Basic/Softimage/Maya sub-vtables |
| `801CD4DC` | `J3DMtxCalcMaya_Init_Thunk` | this-adjusting thunk in __vt__14J3DMtxCalcMaya |
| `801CD4F0` | `J3DMtxCalcBasicAnm_CalcJoint_Thunk` | this-adjusting thunk in the J3DMtxCalc sub-vtable of __vt__18J3DMtxCalcBasicAnm |
| `801CD504` | `J3DMtxCalcBasicAnm_Calc_Thunk` | this-adjusting thunk to J3DMtxCalcBasic_Calc |
| `801CD518` | `J3DMtxCalcBasicAnm_Init_Thunk` | this-adjusting thunk to J3DMtxCalcBasic_Init |
| `801CD52C` | `J3DMtxCalcBasicAnm_CalcJoint_ThunkAnm` | this-adjusting thunk in the J3DMtxCalcAnm sub-vtable of __vt__18J3DMtxCalcBasicAnm |
| `801CD534` | `J3DMtxCalcBasicAnm_Dtor_Thunk` | this-adjusting thunk to __dt__18J3DMtxCalcBasicAnmFv |
| `801CD53C` | `J3DMtxCalcSoftimageAnm_CalcJoint_Thunk` | this-adjusting thunk in the J3DMtxCalc sub-vtable |
| `801CD550` | `J3DMtxCalcSoftimageAnm_Calc_Thunk` | this-adjusting thunk to J3DMtxCalcSoftimage_Calc |
| `801CD564` | `J3DMtxCalcSoftimageAnm_Init_Thunk` | this-adjusting thunk to J3DMtxCalcSoftimage_Init |
| `801CD578` | `J3DMtxCalcSoftimageAnm_CalcJoint_ThunkAnm` | this-adjusting thunk in the J3DMtxCalcAnm sub-vtable |
| `801CD580` | `J3DMtxCalcSoftimageAnm_Dtor_Thunk` | this-adjusting thunk to __dt__22J3DMtxCalcSoftimageAnmFv |
| `801CD588` | `J3DMtxCalcMayaAnm_CalcJoint_Thunk` | this-adjusting thunk in the J3DMtxCalc sub-vtable |
| `801CD59C` | `J3DMtxCalcMayaAnm_Calc_Thunk` | this-adjusting thunk to J3DMtxCalcMaya_Calc |
| `801CD5B0` | `J3DMtxCalcAnmBase_RecursiveUpdateMaterials_Thunk` | this-adjusting thunk shared by the three *Anm sub-vtables |
| `801CD5C4` | `J3DMtxCalcAnmBase_RecursiveCalcMtxOnly_Thunk` | this-adjusting thunk shared by the three *Anm sub-vtables |
| `801CD5D8` | `J3DMtxCalcAnmBase_RecursiveCalc_Thunk` | this-adjusting thunk shared by the three *Anm sub-vtables |
| `801CD5EC` | `J3DMtxCalcMayaAnm_Init_Thunk` | this-adjusting thunk to J3DMtxCalcMaya_Init |
| `801CD600` | `J3DMtxCalcMayaAnm_CalcJoint_ThunkAnm` | this-adjusting thunk in the J3DMtxCalcAnm sub-vtable |
| `801CD608` | `J3DMtxCalcMayaAnm_Dtor_Thunk` | this-adjusting thunk to __dt__17J3DMtxCalcMayaAnmFv |
| `801CD690` | `J3DMtxCalcAnm_Ctor` | sets __vt__13J3DMtxCalcAnm and the J3DMtxCalc virtual base (+0x18), stores the animation pointer and weights 1.0 |
| `801CD6F4` | `J3DJoint_GetType` | slot 0x20 of __vt__8J3DJoint; returns NJNT |
| `801CD87C` | `J3DMtxCalcMayaAnm_CalcJoint` | slot 0x20 of __vt__17J3DMtxCalcMayaAnm; animated transform then Calc |
| `801CD96C` | `J3DMtxCalcSoftimage_Init` | slot 0x0C of __vt__19J3DMtxCalcSoftimage; PSMTXCopy of the root matrix |
| `801CD9BC` | `J3DMtxCalcSoftimageAnm_CalcJoint` | slot 0x20 of __vt__22J3DMtxCalcSoftimageAnm; animated transform then Calc |
| `801CDAAC` | `J3DMtxCalcBasic_Init` | slot 0x0C of __vt__15J3DMtxCalcBasic; stores the root scale and builds the scaled root matrix in the calc globals at 0x804C89B8 |
| `801CDBC4` | `J3DMtxCalcBasicAnm_CalcJoint` | slot 0x20 of __vt__18J3DMtxCalcBasicAnm; asks the attached animation (+0x58) for the transform, else uses the rest transform, then Calc |
| `801CDCB8` | `J3DNode_CalcIn` | slot 0x0C of __vt__7J3DNode (empty); J3DJoint override computes the joint matrix and updates its materials |
| `801CDCC8` | `J3DNode_EmptyVirtual08` | slot 0x08 of __vt__7J3DNode, inherited by J3DJoint (empty) |
| `801CDD3C` | `J3DNode_AppendChild` | sets child (+0x10) if empty, else walks siblings (+0x14) and appends |
| `801CDD70` | `J3D_InitSinCosTable` | allocates and fills the sin/cos lookup tables (0x804D94E8/0x804D94EC) and the angle shift used by the J3D matrix builders |
| `801CDFBC` | `JKRHeap_Ctor` | sets __vt__7JKRHeap, OSInitMutex, links into the parent heap tree, installs the default error handler JKRHeap_DefaultErrorHandler and root/current heap globals |
| `801CE1F4` | `JKRHeap_InitArena` | OSGetArenaLo/Hi, OSInitAlloc and OSSetArenaLo/Hi to claim the whole arena for the root heap |
| `801CE280` | `JKRHeap_SetSystemHeap` | swaps the heap pointer at 0x804D94F0 (read by JKRHeap_Ctor and JKRThread_Ctor) and returns the old one |
| `801CE290` | `JKRHeap_SetCurrentHeap` | swaps sCurrentHeap__7JKRHeap and returns the old one; 21 callers |
| `801CE2A0` | `JKRHeap_AllocFrom` | static alloc(size, align, heap): calls heap slot 0x0C, or the current heap when heap is 0 |
| `801CE318` | `JKRHeap_FreeFrom` | static free(ptr, heap): when heap is 0 finds the owning heap from the root, then calls its free slot |
| `801CE370` | `JKRHeap_FreeAll` | slot 0x14 of __vt__7JKRHeap; destroys every disposer on the list at +0x58 |
| `801CE3C0` | `JKRHeap_FindFromRoot` | JKRHeap_Find starting at sRootHeap__7JKRHeap |
| `801CE3FC` | `JKRHeap_Find` | recursive search of the heap tree for the heap whose [start,end] (+0x30/+0x34) contains a pointer |
| `801CE508` | `JKRHeap_DisposeRange` | walks the disposer list (+0x58) and destroys each disposer whose address lies in [start,end) |
| `801CE5AC` | `JKRHeap_DisposeBlock` | JKRHeap_DisposeRange(ptr, ptr+size); used by the ExpHeap free paths |
| `801CE5D4` | `JKRHeap_DisposeBetween` | JKRHeap_DisposeRange(start, end); used by JKRSolidHeap_FreeTail |
| `801CE5F4` | `JKRHeap_DisposeAll` | same disposer loop as JKRHeap_FreeAll; called from the ExpHeap and SolidHeap destructors |
| `801CE644` | `JKR_CopyWords` | copies (size+3)/4 words, unrolled by 8; used by the memory archive |
| `801CE6D0` | `JKRHeap_DefaultErrorHandler` | OSPanic("JKRHeap.cpp", 0x275, "abort"); installed by JKRHeap_Ctor |
| `801CE804` | `JKRHeap_AllocCurrent` | alloc(size, 4) on sCurrentHeap__7JKRHeap; 73 callers |
| `801CE84C` | `JKRHeap_AllocCurrentAligned` | alloc(size, align) on sCurrentHeap__7JKRHeap |
| `801CE898` | `JKRHeap_AllocOn` | alloc(size) on a given heap, falling back to the current heap |
| `801CE968` | `JKRHeap_Free` | finds the owning heap from the root and frees the pointer; 32 callers |
| `801CE9D4` | `JKRHeap_GetCurrentGroupId` | slot 0x3C of __vt__7JKRHeap; returns 0 |
| `801CE9DC` | `JKRExpHeap_CreateRoot` | creates the root JKRExpHeap over the arena (JKRHeap_InitArena) once |
| `801CEA5C` | `JKRExpHeap_Create` | allocates a child heap block from the parent (root by default) and constructs a JKRExpHeap in it |
| `801CEAF0` | `JKRExpHeap_Destroy` | destroys a JKRExpHeap and frees its block in the parent unless it is the root |
| `801CEB80` | `JKRExpHeap_Ctor` | JKRHeap_Ctor, __vt__10JKRExpHeap, one free block covering the heap (JKRExpHeapBlock_Init) |
| `801CEC90` | `JKRExpHeap_ChangeGroupId` | under the heap mutex sets the group byte +0x69 and returns the old value |
| `801CECE8` | `JKRExpHeap_Alloc` | slot 0x0C of __vt__10JKRExpHeap; chooses head or tail allocation from the sign of the alignment |
| `801CEE28` | `JKRExpHeap_AllocFromHeadAligned` | searches the free list (+0x74) for an aligned fit and splits it |
| `801CF10C` | `JKRExpHeap_AllocFromHead` | first fit from the head of the free list, 4-byte aligned |
| `801CF238` | `JKRExpHeap_AllocFromTailAligned` | searches from the free-list tail (+0x78) for an aligned fit |
| `801CF390` | `JKRExpHeap_AllocFromTail` | allocates from the tail of the last fitting free block |
| `801CF470` | `JKRExpHeap_FreeImpl` | slot 0x10 of __vt__10JKRExpHeap; range check, block header lookup and JKRExpHeapBlock_Free |
| `801CF4E4` | `JKRExpHeap_FreeGroup` | frees every used block (+0x7C list) whose group byte +3 matches |
| `801CF578` | `JKRExpHeap_FreeAll` | slot 0x14 of __vt__10JKRExpHeap; disposes and rebuilds one free block |
| `801CF5F4` | `JKRExpHeap_FreeTail` | slot 0x18 of __vt__10JKRExpHeap; frees used blocks flagged as tail allocations (bit 0x80) |
| `801CF684` | `JKRExpHeap_Resize` | slot 0x1C of __vt__10JKRExpHeap; grows into the following free block or shrinks a used block |
| `801CF844` | `JKRExpHeap_GetSize` | slot 0x20 of __vt__10JKRExpHeap; size from the block header |
| `801CF8CC` | `JKRExpHeap_GetFreeSize` | slot 0x24 of __vt__10JKRExpHeap; largest free block |
| `801CF938` | `JKRExpHeap_GetTotalFreeSize` | slot 0x28 of __vt__10JKRExpHeap; sum of free blocks |
| `801CF99C` | `JKRExpHeap_GetUsedSizeOfGroup` | sums used blocks whose group byte matches |
| `801CFA18` | `JKRExpHeap_Check` | slot 0x30 of __vt__10JKRExpHeap; validates the used and free lists, returns ok |
| `801CFB58` | `JKRExpHeap_AppendUsedList` | asserts ":::ERROR! appendUsedList" (JKRExpHeap.cpp) on a null block, links at the used-list tail |
| `801CFBF0` | `JKRExpHeap_SetFreeBlock` | links a block between prev and next on the free list (+0x74/+0x78) |
| `801CFC3C` | `JKRExpHeap_RemoveFreeBlock` | unlinks a block from the free list |
| `801CFC70` | `JKRExpHeap_RecycleFreeBlock` | returns a block to the free list, merging with neighbours |
| `801CFE58` | `JKRExpHeap_JoinTwoBlocks` | merges adjacent free blocks; asserts ":::: Bad Block" (JKRExpHeap.cpp) |
| `801CFF50` | `JKRExpHeap_Dump` | slot 0x34 of __vt__10JKRExpHeap; runs Check and walks the lists |
| `801D0084` | `JKRExpHeapBlock_Init` | writes the 0x10-byte header: magic HM (0x484D), flags, group, size, prev, next |
| `801D00A4` | `JKRExpHeapBlock_AllocFore` | splits a free block, keeping the front part |
| `801D00E8` | `JKRExpHeapBlock_AllocBack` | splits a free block, keeping the back part flagged 0x80 (tail) |
| `801D0140` | `JKRExpHeapBlock_Free` | unlinks from the used list (+0x7C/+0x80) and recycles the block |
| `801D01A0` | `JKRExpHeapBlock_GetHeader` | returns ptr-0x10 if the header magic is HM, else 0 |
| `801D01BC` | `JKRExpHeap_GetHeapType` | slot 0x2C of __vt__10JKRExpHeap; returns EXPH |
| `801D01D0` | `JKRExpHeap_GetCurrentGroupId` | slot 0x3C of __vt__10JKRExpHeap; returns the group byte +0x69 |
| `801D01D8` | `JKRSolidHeap_Create` | allocates a block from the parent (root by default) and constructs a JKRSolidHeap |
| `801D024C` | `JKRSolidHeap_Destroy` | destroys a JKRSolidHeap and frees its block in the parent |
| `801D02B4` | `JKRSolidHeap_Ctor` | JKRHeap_Ctor, __vt__12JKRSolidHeap, head/tail pointers from the heap range |
| `801D037C` | `JKRSolidHeap_AdjustSize` | under the mutex shrinks the heap to its used size and resizes the block in the parent |
| `801D0450` | `JKRSolidHeap_Alloc` | slot 0x0C of __vt__12JKRSolidHeap; head or tail by alignment sign |
| `801D0504` | `JKRSolidHeap_AllocFromHead` | bumps the head pointer (+0x6C) with alignment |
| `801D05A8` | `JKRSolidHeap_AllocFromTail` | lowers the tail pointer (+0x70) with alignment |
| `801D0644` | `JKRSolidHeap_FreeAll` | slot 0x14 of __vt__12JKRSolidHeap; disposes and resets head and tail |
| `801D06A4` | `JKRSolidHeap_FreeTail` | slot 0x18 of __vt__12JKRSolidHeap; disposes the tail region and resets the tail |
| `801D0730` | `JKRSolidHeap_Resize` | slot 0x1C of __vt__12JKRSolidHeap; returns -1 |
| `801D0738` | `JKRSolidHeap_GetSize` | slot 0x20 of __vt__12JKRSolidHeap; returns -1 |
| `801D0740` | `JKRSolidHeap_Check` | slot 0x30 of __vt__12JKRSolidHeap; checks head/tail against the heap range |
| `801D07BC` | `JKRSolidHeap_Dump` | slot 0x34 of __vt__12JKRSolidHeap; runs Check |
| `801D0814` | `JKRSolidHeap_GetTotalFreeSize` | slot 0x28 of __vt__12JKRSolidHeap; calls the GetFreeSize slot |
| `801D0840` | `JKRSolidHeap_GetHeapType` | slot 0x2C of __vt__12JKRSolidHeap; returns SLID |
| `801D084C` | `JKRDisposer_Ctor` | sets __vt__11JKRDisposer, finds the heap that owns the object and appends itself to its disposer list |
| `801D0948` | `JKRThread_Ctor` | JKRDisposer_Ctor, __vt__9JKRThread, allocates a stack, OSInitMessageQueue and OSCreateThread with the thread entry fn_801D0B50 |
| `801D0B50` | `JKRThread_Entry` | OSCreateThread entry passed by JKRThread_Ctor; calls the object's run slot (0x0C) |
| `801D0B7C` | `JKRThread_StaticInit` | static initializer (ctor table) that initialises the global thread JSUList at 0x804CAF34 and registers its destructor |
| `801D0BD0` | `JKRThread_ListDtor` | destructor registered by JKRThread_StaticInit: JSUList_Dtor and optional delete |
| `801D0C28` | `JKRThread_Run` | slot 0x0C of __vt__9JKRThread; base implementation returns 0 |
| `801D0C30` | `JKRAram_Create` | creates the JKRAram singleton (0x804D9520), the ARAM stream and decompressor threads, then OSResumeThread |
| `801D0CC0` | `JKRAram_Ctor` | JKRThread_Ctor, __vt__7JKRAram, ARInit/ARQInit/ARGetSize/ARAlloc and creates the JKRAramHeap |
| `801D0E7C` | `JKRAram_Run` | slot 0x0C of __vt__7JKRAram; thread loop receiving DMA commands and posting them |
| `801D0EE4` | `JKRAram_MainRamToAram` | asserts ":::address not 32Byte aligned." (JKRAram.cpp), allocates ARAM from the ARAM heap, optionally decodes Yay0 data, transfers by ARAM DMA |
| `801D114C` | `JKRAram_MainRamToAramBlock` | transfer into an existing JKRAramBlock (clamps size to the block), else JKRAram_MainRamToAram |
| `801D123C` | `JKRAram_AramToMainRam` | asserts 32-byte alignment (JKRAram.cpp); DMA from ARAM to main RAM with optional Yay0 decode; used by the ARAM archive loaders |
| `801D1534` | `JKRAram_Sync` | waits for an ARAM DMA command; panics "BAD SYNC. you'd set callback, but now call sync" when a callback was set |
| `801D15EC` | `JKRAram_StaticInit` | static initializer for the ARAM command JSUList at 0x804CAF4C |
| `801D1640` | `JKRAram_ListDtor` | destructor registered for the ARAM command lists: JSUList_Dtor and optional delete |
| `801D1698` | `JKRAramHeap_Ctor` | JKRDisposer_Ctor, __vt__11JKRAramHeap, OSInitMutex and the first free JKRAramBlock covering the ARAM range |
| `801D1824` | `JKRAramHeap_Alloc` | under the heap mutex allocates from head or tail depending on the mode argument |
| `801D18A4` | `JKRAramHeap_AllocFromHead` | first free JKRAramBlock large enough for the 32-byte-rounded size, split from its head |
| `801D1930` | `JKRAramHeap_AllocFromTail` | searches from the last block and splits from the tail |
| `801D19A8` | `JKRAramHeap_StaticInit` | static initializer for the ARAM block JSUList at 0x804CAF64 |
| `801D19FC` | `JKRAramHeap_ListDtor` | destructor registered by JKRAramHeap_StaticInit |
| `801D1A54` | `JKRAramBlock_Ctor` | sets __vt__12JKRAramBlock, JSULink_Ctor, stores address, size, free size, group and temporary flag |
| `801D1B7C` | `JKRAramBlock_AllocHead` | creates a new JKRAramBlock in this block's free space after its used part and inserts it into the list |
| `801D1C18` | `JKRAramBlock_AllocTail` | creates a new JKRAramBlock at the end of this block's free space |
| `801D1CBC` | `JKRAramPiece_Prepare` | allocates a 0x98-byte ARAM command (JKRAramCommand_Ctor) and fills direction, addresses, size and callback |
| `801D1D28` | `JKRAramPiece_Start` | wrapper around JKRAramPiece_PostRequest |
| `801D1D48` | `JKRAramPiece_OrderAsync` | under the mutex creates a command and sends it to the JKRAram thread message queue; tracks it in the command list when a callback is set |
| `801D1E1C` | `JKRAramPiece_WaitDone` | under the mutex receives from the command's message queue (+0x68), blocking or not, and unlinks it |
| `801D1EDC` | `JKRAramPiece_OrderSync` | sends a command to the JKRAram thread and blocks on its completion message |
| `801D1FF8` | `JKRAramPiece_PostRequest` | DCInvalidateRange or DCStoreRange then ARQPostRequest with JKRAramPiece_DoneCallback |
| `801D2070` | `JKRAramPiece_DoneCallback` | ARQ callback: invalidates the destination, forwards to the decompressor or sends the completion message |
| `801D2118` | `JKRAramCommand_Ctor` | initialises two JSULinks (+0x20, +0x30) and the completion message queue (+0x68) |
| `801D218C` | `JKRAramCommand_Dtor` | frees the command's buffers and unlinks it, optional delete |
| `801D2234` | `JKRAramPiece_StaticInit` | static initializer for the ARAM piece list at 0x804CAF7C |
| `801D2288` | `JKRAramStream_Create` | creates the JKRAramStream singleton (0x804D9528) with JKRAramStream_SetTransferBuffer |
| `801D22F4` | `JKRAramStream_Ctor` | JKRThread_Ctor, __vt__13JKRAramStream, OSResumeThread |
| `801D23B0` | `JKRAramStream_Run` | slot 0x0C of __vt__13JKRAramStream; receives stream commands and dispatches type 1 and 2 |
| `801D2418` | `JKRAramStream_ReadFromAram` | stream command type 1 handler; only returns 1 (stub) |
| `801D2420` | `JKRAramStream_WriteToAram` | reads a file stream in transfer-buffer chunks and sends each piece to ARAM by JKRAramPiece_OrderSync (JKRAramStream.cpp) |
| `801D25E0` | `JKRAramStream_SetTransferBuffer` | stores the 32-byte-aligned transfer buffer, size (default 0x8000) and heap |
| `801D2634` | `JSURandomInputStream_GetAvailable` | slot 0x0C of __vt__20JSURandomInputStream; length (slot 0x18) minus position (slot 0x1C) |
| `801D2690` | `JKRFileLoader_Ctor` | JKRDisposer_Ctor, __vt__13JKRFileLoader, JSULink to itself, clears name and mount count |
| `801D277C` | `JKRFileLoader_Unmount` | slot 0x0C of __vt__13JKRFileLoader; decrements the mount count (+0x34) and deletes the loader at 0 |
| `801D27CC` | `JKRFileLoader_GetGlbResourceByPath` | finds the mounted volume from the path and calls its get-resource-by-path slot |
| `801D2824` | `JKRFileLoader_GetGlbResource` | get resource by name from a given loader, or from each mounted volume in turn; 10 game callers |
| `801D28BC` | `JKRFileLoader_GetGlbResSize` | resource size from a given loader, or the first mounted volume that knows the pointer |
| `801D294C` | `JKRFileLoader_FindVolume` | parses the volume name out of a path and searches the volume list (0x804CAFAC) |
| `801D29D8` | `JKRFileLoader_FetchVolumeName` | copies the first path component (lower-cased) into a buffer and returns the rest of the path |
| `801D2AA0` | `JKRFileLoader_StaticInit` | static initializer for the volume JSUList at 0x804CAFAC |
| `801D2AF4` | `JKRFileLoader_VolumeListDtor` | destructor registered by JKRFileLoader_StaticInit |
| `801D2B4C` | `JKRArcFinder_Ctor` | sets __vt__12JKRArcFinder over a directory's file range and fetches the first entry |
| `801D2BE8` | `JKRArcFinder_FindNextFile` | slot 0x0C of __vt__12JKRArcFinder; advances the index and fills name/type info via JKRArchive_GetDirEntry |
| `801D2CA0` | `JKRDvdFinder_Dtor` | slot 0x08 of __vt__12JKRDvdFinder; DVDCloseDir and optional delete |
| `801D2D20` | `JKRDvdFinder_FindNextFile` | slot 0x0C of __vt__12JKRDvdFinder; DVDReadDir into the finder fields |
| `801D2DC8` | `JKRArcFinder_Dtor` | slot 0x08 of __vt__12JKRArcFinder; resets vtables and optional delete |
| `801D2E24` | `JKRArchive_FindMountedBuffer` | searches the volume list for a RARC archive mounted from the given buffer and bumps its mount count |
| `801D2E78` | `JKRMemArchive_Mount` | returns an already mounted archive for the buffer or allocates a 0x68-byte JKRMemArchive on the heap |
| `801D2F34` | `JKRArchive_ChangeDir` | slot 0x10 of __vt__10JKRArchive; resolves a directory path and stores it as the current directory (0x804D9538/0x804D9540) |
| `801D2FD4` | `JKRArchive_GetDirEntry` | fills a directory-entry record for a file index (name, flags, id) |
| `801D304C` | `JKRArchive_GetGlbResource` | get resource by type/name from a given archive or from every mounted RARC volume |
| `801D3104` | `JKRArchive_GetResourceByPath` | slot 0x14 of __vt__10JKRArchive; path lookup then the fetch-resource slot (0x3C) |
| `801D319C` | `JKRArchive_GetResourceByType` | slot 0x18 of __vt__10JKRArchive; lookup by type (???? wildcard) and name, then fetch-resource slot |
| `801D3220` | `JKRArchive_ReadResourceByType` | slot 0x20 of __vt__10JKRArchive; lookup by type/name then the fetch-into-buffer slot (0x40) |
| `801D32D0` | `JKRArchive_ReadResourceByPath` | slot 0x1C of __vt__10JKRArchive; path lookup then the fetch-into-buffer slot (0x40) |
| `801D3390` | `JKRArchive_RemoveResourceAll` | slot 0x24 of __vt__10JKRArchive; frees every loaded file buffer unless the archive is in memory |
| `801D3428` | `JKRArchive_RemoveResource` | slot 0x28 of __vt__10JKRArchive; finds the file by data pointer, clears it and frees the buffer |
| `801D3488` | `JKRArchive_DetachResource` | slot 0x2C of __vt__10JKRArchive; finds the file by data pointer and clears it without freeing |
| `801D34C4` | `JKRArchive_GetResSize` | slot 0x30 of __vt__10JKRArchive; size field of the file found by data pointer, -1 if none |
| `801D34F8` | `JKRArchive_CountFiles` | slot 0x34 of __vt__10JKRArchive; file count (+0xA) of the directory named by a path |
| `801D3570` | `JKRArchive_OpenFinder` | slot 0x38 of __vt__10JKRArchive; resolves a directory and allocates a JKRArcFinder over it |
| `801D3628` | `JKRArchive_CtorDefault` | JKRFileLoader_Ctor and __vt__10JKRArchive with no data |
| `801D3674` | `JKRArchive_Ctor` | JKRFileLoader_Ctor, __vt__10JKRArchive, mount mode, heap (found or current), entry, and sets the current directory if none |
| `801D3790` | `JKRArchive_FindDirectory` | walks a slash-separated path through the directory table using hashed names |
| `801D3950` | `JKRArchive_FindTypeResource` | searches the directory whose type matches for a file of the given name |
| `801D3A48` | `JKRArchive_FindFsResource` | resolves a path relative to a directory to a file entry |
| `801D3B4C` | `JKRArchive_FindIdxResource` | file entry by index, 0 when out of range |
| `801D3B74` | `JKRArchive_FindNameResource` | searches all file entries for a name (hash then strcmp) |
| `801D3C34` | `JKRArchive_FindPtrResource` | file entry whose loaded data pointer (+0x10) equals the argument |
| `801D3C68` | `JKRArchive_HashName` | builds a hashed name record (hash = hash*3 + lowercase char, length, up to 32 chars) |
| `801D3D08` | `JKRArchive_HashPathElement` | same hash as JKRArchive_HashName up to a delimiter; returns the rest of the path |
| `801D3DD8` | `JKRMemArchive_CtorDefault` | JKRArchive_CtorDefault then __vt__13JKRMemArchive |
| `801D3E14` | `JKRMemArchive_Ctor` | JKRArchive_Ctor, __vt__13JKRMemArchive, sets up from a RARC buffer, tags the volume RARC and prepends it to the volume list |
| `801D3F74` | `JKRMemArchive_MountBuffer` | fails if the buffer is already mounted; otherwise sets up from the buffer and adds the archive to the volume list |
| `801D4084` | `JKRMemArchive_SetupFromBuffer` | sets the header, info, directory, file, string table and data pointers (+0x5C..+0x60) from a RARC image and the owns-buffer flag |
| `801D4130` | `JKRMemArchive_FetchResource` | slot 0x3C of __vt__13JKRMemArchive; data pointer = archive data + file offset, size out |
| `801D4164` | `JKRMemArchive_FetchResourceToBuffer` | slot 0x40 of __vt__13JKRMemArchive; copies the file into a caller buffer with JKR_CopyWords |
| `801D4204` | `JKRMemArchive_RemoveResourceAll` | slot 0x24 of __vt__13JKRMemArchive; clears all file data pointers |
| `801D4254` | `JKRMemArchive_RemoveResource` | slot 0x28 of __vt__13JKRMemArchive; clears the data pointer of the file found by pointer |
| `801D4290` | `JKRDecomp_Create` | creates the JKRDecomp singleton (0x804D9548) |
| `801D42EC` | `JKRDecomp_Ctor` | JKRThread_Ctor, __vt__9JKRDecomp, OSResumeThread |
| `801D43A8` | `JKRDecomp_Run` | slot 0x0C of __vt__9JKRDecomp; receives decode commands, decodes and signals or chains an ARAM transfer |
| `801D4464` | `JKRDecomp_OrderAsync` | allocates a decode command (JKRDecompCommand_Ctor) and queues it |
| `801D44C4` | `JKRDecomp_SendCommand` | OSSendMessage of a command to the decompressor queue |
| `801D44F4` | `JKRDecomp_OrderSync` | queues a decode command and blocks on its completion message, then deletes it |
| `801D45A0` | `JKRDecomp_DecodeYay0` | Yay0 decoder: reads link/chunk offsets from the header and expands into the destination |
| `801D4798` | `JKRDecomp_IsYay0` | returns 1 when the buffer starts with Yay0 |
| `801D47D8` | `JKRDecompCommand_Ctor` | OSInitMessageQueue for the completion queue and clears the fields |
| `801D4828` | `JKRDecompCommand_Dtor` | optional delete |
| `801D4868` | `JSULink_Ctor` | stores the object pointer, clears list, prev and next |
| `801D4880` | `JSULink_Dtor` | removes the link from its list, optional delete; used by many JSystem destructors |
| `801D48E0` | `JSUList_Ctor` | initialises the list when the flag argument is set |
| `801D491C` | `JSUList_Dtor` | detaches all links, optional delete |
| `801D4984` | `JSUList_Init` | clears head, tail and count |
| `801D4998` | `JSUList_Append` | removes the link from any list then links it at the tail (+4) and increments the count |
| `801D4A54` | `JSUList_Prepend` | removes the link from any list then links it at the head (+0) |
| `801D4B10` | `JSUList_Insert` | inserts a link before another link (append or prepend at the ends) |
| `801D4CEC` | `JSUList_Remove` | unlinks a link from the list, fixing head/tail and the count |
| `801D4D9C` | `JSUInputStream_Dtor` | slot 0x08 of __vt__14JSUInputStream; resets __vt__14JSUInputStream/__vt__10JSUIosBase and optional delete |
| `801D4DF8` | `JSUInputStream_Read` | calls the read-data slot (0x14) and sets the error bit (+4 bit 0) on a short read; 15 callers |
| `801D4E50` | `JSUInputStream_ReadString` | reads a u16 length then up to bufsize-1 characters, NUL-terminates, skips the excess |
| `801D4F70` | `JSUInputStream_Skip` | slot 0x10 of __vt__14JSUInputStream; reads and discards bytes one at a time |
| `801D4FF8` | `JSURandomInputStream_Align` | rounds the current position (slot 0x1C) up to an alignment and seeks there |
| `801D5088` | `JSURandomInputStream_Skip` | slot 0x10 of __vt__20JSURandomInputStream; seek relative to the current position, error bit if short |
| `801D50E4` | `JSURandomInputStream_Peek` | reads data then seeks back to the original position |
| `801D51A0` | `JSURandomInputStream_Seek` | calls the seek-position slot (0x20) and clears the error bit |
| `801D51E4` | `JSUOutputStream_Dtor` | slot 0x08 of __vt__15JSUOutputStream; resets vtables and optional delete |
| `801D5240` | `JSUOutputStream_Skip` | slot 0x0C of __vt__15JSUOutputStream; writes a filler byte n times via the write-data slot |
| `801D52CC` | `JSURandomOutputStream_Seek` | slot 0x1C of __vt__21JSURandomOutputStream; calls the seek-position slot (0x24) and clears the error bit |
| `801D5310` | `JSURandomOutputStream_Dtor` | slot 0x08 of __vt__21JSURandomOutputStream; resets vtables and optional delete |
| `801D537C` | `JSURandomOutputStream_GetAvailable` | slot 0x20 of __vt__21JSURandomOutputStream; length minus position |
| `801D53D8` | `JSUMemoryInputStream_SetBuffer` | stores buffer pointer (+8), length (+0xC) and resets position (+0x10); 11 callers |
| `801D53EC` | `JSUMemoryInputStream_ReadData` | slot 0x14 of __vt__20JSUMemoryInputStream; memcpy clamped to the remaining length |
| `801D5464` | `JSUMemoryInputStream_SeekPos` | slot 0x20 of __vt__20JSUMemoryInputStream; seek from begin/current/end, clamped to the buffer |
| `801D54E0` | `JSUMemoryOutputStream_WriteData` | slot 0x10 of __vt__21JSUMemoryOutputStream; memcpy clamped to the remaining length |
| `801D5554` | `JSUMemoryOutputStream_SeekPos` | slot 0x24 of __vt__21JSUMemoryOutputStream; seek from begin/current/end, clamped |
| `801D55D0` | `JSUMemoryOutputStream_Dtor` | slot 0x08 of __vt__21JSUMemoryOutputStream; resets vtables, JSUOutputStream_Dtor, optional delete |
| `801D5644` | `JSUMemoryOutputStream_GetLength` | slot 0x14 of __vt__21JSUMemoryOutputStream; returns +0xC |
| `801D564C` | `JSUMemoryOutputStream_GetPosition` | slot 0x18 of __vt__21JSUMemoryOutputStream; returns +0x10 |
| `801D5654` | `JSUMemoryInputStream_GetLength` | slot 0x18 of __vt__20JSUMemoryInputStream; returns +0xC |
| `801D565C` | `JSUMemoryInputStream_GetPosition` | slot 0x1C of __vt__20JSUMemoryInputStream; returns +0x10 |
| `801D5664` | `JUTResReference_ReadFromStream` | reads a type byte, length byte and name from a stream into a reference record, then resolves it with JUTResReference_GetResource |
| `801D571C` | `JUTResReference_GetResource` | resolves a resource reference record by its type byte: 2 by name, 3 by path, 4 by archive (JKRFileLoader/JKRArchive global lookups) |
| `801D5794` | `JUTTexture_Dtor` | frees the owned palette/image (JKRHeap_Free) and optional delete; called by the J2DPicture and J2DWindow texture destructors |
| `801D5804` | `JUTTexture_StoreTIMG` | takes a BTI image header, creates or replaces its JUTPalette and initialises the GX texture object; 15 callers |
| `801D598C` | `JUTTexture_AttachPalette` | sets the texture's palette (or its own) and re-initialises the CI texture object |
| `801D59F8` | `JUTTexture_InitTexObj` | GXInitTexObj and GXInitTexObjLOD from the BTI header fields |
| `801D5AF4` | `JUTTexture_InitTexObjCI` | GXInitTexObjCI and GXInitTexObjLOD for colour-indexed images |
| `801D5C00` | `JUTTexture_Load` | loads the palette when present, then GXLoadTexObj |
| `801D5C50` | `JUTPalette_StoreTLUT` | asserts in "JUTPalette.cpp" on a bad TLUT, stores palette data and GXInitTlutObj |
| `801D5CE8` | `JUTPalette_Init` | stores TLUT name, format, count and data then GXInitTlutObj |
| `801D5D38` | `JUTPalette_Load` | GXLoadTlut when the palette has entries |
| `801D5D80` | `JUTNameTab_SetResource` | stores a name-table pointer, the string area after count*4+4 entries, and the count |
| `801D5DA4` | `JUTNameTab_GetIndex` | looks up a name by key code then strcmp; used by the J3D anim BindByName functions |
| `801D5E44` | `JUTNameTab_GetName` | returns the string for an index, 0 if out of range |
| `801D5E74` | `JUTNameTab_CalcKeyCode` | name hash: key = key*3 + char |
| `801D5EA4` | `JUTRect_Set` | stores x1, y1, x2, y2; 42 callers |
| `801D5EB8` | `JUTRect_Copy` | copies four words from another rectangle |
| `801D5EDC` | `JUTRect_Move` | adds dx to x1/x2 and dy to y1/y2 |
| `801D5F10` | `JUTRect_Intersect` | clips a rectangle to another (max of mins, min of maxes) and returns whether it is still valid |
| `801D5F90` | `JUTRect_MoveTo` | sets x1/y1 and keeps the width and height |
| `801D5FCC` | `JUTRect_Resize` | sets x2/y2 from x1/y1 plus width/height |
| `801D5FE8` | `JUTRect_AddEdges` | adds four deltas to x1, y1, x2 and y2 |
| `801D601C` | `JUTRect_Normalize` | swaps x1/x2 and y1/y2 so that x1<=x2, y1<=y2 |
| `801D6050` | `JUTRect_IsValid` | returns x1<x2 && y1<y2 |
| `801D6080` | `JUTFont_Ctor` | sets __vt__7JUTFont, clears state and sets all four gradient colours from one colour |
| `801D60F0` | `JUTFont_SetColor` | copies one colour into the four gradient colour fields (+0xC..+0x18) |
| `801D6114` | `JUTFont_SetGradColor` | top colour into +0xC/+0x10 and bottom colour into +0x14/+0x18 |
| `801D6138` | `JUTResFont_CtorDefault` | JUTFont_Ctor, __vt__10JUTResFont and cleared resource fields |
| `801D6198` | `JUTResFont_Ctor` | JUTFont_Ctor, __vt__10JUTResFont then JUTResFont_InitFromResource with a font resource and heap |
| `801D6214` | `JUTResFont_Dtor` | slot 0x08 of __vt__10JUTResFont; frees the owned memory blocks, optional delete |
| `801D62B0` | `JUTResFont_InitFromResource` | frees previous blocks then parses a BFN font resource; used by SystemFont_Init |
| `801D633C` | `JUTResFont_Setup` | counts the font blocks, allocates block pointer tables on the current heap and fills them |
| `801D63EC` | `JUTResFont_CountBlocks` | walks the font blocks counting INF1/WID1/GLY1/MAP1 by magic |
| `801D64AC` | `JUTResFont_SetBlocks` | walks the font blocks storing INF1/WID1/GLY1/MAP1 pointers and the code range |
| `801D65A8` | `JUTResFont_SetGX` | slot 0x0C of __vt__10JUTResFont; GX vertex format, one channel, one TEV stage, blend mode for text |
| `801D6680` | `JUTResFont_DrawChar` | slot 0x10 of __vt__10JUTResFont; loads the glyph texture and draws one textured quad with GXBegin |
| `801D6A9C` | `JUTFont_DrawString` | slot 0x14 of __vt__10JUTResFont; draws n characters through the draw-char slot, joining two-byte codes by the font-type slot, returns the width |
| `801D6BD0` | `JUTResFont_LoadFont` | converts a character to a glyph index and loads the glyph sheet texture |
| `801D6CDC` | `JUTResFont_GetWidthEntry` | slot 0x2C of __vt__10JUTResFont; finds the WID1 block covering the glyph and returns its width entry |
| `801D6D8C` | `JUTResFont_GetFontCode` | maps a character code to a glyph index through the MAP1 blocks (linear, Shift-JIS, table or map) |
| `801D6ECC` | `JUTResFont_LoadGlyphSheet` | GXInitTexObj/GXInitTexObjLOD/GXLoadTexObj for the GLY1 sheet that holds a glyph |
| `801D704C` | `JUTResFont_ConvertSjis` | converts a Shift-JIS code to a linear index (skips 0x7F and the lead-byte gaps) |
| `801D707C` | `JUTResFont_GetDescent` | slot 0x20 of __vt__10JUTResFont; INF1 +0xC |
| `801D7088` | `JUTResFont_GetHeight` | slot 0x24 of __vt__10JUTResFont; ascent slot + descent slot |
| `801D70E4` | `JUTResFont_GetAscent` | slot 0x1C of __vt__10JUTResFont; INF1 +0xA |
| `801D70F0` | `JUTResFont_GetWidth` | slot 0x28 of __vt__10JUTResFont; INF1 +0xE |
| `801D70FC` | `JUTResFont_GetFontType` | slot 0x30 of __vt__10JUTResFont; INF1 +0x8 (1-byte/2-byte encoding) |
| `801D7108` | `JUTResFont_GetLeading` | slot 0x18 of __vt__10JUTResFont; INF1 +0x10 |
| `801D7114` | `JUTDbPrint_Enter` | allocates a message record on the system heap with position, duration and text and links it into the list |
| `801D71B0` | `JUTDbPrint_Print` | printf-style: vsnprintf into a 256-byte buffer and JUTDbPrint_Enter; used by ParticleMgr_Update |
| `801D7298` | `JUTGamePad_Ctor` | JKRDisposer_Ctor, __vt__10JUTGamePad, clears buttons/stick/rumble, appends to the pad list and assigns a port |
| `801D7420` | `JUTGamePad_InitPadList` | initialises the static gamepad JSUList once (flag 0x804D9558) |
| `801D745C` | `JUTGamePad_Init` | PADSetSpec(5), PADInit and PADSetAnalogMode |
| `801D7494` | `JUTGamePad_Read` | PADRead and PADClamp, updates every pad in the list, handles reset and disconnected ports with PADReset |
| `801D7628` | `JUTGamePad_AssignPort` | assigns the first connected, unused port to the pad and resets its repeat settings and rumble |
| `801D76D4` | `JUTGamePad_Update` | updates the buttons, main stick, sub stick and rumble of one pad from the PAD status |
| `801D7858` | `JUTGamePadButton_Clear` | clears all button state fields |
| `801D7898` | `JUTGamePadButton_Update` | computes held, triggered, released and auto-repeat masks and analog values |
| `801D79EC` | `JUTGamePadStick_Clear` | zeroes x, y, magnitude and angle |
| `801D7A08` | `JUTGamePadStick_Update` | normalises the stick, computes magnitude and angle (atan2) and returns direction bits |
| `801D7BB0` | `JUTGamePadStick_GetDirectionBits` | derives up/down/left/right bits from the stick position thresholds |
| `801D7C5C` | `JUTGamePadRumble_Clear` | stops the motor hard and clears the rumble state of the pad's port |
| `801D7CC8` | `JUTGamePadRumble_StartMotor` | PADControlMotor(port, 1) when rumble is enabled for the port |
| `801D7D28` | `JUTGamePadRumble_StopMotor` | PADControlMotor(port, 0) when rumble is enabled for the port |
| `801D7D88` | `JUTGamePadRumble_StopMotorHard` | PADControlMotor(port, 2) when rumble is enabled for the port |
| `801D7DE8` | `JUTGamePadRumble_Update` | steps the rumble pattern and starts or stops the motor |
| `801D7FB4` | `JUTGamePadRumble_SetEnabled` | sets the rumble-enabled port mask and stops motors of disabled ports |
| `801D80B4` | `JUTGamePadButton_SetRepeat` | clears the repeat counters and stores repeat mask, delay and rate |
| `801D80D0` | `JUTGamePad_SetButtonRepeat` | stores repeat mask, delay and rate on the pad and on the static button record of its port |
| `801D811C` | `JUTGamePad_Recalibrate` | PADRecalibrate for the requested ports that are connected |
| `801D81DC` | `JUTGamePad_StaticInit` | static initializer for the pad list and the per-port button/stick arrays |
| `801D8288` | `JUTGamePad_ListDtor` | destructor registered by JUTGamePad_StaticInit |
| `801D82E0` | `JUTGamePadStick_Ctor` | array element constructor: zeroes the stick (same code as JUTGamePadStick_Clear) |
| `801D82FC` | `JUTGamePadButton_Ctor` | array element constructor: zeroes the buttons (same code as JUTGamePadButton_Clear) |
| `801D833C` | `JUTException_Create` | creates the JUTException thread singleton (0x804D9570) and resumes it |
| `801D83A0` | `JUTException_Run` | slot 0x0C of __vt__12JUTException; waits for an exception message, sets up a frame buffer and prints the context |
| `801D8448` | `JUTException_Ctor` | JKRThread_Ctor, __vt__12JUTException and OSSetErrorHandler for errors 2, 3, 5, 6, 7 |
| `801D84FC` | `JUTException_ErrorHandler` | OS error handler: enables FP, saves FPSCR and FPU context and sends the context to the exception thread |
| `801D8594` | `JUTException_ShowFloatPage` | prints FPRs for the paged crash screen (Nan/+Inf/-Inf/0.0 cases) |
| `801D8714` | `JUTException_ShowFloat` | prints all FPRs with F%02d formats, special-casing NaN/Inf/zero |
| `801D8BF8` | `JUTException_ShowStack` | prints "Address: Back Chain LR Save" and walks up to 16 stack frames |
| `801D8CC0` | `JUTException_ShowGPR` | prints R%02d register rows plus LR and CR |
| `801D8DB4` | `JUTException_ShowPage` | prints one page (context, GPR, float or stack) of the exception info; used by CrashScreen_Callback |
| `801D9160` | `JUTException_PrintContext` | prints the CONTEXT/SRR0/SRR1/DSISR/DAR/MSR/FPSCR header then GPRs, floats and stack |
| `801D93A0` | `JUTException_WaitMs` | busy-waits a number of milliseconds using OSGetTime and the bus clock |
| `801D9428` | `JUTException_CreateFrameBuffer` | places a frame buffer below the arena top, points the direct printer at it and VIConfigure/VISetNextFrameBuffer/VIFlush |
| `801D94EC` | `JUTException_SaveFPSCR` | mffs and stores the FPSCR |
| `801D9520` | `JUTException_SetUserCallback` | swaps the callback at 0x804D9574 that is sent with each exception message |
| `801D9530` | `JUTException_ClassifyFloat` | classifies a float: 1 NaN, 2 Inf, 3 normal, 4 zero, 5 denormal |
| `801D9598` | `JUTException_Dtor` | slot 0x08 of __vt__12JUTException; JKRThread destructor and optional delete |
| `801D9604` | `JUTDirectPrint_Create` | creates the direct-print singleton (0x804D9588) |
| `801D9654` | `JUTDirectPrint_Ctor` | JUTDirectPrint_ChangeFrameBuffer(0, 0, 0) |
| `801D9690` | `JUTDirectPrint_EraseRect` | darkens a rectangle of the YUV frame buffer (halves luma and chroma) |
| `801D9920` | `JUTDirectPrint_DrawChar` | draws a 5x7 glyph from the built-in font tables into the frame buffer |
| `801D9C2C` | `JUTDirectPrint_ChangeFrameBuffer` | stores the frame buffer, width, height, 16-aligned stride and buffer size |
| `801D9C60` | `JUTDirectPrint_PrintfBoxed` | vsnprintf, erases a background box, draws the characters and DCFlushRange; used by CrashScreen_Callback |
| `801D9DF4` | `JUTDirectPrint_Printf` | vsnprintf, draws the characters (newline/tab handling) into the frame buffer and DCFlushRange |

</details>

## Data objects, by usage

Descriptive names (ours, not the original names) for data objects, from how
the code uses them: buffers passed to SDK calls (OSCreateThread stacks,
CARD/DVD buffers), tables whose values were checked (sine, atan, log,
reciprocal, note pitch), and structures whose stride and fields were read in
their users. `*_StateTable` objects are the 0x1C-byte {state id, enter
handler, exec handler} tables the `_EnterState`/`_ExecState` functions
search; for 17 of them the object also holds other data after the table.

Also corrected: `NoiseBytes_Buffer` and `StereoStream_Work` absorbed labels
that came from coincidental values in image data, and the old
`lbl_8049A448` was split into `AudioSeq_RootTracks` (16 pointers) and
`AudioSeq_TrackRecords` (256 records of 0x40 bytes).

221 names.

<details><summary>Table</summary>

| Label | Name | Evidence |
|---|---|---|
| `lbl_8020D738` | `KeyLink_luige` | 141 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character luige (0); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020E470` | `KeyLink_vhead` | 24 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character vhead (1); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020E6B0` | `KeyLink_wplight` | 23 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character wplight (2); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020ECC8` | `KeyLink_wpwater` | 23 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character wpwater (18); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020EEF0` | `KeyLink_wpair` | 23 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character wpair (19); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020F448` | `KeyLink_obake01` | 16 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character obake01 (25); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020F5C8` | `KeyLink_obake02` | 18 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character obake02 (26); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020F778` | `KeyLink_obake03` | 18 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character obake03 (27); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020F928` | `KeyLink_obake04` | 12 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character obake04 (28); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020FA48` | `KeyLink_topoo` | 14 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character topoo (29); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020FB98` | `KeyLink_demobak1` | 12 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character demobak1 (30); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020FCB8` | `KeyLink_skul` | 11 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character skul (31); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_8020FE68` | `KeyLink_heypo` | 12 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character heypo (33); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210030` | `KeyLink_pianist` | 11 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character pianist (35); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210138` | `KeyLink_baby` | 39 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character baby (36); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_802104F8` | `KeyLink_moku` | 13 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character moku (38); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210660` | `KeyLink_tenjyo` | 11 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character tenjyo (41); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210A50` | `KeyLink_eater` | 17 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character eater (47); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210BE8` | `KeyLink_fat` | 10 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character fat (48); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210CD8` | `KeyLink_gaka` | 18 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character gaka (49); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210E88` | `KeyLink_boy` | 15 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character boy (50); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80210FF0` | `KeyLink_builder` | 16 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character builder (51); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80211170` | `KeyLink_hustler` | 13 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character hustler (52); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80211710` | `KeyLink_doll` | 12 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character doll (71); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80211830` | `KeyLink_lohakase` | 11 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character lohakase (72); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80211B60` | `KeyLink_dog` | 14 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character dog (80); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80212538` | `KeyLink_bmario` | 116 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character bmario (119); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80213048` | `KeyLink_uranai` | 9 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character uranai (121); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_802132B8` | `KeyLink_dancer` | 11 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character dancer (128); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_802133C0` | `KeyLink_shadow` | 9 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character shadow (129); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80213690` | `KeyLink_yukiyama` | 13 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character yukiyama (134); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80213AF8` | `KeyLink_telesa2` | 11 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character telesa2 (145); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80213C18` | `KeyLink_dancer2` | 12 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character dancer2 (147); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80213D50` | `KeyLink_kopahead` | 24 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character kopahead (149); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80213F90` | `KeyLink_kopabody` | 25 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character kopabody (150); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80215778` | `KeyLink_ltelesa` | 12 0x18-byte per-key records {+4 txp index, +0x10 clk index, ...} that KeyLink_ByChar points to for character ltelesa (258); Character_ApplyAction feeds the fields to ObjArc_GetTxp/ObjArc_GetClk when the motion changes |
| `lbl_80215910` | `KeyLink_ByChar` | 262 {count, table pointer} pairs indexed by the character-archive index (counts equal each CharArc_Table key count, e.g. 0x8D for luige); fn_80188480..KeyLink_GetBasIndex return words +0..+0x14 of the 0x18-byte record for key k, which Character_ApplyAction passes to ObjArc_GetC |
| `lbl_80217860` | `CType_ClassTable` | 256 character-class bytes (0x01 for control codes, 0x02 for 0x09-0x0D, other values for digits/letters/punctuation) read by parse_format_80204AE8 and MSLInternal_StrToULongScan for digit/space tests. |
| `lbl_80217960` | `CType_ToLowerTable` | 256-byte identity map with A-Z replaced by a-z, indexed by tolower (tolower). |
| `lbl_80217A60` | `CType_ToUpperTable` | 256-byte identity map with a-z replaced by A-Z, indexed by toupper (toupper). |
| `lbl_80217C38` | `Math_LogTable129` | 129 floats equal to ln(1+i/128) (verified to 3e-8), indexed by fn_802065F0 and fma'd into the result. |
| `lbl_80217E3C` | `Math_RecipTable129` | 129 floats equal to 1/(1+i/128) (verified to 3e-8), indexed by fn_802065F0 (a log routine) together with Math_LogTable129. |
| `lbl_80218238` | `SinTableS16` | 1024 floats equal to sin(i*2pi/4096) (verified), immediately followed by CosTableS16 so sin lookups of (angle>>4)&0xFFF read on into it; used by Quat_FromAngleY etc. |
| `lbl_80219238` | `CosTableS16` | 4096 floats equal to cos(i*2pi/4096) (verified, max err 1.8e-5); indexed with (angle>>4)&0xFFF in Quat_FromAngleY, Mtx_MakeRT_S16 etc.; it is also the tail of SinTableS16 (sin(i*2pi/4096) holds for 5120 entries from 0x80218238). |
| `lbl_8021D238` | `AtanTableS16` | 1025 halfwords equal to round(atan(i/1024)*32768/pi) (0..8192, verified within 0.5) plus 3 pad halfwords, read by Math_Atan2S16. |
| `lbl_802FF3B8` | `Light_IdMaskTable` | starts with the eight GX light-id masks 1,2,4,...,0x80 that fn_80015F6C and the other lighting functions index (i*4) to pass to GXLoadLightObjImm; the 0x18C-byte object continues with other lighting constants. |
| `lbl_803021A0` | `MapData_Map2RoomRecords` | 74 0x30-byte room records (count byte 0x4A of descriptor lbl_8030377C, entry 2 of the map-descriptor table 0x802FF218) with s32 bounds such as -4150..-2575; fn_800122BC copies descriptor+0x14 to 0x804D8170, the array Room_FindAtPos scans with stride 0x30. |
| `lbl_80335D60` | `SaveFile_BannerIcons` | 0x1C00-byte banner/icon image that DataSelect code (DataSelect_EraseSlot/DataSelect_CopySlot) passes to SaveMgr_EraseSlot/SaveMgr_SaveGame, and SaveFile_SetComment memcpys to the start of the card file (MemCard_SetFileStatus puts the comment at 0x1C00). |
| `lbl_80339C6C` | `EvtScr_TagNames` | the 131 32-byte event-script tag names ("WINDOW", "SAY", ... "END") strcmp'd by EvtScr_FindNextTag, EvtScr_RunActorCommand and EvtScr_Interpret (event_scripts.md); the object has 0x18 trailing bytes before the next jump table. |
| `lbl_8033AEB0` | `EvtScr_TagJumpTable` | 131-entry jump table (0x20C bytes) selecting EvtScr_Interpret's handler by tag-name index (event_scripts.md). |
| `lbl_8033B590` | `ObjType_Table` | the 381-entry, 0x1C-byte object-type table documented in object_table.md; ObjType_GetName returns an entry's name pointer. |
| `lbl_8033E39C` | `MotionTbl_luige` | motion table of 160 0x20-byte entries {key index, ..., float, name ptr; first name "DEFAULT"} that MotionTbl_ByObjType points to for object type luige (0), waluige (1); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8033F838` | `MotionTbl_vhead` | motion table of 22 0x20-byte entries {key index, ..., float, name ptr; first name "BACK_VHD"} that MotionTbl_ByObjType points to for object type vhead (6), bvhead (182); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8033FAF8` | `MotionTbl_wplight` | motion table of 20 0x20-byte entries {key index, ..., float, name ptr; first name "BACK_VHD"} that MotionTbl_ByObjType points to for object type wplight (7), bwplight (183); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8033FDC0` | `MotionTbl_vbody` | motion table of 8 0x20-byte entries {key index, ..., float, name ptr; first name "C_ED_VBY"} that MotionTbl_ByObjType points to for object type vbody (5), bvbody (181); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034032C` | `MotionTbl_wpwater` | motion table of 20 0x20-byte entries {key index, ..., float, name ptr; first name "BACK_VHD"} that MotionTbl_ByObjType points to for object type wpwater (8), bwpwater (184); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803405AC` | `MotionTbl_wpair` | motion table of 20 0x20-byte entries {key index, ..., float, name ptr; first name "BACK_VHD"} that MotionTbl_ByObjType points to for object type wpair (9), bwpair (185); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034082C` | `MotionTbl_dluige01` | motion table of 8 0x20-byte entries {key index, ..., float, name ptr; first name "DEFAULT"} that MotionTbl_ByObjType points to for object type dluige01 (2); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803409F8` | `MotionTbl_dluige03` | motion table of 9 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type dluige03 (4); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80340B18` | `MotionTbl_dhakase` | motion table of 8 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type dhakase (40); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80340CE8` | `MotionTbl_yapoo1` | motion table of 16 0x20-byte entries {key index, ..., float, name ptr; first name "WAIT"} that MotionTbl_ByObjType points to for object type yapoo1 (11), yapoo2 (12), mgyapoo1 (76), iyapoo1 (239) and 19 more; MotionTbl_GetKeyIndex returns entry[m].word0, used as an inde |
| `lbl_80340EE8` | `MotionTbl_mapoo1` | motion table of 17 0x20-byte entries {key index, ..., float, name ptr; first name "WAIT"} that MotionTbl_ByObjType points to for object type mapoo1 (16), mapoo2 (17); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80341108` | `MotionTbl_mopoo1` | motion table of 18 0x20-byte entries {key index, ..., float, name ptr; first name "WAIT"} that MotionTbl_ByObjType points to for object type mopoo1 (18), mopoo2 (19); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80341348` | `MotionTbl_putcher1` | motion table of 12 0x20-byte entries {key index, ..., float, name ptr; first name "NONE"} that MotionTbl_ByObjType points to for object type putcher1 (24); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803414C8` | `MotionTbl_topoo1` | motion table of 15 0x20-byte entries {key index, ..., float, name ptr; first name "WAIT"} that MotionTbl_ByObjType points to for object type topoo1 (20), topoo2 (21), topoo3 (22), topoo4 (23); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the chara |
| `lbl_803416CC` | `MotionTbl_demobak1` | motion table of 11 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type demobak1 (60); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034182C` | `MotionTbl_skul` | motion table of 13 0x20-byte entries {key index, ..., float, name ptr; first name "NONE"} that MotionTbl_ByObjType points to for object type skul (13), eskul (175); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803419E4` | `MotionTbl_tubone` | motion table of 11 0x20-byte entries {key index, ..., float, name ptr; first name "SYUTUGEN"} that MotionTbl_ByObjType points to for object type tubone (36), htubone (37); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80341B44` | `MotionTbl_heypo1` | motion table of 11 0x20-byte entries {key index, ..., float, name ptr; first name "NONE"} that MotionTbl_ByObjType points to for object type heypo1 (25), heypo2 (26), heypo3 (27), heypo4 (28) and 4 more; MotionTbl_GetKeyIndex returns entry[m].word0, used as an index int |
| `lbl_80341CB0` | `MotionTbl_situji` | motion table of 8 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type situji (14); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80341DB0` | `MotionTbl_pianist` | motion table of 12 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type pianist (38); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034204C` | `MotionTbl_baby` | motion table of 41 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type baby (63), bbaby (64); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803425CC` | `MotionTbl_moku` | motion table of 13 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type moku (66), moku2 (67); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034282C` | `MotionTbl_tenjyo` | motion table of 10 0x20-byte entries {key index, ..., float, name ptr; first name "NONE"} that MotionTbl_ByObjType points to for object type tenjyo (33), tenjyo2 (34); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034296C` | `MotionTbl_banaoba` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NONE"} that MotionTbl_ByObjType points to for object type banaoba (35); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80342BAC` | `MotionTbl_mother` | motion table of 8 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type mother (47); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80342CB8` | `MotionTbl_obaasan` | motion table of 12 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type obaasan (48); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80342E44` | `MotionTbl_eater` | motion table of 12 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type eater (44); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80342FC4` | `MotionTbl_fat` | motion table of 9 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type fat (45); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80343114` | `MotionTbl_gaka` | motion table of 25 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type gaka (53); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034344C` | `MotionTbl_boy` | motion table of 18 0x20-byte entries {key index, ..., float, name ptr; first name "WAIT"} that MotionTbl_ByObjType points to for object type boy (49), boy2 (50), dboy (51), dboy2 (52); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key |
| `lbl_803436A4` | `MotionTbl_builder` | motion table of 23 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type builder (54); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80343984` | `MotionTbl_hustler` | motion table of 14 0x20-byte entries {key index, ..., float, name ptr; first name "WAIT"} that MotionTbl_ByObjType points to for object type hustler (55); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80343B44` | `MotionTbl_waiter` | motion table of 8 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type waiter (56); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array; 8 entries = 0x100 byte |
| `lbl_80343EC4` | `MotionTbl_kiarm` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kiarm (77); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80343FA4` | `MotionTbl_kiashuk` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kiashuk (78); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80344104` | `MotionTbl_kifuta` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kifuta (80); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80344264` | `MotionTbl_kitv` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kitv (82); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80344384` | `MotionTbl_doll1` | motion table of 14 0x20-byte entries {key index, ..., float, name ptr; first name "STOP"} that MotionTbl_ByObjType points to for object type doll1 (57), doll2 (58), doll3 (59); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80344544` | `MotionTbl_lohakase` | motion table of 9 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type lohakase (39); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803446F4` | `MotionTbl_kun01` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kun01 (84); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80344804` | `MotionTbl_kun02` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kun02 (85); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80344AC0` | `MotionTbl_dog01` | motion table of 19 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type dog01 (120); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array; 19 entries = 0x260 by |
| `lbl_80345740` | `MotionTbl_girl` | motion table of 7 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type girl (173); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80345A0C` | `MotionTbl_bmario` | motion table of 117 0x20-byte entries {key index, ..., float, name ptr; first name "DEFAULT"} that MotionTbl_ByObjType points to for object type bmario (179); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803468CC` | `MotionTbl_uranai` | motion table of 12 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type uranai (186); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80346A58` | `MotionTbl_denwa` | motion table of 11 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type denwa (187); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80346D1C` | `MotionTbl_dancer` | motion table of 12 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type dancer (210); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array; 12 entries = 0x180 b |
| `lbl_80346FBC` | `MotionTbl_bfire` | motion table of 8 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type bfire (213); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803470C8` | `MotionTbl_bshadow` | motion table of 10 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type bshadow (211); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80347208` | `MotionTbl_bshadow2` | motion table of 10 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type bshadow2 (212); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803473C8` | `MotionTbl_snowman` | motion table of 9 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type snowman (217); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80347888` | `MotionTbl_bmtelesa` | motion table of 9 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type bmtelesa (214), demotele (274), demotel2 (276); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the characte |
| `lbl_803479B4` | `MotionTbl_telesa1` | motion table of 10 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type telesa1 (75), btelesa (220); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80347B14` | `MotionTbl_dancer2` | motion table of 12 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type dancer2 (209); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_80347D68` | `MotionTbl_kopahead` | motion table of 27 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kopahead (229); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_803480EC` | `MotionTbl_kopabody` | motion table of 27 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kopabody (230); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034A4C4` | `MotionTbl_kptelesa` | motion table of 11 0x20-byte entries {key index, ..., float, name ptr; first name "NORMAL"} that MotionTbl_ByObjType points to for object type kptelesa (221), dltelesa (275); MotionTbl_GetKeyIndex returns entry[m].word0, used as an index into the character key array |
| `lbl_8034A6C4` | `MotionTbl_ByObjType` | 381 {count, table pointer} pairs indexed by object type (MotionTbl_GetKeyIndex..MotionTbl_FindByName do base[type*8+4][m*0x20] lookups), pointing at per-character 0x20-byte motion tables such as MotionTbl_luige; one trailing zero word. |
| `lbl_8034B658` | `AIShower_StateTable` | AIShower_EnterState and AIShower_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 8 states |
| `lbl_8034BC58` | `AIFire_StateTable` | AIFire_EnterState and AIFire_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 9 states |
| `lbl_8034C038` | `AIShadow_StateTable` | AIShadow_EnterState and AIShadow_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 10 states |
| `lbl_8034C938` | `AISnowman_StateTable` | AISnowman_EnterState and AISnowman_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 11 states |
| `lbl_8034E46C` | `CharArc_Table` | 0x34-byte character archive entries starting with the path ("/model/luige.szp", "/model/vhead.szp", ...), key count at +0xC and key-pointer array at +0x10; indexed with mulli 0x34 by CharArc_Load/CharArc_ExistsAsArc/fn_80067F10; the last 0xC bytes (0.75f, 0.3f |
| `lbl_803571E8` | `KtEnBaby_StateTable` | KtEnBaby_EnterState and KtEnBaby_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 23 states |
| `lbl_80357848` | `KtEnMoku_StateTable` | KtEnMoku_EnterState and KtEnMoku_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 11 states |
| `lbl_80357EA0` | `KtEnBabyball_StateTable` | KtEnBabyball_EnterState and KtEnBabyball_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 9 states |
| `lbl_80358460` | `KtEnKoopa_StateTable` | KtEnKoopa_EnterState searches it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 28 states |
| `lbl_80358D20` | `KtEnKoopahead_StateTable` | KtEnKoopahead_EnterState and KtEnKoopahead_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 10 states |
| `lbl_8035AD38` | `EnHeyMask_StateTable` | EnHeyMask_EnterState and EnHeyMask_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 6 states; the table is only the first 0xA8 bytes, the rest of the 0xF8-byte object is other data |
| `lbl_8035B3D0` | `EnGhostA_StateTable` | EnGhostA_EnterState and EnGhostA_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 12 states; the table is only the first 0x150 bytes, the rest of the 0x17C-byte object is other data |
| `lbl_8035C4D8` | `EnPianist_StateTable` | EnPianist_EnterState and EnPianist_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 10 states |
| `lbl_8035D048` | `EnKarakuri_StateTable` | EnKarakuri_EnterState and EnKarakuri_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 8 states |
| `lbl_8035EC80` | `EnFrightenBase_StateTable` | EnFrightenBase_EnterState and EnFrightenBase_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 7 states; the table is only the first 0xC4 bytes, the rest of the 0xD4-byte object is other data |
| `lbl_8035F970` | `EnTree_StateTable` | EnTree_EnterState and EnTree_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 5 states; the table is only the first 0x8C bytes, the rest of the 0xD4-byte object is other data |
| `lbl_803624C0` | `EnAtkActionBase_StateTable` | EnAtkActionBase_EnterState and EnAtkActionBase_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 2 states; the table is only the first 0x38 bytes, the rest of the 0xDC-byte object is other data |
| `lbl_80362EA8` | `EnAtkSpearBase_StateTable` | EnAtkSpearBase_EnterState and EnAtkSpearBase_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 5 states; the table is only the first 0x8C bytes, the rest of the 0x1B8-byte object is other data |
| `lbl_80364258` | `ObjType_CallbackTable` | 381 16-byte entries indexed by object type: fn_800DAC14 calls word 0 for the type at actor->+0x808->+0x3C, fn_800DB034 calls word 2, fn_800DAC54/fn_800DAC6C return words 1 and 3. |
| `lbl_80366FE0` | `AEnBeam1_StateTable` | AEnBeam1_EnterState and AEnBeam1_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 6 states; the table is only the first 0xA8 bytes, the rest of the 0x180-byte object is other data |
| `lbl_80367DA8` | `AEnSimple1_StateTable` | AEnSimple1_EnterState and AEnSimple1_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 4 states; the table is only the first 0x70 bytes, the rest of the 0xE8-byte object is other data |
| `lbl_80368420` | `AEnAtUpper_StateTable` | AEnAtUpper_EnterState and AEnAtUpper_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 9 states; the table is only the first 0xFC bytes, the rest of the 0x158-byte object is other data |
| `lbl_80368838` | `AEnAtThrow_StateTable` | AEnAtThrow_EnterState and AEnAtThrow_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 7 states; the table is only the first 0xC4 bytes, the rest of the 0xEC-byte object is other data |
| `lbl_80368BD8` | `AEnAtSkull_StateTable` | AEnAtSkull_EnterState and AEnAtSkull_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 6 states; the table is only the first 0xA8 bytes, the rest of the 0xD0-byte object is other data |
| `lbl_80368F58` | `AEnAtCar_StateTable` | AEnAtCar_EnterState and AEnAtCar_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 6 states; the table is only the first 0xA8 bytes, the rest of the 0xD0-byte object is other data |
| `lbl_80369358` | `AEnAtPlane_StateTable` | AEnAtPlane_EnterState and AEnAtPlane_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 7 states; the table is only the first 0xC4 bytes, the rest of the 0xEC-byte object is other data |
| `lbl_803697F0` | `AEnHustler_StateTable` | AEnHustler_EnterState and AEnHustler_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 12 states |
| `lbl_80369D54` | `AEnFamily_StateTable` | AEnFamily_EnterState and AEnFamily_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 18 states |
| `lbl_8036A6F0` | `AEnDog_StateTable` | AEnDog_EnterState and AEnDog_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 20 states |
| `lbl_8036B830` | `AEnTwins_StateTable` | AEnTwins_EnterState and AEnTwins_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 11 states |
| `lbl_8036C020` | `AEnBuilder_StateTable` | AEnBuilder_EnterState searches it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 15 states |
| `lbl_803782F0` | `SaEnTelesa_StateTable` | SaEnTelesa_EnterState and SaEnTelesa_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 10 states; the table is only the first 0x118 bytes, the rest of the 0x194-byte object is other data |
| `lbl_80378CD8` | `SaEnBossTelesa_StateTable` | SaEnBossTelesa_EnterState and SaEnBossTelesa_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 15 states |
| `lbl_803792D0` | `SaEnBossMiniTelesa_StateTable` | SaEnBossMiniTelesa_EnterState and SaEnBossMiniTelesa_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 14 states; the table is only the first 0x188 bytes, the rest of the 0x194-byte object is other da |
| `lbl_80379D18` | `SaEnDancer_StateTable` | SaEnDancer_EnterState and SaEnDancer_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 15 states |
| `lbl_8037A424` | `SaEnSituji_StateTable` | SaEnSituji_EnterState and SaEnSituji_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 11 states; the table is only the first 0x134 bytes, the rest of the 0x140-byte object is other data |
| `lbl_8037A9C8` | `SaEnCook_StateTable` | SaEnCook_EnterState and SaEnCook_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 10 states |
| `lbl_8037AE28` | `SaEnEater_StateTable` | SaEnEater_EnterState and SaEnEater_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 13 states; the table is only the first 0x16C bytes, the rest of the 0x18C-byte object is other data |
| `lbl_8037BC28` | `SaEnWaiter_StateTable` | SaEnWaiter_EnterState and SaEnWaiter_ExecState search it for the state id at +0xE in 0x1C-byte entries {u16 id; PTMF enter @+4; PTMF exec @+0x10}, 8 states |
| `lbl_80389B68` | `ObjArc_SlotTable` | 262 0x40-byte object-archive slots (geb +0x0C, pth +0x10/+0x14, txp +0x20/+0x24, tmb +0x28/+0x2C, clk +0x30/+0x34, bas +0x38/+0x3C count/array pairs) filled by ObjArc_Load* and read by ObjArc_Get*. |
| `lbl_8038E728` | `Sound_SeIdTable` | 227 words (0x0000xxxx sound ids such as 0x1827, 0x2850) that Sound_PlaySe and Sound_StopSe index with the game's sound-effect number (index*4). |
| `lbl_8038EAB4` | `Sound_BgmIdTable` | 54 words (0x8000001B, 0x8000001A, ...) that Sound_PlayBgm indexes with the game's music number (index*4). |
| `lbl_8038F340` | `AudioDsp_Microcode` | 0x17E0 bytes of DSP code (starts 029F 0010, a DSP jump) whose address and size AudioDsp_Boot puts in the DSP task descriptor. |
| `lbl_80390C20` | `AudioDsp_FilterWaveTable` | 0x400-byte s16 table passed to the DSP by AudioDsp_SendChannelTable (AudioDsp_SendCmd81): 64 rows of 4 interpolation taps summing to ~32768, then a 64-sample sine and a 64-sample triangle wave, then mostly zeros. |
| `lbl_80391020` | `AudioSeq_NotePitchTable` | 128 floats equal to 2^((n-60)/12) (verified to 2e-5), indexed by note number in AudioSeq_CalcPitchRatio and AudioCh_GlideToNote. |
| `lbl_80391344` | `AudioSeq_CmdArgFormats` | 64 4-byte records {u16 operand count, u16 operand types} indexed by command byte 0xC0+n (cmd*4-0x300) in AudioSeq_ExecCommand, which reads each operand as byte/u16/u24/register by its 2-bit type before dispatching through AudioSeq_CmdHandlers. |
| `lbl_80391444` | `AudioSeq_CmdHandlers` | 65 function pointers (first null) that AudioSeq_ExecCommand indexes with cmd*4-0x300 (command byte 0xC0+n) and calls after decoding the operands; entries point at the AudioSeq_Cmd* handlers. |
| `lbl_80391948` | `AudioSeq_FinePitchTable` | 64 floats rising from 1.0 by a factor of ~1.00091 per step (to 1.05898), indexed in AudioSeq_CalcPitchRatio next to AudioSeq_NotePitchTable. |
| `lbl_8039448C` | `JUTException_Strings` | format strings ("0x%08x:   0x%08x    0x%08x", "CONTEXT:%08X  (%s EXCEPTION)", " SRR0:%08X  SRR1:%08X", ...) used by JUTException_ShowStack and the context dump. |
| `lbl_80394648` | `JUTDirectPrint_Glyphs0` | bitmap glyph rows that JUTDirectPrint_DrawChar indexes (code*4) for character codes below 100. |
| `lbl_80394748` | `JUTDirectPrint_Glyphs100` | bitmap glyph rows that JUTDirectPrint_DrawChar indexes for character codes 100 and up (code-100). |
| `lbl_80394CF0` | `OSContext_DumpStrings` | format strings ("------------------------- Context 0x%08x ----", "r%-2d  = 0x%08x (%14d) ...") printed with OSReport by OSDumpContext. |
| `lbl_8039535C` | `DVDFs_PanicStrings` | string pool for the dvdfs.c panics ("DVDRead(): specified area is out of the file", "DVDSeek(): offset is out of the file", "DVDPrepareStreamAsync(): ...") passed to OSPanic by DVDReadPrio and its neighbours. |
| `lbl_803957A8` | `VI_TimingTable` | video timing records that VIInit and VIInternal_GetTimingTable (switch on the TV format, values up to 9) select from; 0x140 bytes of halfword/byte timing fields. |
| `lbl_80396900` | `WaitThread_Stack` | 0x4000-byte stack passed to OSCreateThread by WaitThread_Create for WaitThread_Main (priority 1), a thread that only loops on OSReceiveMessage of its own queue. |
| `lbl_8039A900` | `WaitThread_Thread` | OSThread (message queue at +0x310) set up by WaitThread_Init/WaitThread_Create whose entry WaitThread_Main blocks forever in OSReceiveMessage on +0x310. |
| `lbl_8039AC38` | `DvdLoad_RequestPool` | DvdLoad_Init initialises 64 0x88-byte load requests (an OSMessageQueue at +0x3C each, next pointer at +0x7C) used by DvdLoad_ArcAsync/ReadSync/SzpAsync etc.; DvdLoad_GetRequestPool returns its address. |
| `lbl_8039CE60` | `DvdLoad_ThreadStack` | 0x2000-byte stack passed to OSCreateThread by DvdLoad_CreateThread (entry DvdLoad_ThreadMain, priority 10). |
| `lbl_8039EE60` | `DvdLoad_Thread` | OSThread that DvdLoad_StartThread passes to DvdLoad_CreateThread (its stack, DvdLoad_ThreadStack, ends right at this address); DvdLoad_PostRequest sends requests to its queue at +0x310. |
| `lbl_8039F2A0` | `BgJob_ThreadStack` | 0x4000-byte stack passed to OSCreateThread by BgJob_CreateThread (stack top = base+0x4000, size 0x4000, entry BgJob_ThreadMain); BgJob_Start/ThreadMain use it as a base for reaching BgJob_Thread right after it. |
| `lbl_803A32A0` | `BgJob_Thread` | OSThread passed to BgJob_CreateThread by BgJob_Init, with message queues at +0x310 and +0x334 (BgJob_Wait receives on +0x334). |
| `lbl_803A3820` | `Camera_Main` | the main view/camera object used by 103 functions: Camera_SetPerspective builds its perspective projection from +0x90..+0x9C (GXSetProjection, GXSetScissor), and its view matrix at +0x18C is loaded with GXLoadPosMtxImm or concatenated (PSMTXConcat) by draw code such as  |
| `lbl_803A4198` | `Light_GXLightObjs` | eight 0x40-byte GXLightObj structures: fn_80015F6C initialises object i (base+i*0x40) with GXInitLightPos/Color etc. and loads it with GXLoadLightObjImm; the other lighting functions (fn_80016040..fn_800171BC) use them the same way. |
| `lbl_803A47B0` | `Door_InstancePairs` | 256 2-byte entries indexed by door number in Door_SetLocked: each byte selects a 0x68-byte door object (second byte 0xFF = none) whose flags +0xC get 0x4400 set or cleared. |
| `lbl_803A4D00` | `ScreenCopy_TexBuffer` | fn_800254DC stores it (with 640x480 size fields) at +0x20C of its work object, which later is the GXCopyTex destination (GX_TF_RGB565 copy) followed by DCFlushRange of GXGetTexBufferSize bytes. |
| `lbl_803CD1D8` | `RoomInfo_Table` | MapInfo_LoadRoomTables passes it to RoomInfo_Load, which resets its halfword fields and fills it from the RoomInfo JMP table (LightColorR/G/B, Distance, ...); fn_8001419C/fn_80014228 look rooms up in it with fn_8002D834. |
| `lbl_803CD40C` | `FurnitureInfo_Table` | FurnitureInfo_LoadAll passes it to FurnitureInfo_Load; fn_8002FE80 allocates count(+4)*0xC bytes from it and fn_8007BE48/fn_800EAF00 query it with fn_8002E100. |
| `lbl_803CD588` | `SkyBox_Work` | sky-box state used by SkyBox_Init (stores settings from its argument), SkyBox_Load (allocates from the current JKRHeap into it) and fn_8002FA34. |
| `lbl_803CDEB0` | `GameProgress_State` | running game-progress state: SaveSlot_StoreGame copies its 0x2D- and 0x44-entry tables into a save slot, Door_SetLocked updates door entries through fn_80037E40/fn_80037F08, and fn_80018A44 tests per-door halfword flags at +0xA0+door*2. |
| `lbl_803CE2D8` | `GameHud_TexSlots` | nine 0x18-byte HUD texture slots: GameHud_LoadGbhTextures loads into +0x48.. and StaticInit_GameHud releases slots +0, +0x18, +0x30, ... with HudTexture_Init; used by GameHud_Draw/DrawParts/Update. |
| `lbl_803CE4A0` | `HudNumber_TexSlots` | 20 0x18-byte HUD texture slots that HudNumber_Load fills with HudTexture_Load (slot i at base+i*0x18, names from the table at 0x80304D10) and the number-drawing functions read. |
| `lbl_803CE698` | `LifeMeter_Work` | life-meter work area: LifeMeter_LoadTextures loads HUD textures into +0x30, +0x48, ...; LifeMeter_Destroy and LifeMeter_Update/LifeMeter_Draw/StaticInit_LifeMeter use it. |
| `lbl_803CE7D0` | `MsgWindow_TextBuffers` | four 0x200-byte text buffers: MsgWindow_SetText strcpys the text to base+w*0x200 (slwi 9) and MsgWindow_Run walks them the same way; the code also reaches MsgWindow_ChoiceText and texture slots past its end from this base (+0xA00, +0xCF8). |
| `lbl_803CEFD0` | `MsgWindow_ChoiceText` | MsgWindow_SetChoice strcpys choice i to base+i*0x80; the object also holds the message-window texture slots that MsgWindow_LoadTextures fills at +0x230 onwards. |
| `lbl_803CF500` | `HudTimer_Work` | HUD timer work area: HudTimer_LoadTextures loads its textures into it with HudTexture_Load and HudTimer_Update/HudTimer_Draw/HudTimer_FreeTextures/StaticInit_HudTimer use it. |
| `lbl_803CF7B8` | `EMeter_TexSlots` | ten 0x18-byte HUD texture slots that EMeter_LoadTextures fills in a loop (base+i*0x18, names from 0x80306040) and EMeter_Draw/EMeter_FreeTextures draw from. |
| `lbl_803CFD40` | `NoiseBytes_Buffer` | NoiseBytes_Fill (called from SceneBoot_Init) fills 0x2000 bytes with Rand_Next()>>28 (values 0..15); the real object is 0x2000 bytes, so lbl_803D16FF is a false split inside it. |
| `lbl_803D2D40` | `EvtScr_Context` | the interpreter context (event number +0, tag index +4, window +8, read position +0xC, message file +0x10, window text buffers +0x3C+w*0x104, label/choice slots +0x448/+0x548; script flag bits at +0x659) passed by EvtScr_Run and used by EvtScr_Get/Set/ClearFla |
| `lbl_803D33BC` | `EvtScr_PlayerMsg` | message buffer (event bss base + 0x167C) that EvtScr_Interpret and EvtScr_RunActorCommand fill and pass to Player_SendMessage; StaticInit_EvtScr passes it to PlayerMessage_InitDefaults. |
| `lbl_803D48A0` | `Character_List` | 128 character pointers walked by Character_StartAll/StopAll/ControlAll/NoControlAll and filled by Character_Create (EvtAccount_Start reads each entry's type at +0x3C). |
| `lbl_803D4AB0` | `CharArc_LuigeKeyPtrs` | 141-entry (0x8D, from CharArc_Table entry 0 "/model/luige.szp") key-pointer array that CharArc_Load fills with the archive's /key files. |
| `lbl_803D5620` | `CharArc_BmarioKeyPtrs` | 116-entry (0x74, from CharArc_Table entry 119 "/model/bmario.szp") key-pointer array filled by CharArc_Load with the archive's /key files. |
| `lbl_803D7950` | `AEnFamily_Params` | AEnFamily_Ctor passes it to Param_Load; fn_80103318 and the other AEnFamily functions read fields such as +0x58 from it. |
| `lbl_803D7A78` | `AEnDog_Params` | AEnDog_Ctor passes it to Param_Load (with its first word as the file) and the AEnDog functions read tuning fields from it (e.g. byte +0x1C in fn_80106F64). |
| `lbl_803D7D70` | `AEnItemBomb_Params` | AEnItemBomb_Ctor passes it to Param_Load; fn_80110138 reads the halfword +0x44 from it. |
| `lbl_803D990C` | `ParticleMgr_Instance` | the particle manager passed as r3 to ParticleMgr_Emit by every Effect_Emit* function and by the DataSelect_* screen code (61 functions). |
| `lbl_803DAFA0` | `MemCard_State` | global card state passed by the SaveMgr_* wrappers: busy byte +0, request queue +8, card OSThread +0x38 with 0x2000 stack ending at +0x2360 (MemCard_Init), CARDMount work area at +0x2360 (MemCard_MountAndCheck). |
| `lbl_803E7300` | `SaveFile_Image` | memory-card file image: SaveFile_SetComment writes the comment at +0, MemCard_WriteSaveFile CARDWrites from the base, MemCard_ReadSaveFile CARDReads into +0x4040 and checks the 0x2000-byte save data there. |
| `lbl_803ED360` | `SaveData_SlotCopy` | 0x2000-byte copy of the save data that SaveData_Reset/StoreCurrentGame refresh from SaveFile_Image+0x4040; SaveData_GetSlot returns +0x0C+n*0x3B0 slots from it. |
| `lbl_803EF59C` | `ObjArc_LuigeTmbPtrs` | 52-entry tmb pointer array referenced from slot 0 (luige) of ObjArc_SlotTable at +0x2C (count 0x34 at +0x28), filled by the ObjArc tmb loader and read by ObjArc_GetTmb. |
| `lbl_803EF6DC` | `ObjArc_BmarioTmbPtrs` | 51-entry tmb pointer array referenced from slot 119 (bmario) of ObjArc_SlotTable at +0x2C (count 0x33 at +0x28), read by ObjArc_GetTmb. |
| `lbl_803EF7D8` | `ObjArc_LuigeBasPtrs` | 78-entry bas pointer array referenced from slot 0 (luige) of ObjArc_SlotTable at +0x3C (count 0x4E at +0x38), filled by ObjArc_LoadBas and read by ObjArc_GetBas. |
| `lbl_803F0260` | `StereoStream_Work` | tu_80193A38 work area reached from this one base: StereoStream_ReadAsync DVDReadAsyncPrio's into +0x40 (0x5000 or 0x1680 bytes by the format halfword at +0x4104A), fn_80194100 de-interleaves that into left/right s16 buffers at +0x5040+n*0x2800 and +0x1D040+n*0x2800 and D |
| `lbl_80431360` | `AudioThread_Work` | AudioThread_Create builds the audio OSThread at +0 (stack top +0x1318, 0x1000 bytes) and the AudioDvd loader OSThread at +0x2640 (stack top +0x3958); AudioThread_Main inits the message queue at +0x3960. |
| `lbl_80434E90` | `AudioDvd_MsgBuffer` | 128-entry OSMessage array passed to OSInitMessageQueue by AudioDvd_InitQueue for the loader queue at 0x80434E70. |
| `lbl_80435090` | `AudioDvd_CmdRing` | ring of 128 0x100-byte loader commands filled by AudioDvd_SendCommand (index wraps at 0x80) and posted to the loader queue; the object has 0x1D0 more bytes after the 0x8000 ring. |
| `lbl_80451820` | `AudioDsp_ChannelBlocks` | 64 0x180-byte channel parameter blocks: AudioDspBlk_ClearAll initialises all 64, AudioDspBlk_Get returns block n, AudioDspBlk_SetVolume sets a volume clamped to 0x7FFF at +4, and AudioDsp_SendChannelTable passes the array (count 0x40) to the DSP with AudioDsp_SendCmd81. |
| `lbl_804578A0` | `AudioBank_Table` | 256 pointers: AudioBank_Register parses a file that must start with "BANK" (AudioBank_Relocate) and stores the result at index n; AudioBank_ClearTable/AudioBank_Get read it back. |
| `lbl_804580A0` | `AudioWaveSys_Table` | 256 pointers: AudioWaveSys_Register stores the result of AudioWaveSys_Parse (which checks the "WINF"/"WBCT" and "C-DF"/"C-EX"/"C-ST" chunk magics) at index n; AudioWaveSys_ClearTable/AudioWaveSys_GetForWave/AudioWaveSys_LoadGroupById read it back. |
| `lbl_804588A0` | `AudioMath_SinTable` | 257 floats filled from sin() by AudioMath_InitSinTable and indexed by AudioMath_SinLookup (scaled float -> index*4). |
| `lbl_80458CA8` | `AudioSeqData_PageTable` | AudioSeqData_GetPagedPtr maps page ids through it; AudioSeqData_AllocPages scans its 256 4-byte {start,count} entries for a free one and marks the owning id in 8-byte records at +0x400. |
| `lbl_804598A8` | `AudioFileReg_DirNames` | 16 64-byte directory strings: AudioFileReg_RegisterArchive loads an audio file (AudioDvd_GetFileSize, alloc, load) and strncpys the part of its path before the last '/' to entry n (count at 0x804D9430); it is followed by AudioFileReg_FileNames at +0x400 and a pointer array at  |
| `lbl_80459CA8` | `AudioFileReg_FileNames` | 16 32-byte file-name strings written by AudioFileReg_RegisterArchive (the path after the last '/'); AudioFileReg_Find strcmps a name against them and returns index<<16 or -1. |
| `lbl_8045A048` | `AudioSeqTrack_Pool` | AudioSeqTrack_InitPool initialises 256 0x400-byte sequence tracks (state byte +0x3C, data-mode byte +0x3D used by AudioSeqTrack_GetDataPtr) and AudioSeqTrack_AllocFromPool hands out the first free one (state 0 -> 2); the object is 0x400 bytes longer than the 256 tracks. |
| `lbl_8049A448` | `AudioSeq_RootTracks` | 16 track pointers: AudioSeqTrack_InitPool (AudioSeqTrack_Pool init) zeroes them, AudioSeq_RegisterRootTrack registers a track in the first empty slot, AudioSeq_UnregisterRootTrack clears it, AudioSeq_GetRootTrack/AudioSeq_StopRootTrack/AudioSeq_StartRootTrack look tracks up by slot; the rest of the object is the start of 256 0x40-byte |
| `lbl_8049E4A0` | `AudioFileStream_Slots` | two 0x1518C-byte stream slots indexed by fn_801ACB00/fn_801ACB40/fn_801ACDA0; AudioFileStream_OpenChannel DVDOpens and reads a header and AudioFileStream_ReadAsync streams 16-byte-descriptor chunks into it with DVDReadAsyncPrio. |
| `lbl_804C8898` | `J3DSys_Instance` | the J3D system object constructed by J3DSys_Ctor from a static initialiser (0x801B66A4) and used as a global by 53 J3D functions (J3DMatPacket_Draw stores the current packet at +0x3C, J3DModel_Calc, J3DJoint_Calc*, ...). |
| `lbl_804CA7C8` | `J3D_TevSwapModeTable` | 256 4-byte entries filled by J3D_InitSwapModeTable and indexed (index*4) by J3D_LoadTevSwapModeTable. |
| `lbl_804CABC8` | `J3D_AlphaCompTable` | 3-byte entries filled by J3D_InitAlphaCompTable and indexed (index*3) by J3D_LoadAlphaComp. |
| `lbl_804CC1C0` | `CARD_ControlBlocks` | two 0x108-byte per-slot memory-card control blocks indexed by channel*0x108 in CARDInit, CARDMountAsync, CARDProbeEx, CARDUnmount and the DspCardUnlock_* functions. |
| `lbl_804CCBF0` | `GXDispList_Work` | GXBeginDisplayList fills a FIFO descriptor at +0 (base, end, size, read/write pointers), makes it the CPU FIFO with GXSetCPUFifo and memcpys 0x4F4 bytes of GX state to +0x24; GXEndDisplayList also works on it. |
| `lbl_804CDDA0` | `TRK_MessageBuffers` | three 0x890-byte message buffers initialised by TRKInitializeMessageBuffers; fn_80206DF8 returns buffer n for n in 0..2. |

</details>

### Boot, scenes, menus and loaders (0x80005760-0x80070000)

Descriptive names (ours) for boot and system init, heap and DVD-load wrappers, video and frame handling, scene changes and screen wipes, main-game sub-modes, the save and data-select screens, camera and math helpers, character and event-manager code, the movie player and message windows. Each was read in the code; the evidence column gives the deciding detail.

219 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `80005760` | `Boot_InitSystem` | only callee chain of main before the loop: OSInit, PADRecalibrate, GQR2-5 setup, heap/pad set-up, DVDInit, SaveMgr_Init, JKRAram_Create, VIInit, video and exception set-up, J3D_InitSinCosTable |
| `80005830` | `Boot_InitGamePad` | PADSetSpec(5), JUTGamePad_Init, news a 0x98-byte JUTGamePad (JUTGamePad_Ctor port 0) into lbl_804D8078 and sets button repeat; called once from Boot_InitSystem |
| `80005B98` | `Boot_InitException` | JUTDirectPrint_Create, JUTException_Create and JUTException_SetUserCallback(CrashScreen_Callback); called once from Boot_InitSystem |
| `80005C00` | `WaitThread_Init` | clears lbl_804D7FF0 and calls WaitThread_Create on WaitThread_Thread |
| `80005C30` | `WaitThread_Main` | entry passed to OSCreateThread by WaitThread_Create: sets GQR2-5 then loops forever in OSReceiveMessage on WaitThread_Thread+0x310 |
| `80005C8C` | `WaitThread_Create` | OSInitMessageQueue(+0x310) then OSCreateThread(WaitThread_Main, WaitThread_Stack 0x4000, prio 1) and OSResumeThread |
| `80005CF8` | `Reset_CheckButtonCombo` | tests three button bits (0x1000/0x200/0x400) of the pad's hold mask at JUTGamePad+0x18 and returns 1 after they are held for 30/Video_GetFrameInterval frames (sets reset state lbl_804D7FF0 = 2) |
| `80005E04` | `Reset_Update` | state machine on lbl_804D7FF0 driven by the reset button SDK reader fn_801DED7C and Reset_CheckButtonCombo; state 2 recalibrates pads, stops rumble, starts a wipe and posts a message via fn_8000B334; called from the frame loop |
| `80005EB8` | `Boot_InitGX` | allocates 0x80000 bytes (FIFO) from the heap in lbl_804D94F0 via its Alloc slot, passes it to GXInit and stores the FIFO object in lbl_804D8024 |
| `80005F10` | `Boot_InitHeaps` | JKRExpHeap_CreateRoot, zero-fills and DCStoreRange the whole free area, then creates the 0x6AC000-0x4000 heap lbl_804D8014 and the remainder heap lbl_804D8018 and makes the first the system and current heap |
| `80006080` | `Heap_Alloc` | calls the current heap's JKRExpHeap_Alloc slot (+0xC) with (size, alignment) and returns the block (23 callers incl. DvdLoad and scene loaders) |
| `80006138` | `Heap_Free` | JKRHeap_FreeFrom(ptr, 0) |
| `8000615C` | `Heap_FreeGroups` | for group ids 1..n calls JKRExpHeap_GetUsedSizeOfGroup and JKRExpHeap_FreeGroup on heap lbl_804D8018 |
| `800061B8` | `Heap_SetGroupId` | stores the id in lbl_804CFF68 and calls JKRExpHeap_ChangeGroupId on both game heaps (lbl_804D8014, lbl_804D8018); returns the previous id (DvdLoad_ThreadMain restores it) |
| `800061FC` | `Heap_GetGroupId` | returns the byte lbl_804CFF68 written by Heap_SetGroupId; DvdLoad stores it in each request (+0x80) |
| `80006204` | `Heap_SelectSecondHeap` | JKRHeap_SetCurrentHeap(lbl_804D8018), the remainder heap created by Boot_InitHeaps |
| `80006228` | `Heap_GetSecondHeapFreeSize` | calls JKRExpHeap_GetFreeSize (+0x24 slot) on heap lbl_804D8018 |
| `80006258` | `DvdLoad_AllocBuffer` | only caller DvdLoad_ThreadMain allocates the read buffer (size +0x60, alignment) through Heap_Alloc |
| `80006278` | `DvdLoad_GetRequestPool` | returns the address of DvdLoad_RequestPool |
| `80006284` | `DiscError_Check` | switches on DVDGetDriveStatus (forced to -1 when the loader saw bad data, lbl_804D8028), stops rumble and sets lbl_804D80AC on error states, and passes the status to fn_800473F8 (message display) |
| `800065A8` | `DvdLoad_Init` | creates the loader thread and initialises the 64 0x88-byte requests of DvdLoad_RequestPool (message queue at +0x3C, ring link +0x7C) |
| `80006B64` | `DvdLoad_GetUserArg` | returns request +0x70, where DvdLoad_ReadQueued stores the caller's argument next to the callback (+0x74) |
| `80006B6C` | `DvdLoad_GetBuffer` | returns request +0x64, the buffer allocated by DvdLoad_ThreadMain and read into by DVDReadPrio |
| `80006B74` | `DvdLoad_GetFileLength` | returns request +0x34, the file length DVDOpen stores in the DVDFileInfo at the start of the request |
| `80006B7C` | `DvdLoad_GetArchive` | returns request +0x6C, the 0x68-byte archive object that DvdLoad_SzpAsync allocates and DvdLoad_MountArcCallback constructs with JKRMemArchive_Ctor (callers StaffRoll_LoadResources, RoomArc_OnArcLoaded) |
| `80006BB0` | `DiscError_Update` | calls DiscError_Check on lbl_8039CE38 from the frame loop |
| `80006DF0` | `DvdLoad_StartThread` | DvdLoad_CreateThread on the thread block lbl_8039EE60; only caller DvdLoad_Init |
| `80007398` | `Video_Init` | copies GXNtsc480IntDf into the video state at 0x803A3600, sets a 7-tap vertical filter, allocates one or two XFBs (lbl_804D803C/40), clears them and installs Video_RetraceCallback |
| `800075A0` | `Video_RetraceCallback` | VI post-retrace callback: when VIGetRetraceCount minus the last frame count reaches the frame interval (+4), sends 'DONE' to the queue at 0x803A3608 |
| `800075EC` | `Video_SwapXfb` | VISetBlack per flag, VISetNextFrameBuffer(current XFB), VIFlush and, when double-buffered, toggles the XFB index |
| `8000766C` | `Video_SetupDispCopy` | only GX display-copy set-up calls (GXSetDispCopySrc/Dst, YScale, CopyFilter, gamma, pixel format, dither) for the current render mode |
| `80007788` | `Video_ConfigureAndClear` | VIConfigure, Video_SetupDispCopy, two GXCopyDisp of the XFB and two VIWaitForRetrace |
| `800077DC` | `Video_InitMain` | calls Video_Init with the display state lbl_804D8038; from Boot_InitSystem |
| `80007800` | `Video_BeginFrame` | GXInvalidateTexAll, GXInvalidateVtxCache and full-screen scissor from the render mode |
| `8000783C` | `Video_WaitAndCopyXfb` | GXDrawDone, waits for Video_RetraceCallback's message, copies the EFB to the XFB and swaps buffers |
| `80007910` | `Video_EndFrame` | called by the frame loop after drawing: Video_SetupDispCopy, then when double-buffered GXCopyDisp + Video_SwapXfb + wait for the retrace message, otherwise Video_WaitAndCopyXfb; finally JUTDirectPrint_ChangeFrameBuffer(XFB, 640, 480) |
| `800079B0` | `Video_UpdateRenderMode` | when the render mode selected by lbl_804D8034 differs from the current one, VIConfigure and clears the screen like Video_ConfigureAndClear |
| `80007A24` | `Gfx_Begin2D` | sets scissor/viewport from the render mode, an orthographic projection (C_MTXOrtho, GXSetProjection type 1), identity pos/nrm/tex matrices from lbl_8021DA4C, default vertex formats, channels and TEV; called before 2D drawing by 29 functions (GameHud_Draw, Msg |
| `80007D60` | `Gfx_SetViewport` | scales the given viewport by the render mode's framebuffer width/height and calls GXSetViewportJitter, using VIGetNextField when field rendering is on |
| `80007E50` | `Video_SetFlags` | ORs the argument into the u16 display flags at lbl_804D8038 |
| `80007E60` | `Video_SetFrameInterval` | stores the retrace count per frame at 0x803A3604, compared by Video_RetraceCallback |
| `80007E70` | `Video_SetDoubleBuffer` | stores the double-buffer flag at lbl_804D8038+2 and selects the current XFB from lbl_804D804C accordingly |
| `80007EE8` | `Video_GetCurrentXfb` | returns lbl_804D8044, the XFB passed to VISetNextFrameBuffer |
| `80007EF8` | `Video_GetFrameInterval` | returns 0x803A3604 written by Video_SetFrameInterval |
| `80007F08` | `Video_SetVerticalFilter` | writes the 7-tap copy filter of the stored render mode: taps 0 and 6 = n, taps 2 and 4 = 26-n (sum stays 64) |
| `80007F28` | `Progressive_CheckAtBoot` | if VIGetDTVStatus reports a component cable and pad button 0x200 is held or OSGetProgressiveMode is set, flags the progressive prompt (lbl_804D8058); otherwise OSSetProgressiveMode(0); from SceneBoot_Update |
| `80007F90` | `Progressive_DrawPrompt` | from SceneTitle_Draw while the prompt flag lbl_804D8058 is 1: toggles the yes/no choice lbl_804D805C on stick/pad masks 0x01000001 and 0x02000002 of the pad trigger word (+0x28) and draws it with SysMsg_ShowProgressivePrompt |
| `80008004` | `Progressive_DrawResult` | from SceneSelect_Draw: while the progressive state lbl_804D8058 is 2, counts down the 90-frame timer set by Progressive_ApplyChoice and shows message choice+2 with SysMsg_ShowProgressivePrompt, then clears the state |
| `80008074` | `Progressive_ApplyChoice` | from SceneTitle_Update: OSSetProgressiveMode with the chosen mode, starts a 90-frame timer when it changed and stores the result in lbl_804D8034 (render mode index for Video_UpdateRenderMode) |
| `800080DC` | `Wipe_StartIn` | when the wipe state is 8 (screen covered) re-enables double buffering and calls ScreenWipe_StartIn, state 3; EvtScr_Interpret calls it for WARPMOVE (event_scripts.md) |
| `8000812C` | `Wipe_Update` | per frame: ScreenWipe_Update on the wipe object 0x803A3674 and advances the wipe state (1 -> 8, 3 -> 0) when it reports done |
| `800081A8` | `Wipe_Draw` | frame loop: in state 4 starts ScreenWipe_StartOut with the stored kind/time and copies the EFB into a texture (GXSetTexCopySrc/GXCopyTex), then draws the wipe with ScreenWipe_Draw in states 1/2/4/8 |
| `80008394` | `Wipe_StartOut` | sets the wipe state at 0x803A3810 to 4 (Wipe_Draw then starts a ScreenWipe out with the stored kind/time); called by Scene_CheckChange and EvtScr_Interpret |
| `800083C4` | `StaticInit_ScreenWipe` | ctor-table entry: constructs the wipe object at 0x803A3674 with ScreenWipe_Ctor and registers ScreenWipe_Dtor with __register_global_object |
| `80008418` | `Camera_Init` | (camera, position): sets eye/target/up from the position, projection parameters at +0x90..+0xA8 and the 640x480 viewport at +0x1EC |
| `8000853C` | `Camera_UpdateView` | Camera_CalcAxes, builds the view matrix at +0x18C with C_MTXLookAt from eye/up/target and copies it into J3DSys (lbl_804C8898) |
| `800085D8` | `Camera_SetOrthoProjection` | C_MTXOrtho into +0x14C and GXSetProjection type 1 (orthographic) |
| `80008654` | `Camera_SetPerspective` | C_MTXPerspective into +0x14C, GXSetProjection type 0, viewport (Gfx_SetViewport) and scissor from +0x1EC, texture projection at +0x1BC and fn_80008D58 with sin/cos of the half angle; 21 callers in draw code |
| `800089DC` | `Camera_CalcAxes` | direction = Camera_Main target - eye, right = dir x up, normalised, stored as a 3x4 rotation at +0x60 |
| `80009490` | `Camera_Reset` | Camera_Init(Camera_Main, lbl_8021DA40) then Sound_SetListener with the view matrix +0x18C; called by SceneBoot_Init, StaffRoll_LoadArchives and DataSelect_LoadSceneEnv |
| `800094F4` | `StaticInit_CameraMain` | ctor-table entry: Camera_Init(Camera_Main, default vector lbl_8021DA40) |
| `80009540` | `Pad_SetRepeatRate` | JUTGamePad_SetButtonRepeat on the main pad lbl_804D8078 with delays 32/n and 4/n (n = frame interval); called at boot and when a scene starts |
| `8000AD48` | `FrameScratch_Alloc` | allocates a 0x400-byte block via Heap_Alloc into 0x803A3A80 and splits it into two 0x200 halves (+0, +4), size at +0xC |
| `8000ADA0` | `FrameScratch_Free` | Heap_Free of the block allocated by FrameScratch_Alloc; called by Game_SceneLoop after each scene |
| `8000ADCC` | `FrameScratch_Swap` | toggles the half index at 0x803A3A80+0x10 and stores half base + size into +8; called once per frame before the scene update |
| `8000B328` | `Scene_GetFrameInterval` | returns the u16 at +0x10 of the current scene descriptor lbl_804CFF98, which Game_RunScene passes to Video_SetFrameInterval |
| `8000B334` | `Scene_RequestChange` | sets lbl_804D8088 and OSSendMessage of the argument to the scene-change queue at 0x803A3AE8 (callers: Reset_Update, SceneTitle_Update, MainGame area-clear code) |
| `8000B370` | `Game_DrawScene` | frame loop (state 2): loads the identity matrix lbl_8021DA4C into the ten pos/nrm matrix slots, calls the current scene's draw slot (+0x1C of lbl_804CFF98), then Gfx_Begin2D |
| `8000B4A0` | `Scene_CheckChange` | when lbl_804D80A0 differs from the running scene index starts a wipe-out (Wipe_StartOut) and flags the change; also handles the reset/disc-check path that ends in OSResetSystem |
| `8000B610` | `Game_RunScene` | frame loop for one scene: Video_BeginFrame, Game_DrawScene, Wipe_Draw, DiscError_Update, waits for the scene's BgJob init, then pad read, scene update slot (+0x18), Wipe_Update, Video_EndFrame, Scene_CheckChange, Reset_Update and a 64-bit frame counter (lbl_80 |
| `8000B7F4` | `Game_SceneLoop` | called by main: BgJob_Init, then forever: starts the scene's init (+0x14 of lbl_804CFF98) with BgJob_Start, Game_RunScene, the scene's exit slot (+0x20), and picks the next scene descriptor from lbl_8021DB20[lbl_804D80A0], freeing heap groups with Heap_FreeGro |
| `8000B880` | `StaticInit_SceneChangeQueue` | ctor-table entry: clears 0x803A3AE0 and OSInitMessageQueue on its +8 queue used by Scene_RequestChange/Scene_CheckChange |
| `8000B8D8` | `ReqQueue_Init` | clears +0 and OSInitMessageQueue(+4, +0x24, 1) |
| `8000BCE8` | `MainGame_DrawNormal` | SceneMainGame_Draw default-path draw (when not in account mode and lbl_804CFFA0 non-zero): sets up Camera_Main and draws the world plus GameHud_Draw and MsgWindow_Draw |
| `8000C36C` | `MainGame_RequestMap` | if no sub-mode is active (lbl_804D80C4 == 0) stores the argument and posts a request to the queue 0x803A3B14 that MainGame_TryOpenMap reads; SceneMainGame_Update calls it on pad button 0x800 |
| `8000C3C0` | `MainGame_TryOpenMap` | receives the map request, checks MainGame_CanOpenMenu and the frame counter, then sets sub-mode 2, frame interval 1, plays sound 0x3804 (Sound_PlaySeNoPos) and calls ParticleMgr_EnterMapMode on ParticleMgr_Instance |
| `8000C49C` | `MainGame_UpdateMapMode` | sub-mode 0: MainGame_TryOpenMap; sub-mode 2: creates MapScreen_Create/GbhModel_Create once, closes on buttons 0xA00 (MainGame_CloseMap), otherwise runs GbhModel_Update and the map screen |
| `8000C598` | `MainGame_DrawMapMode` | SceneMainGame_Draw path for the map sub-mode: camera, GbhModel_Draw, map screen draw and GameHud_Draw |
| `8000C6A8` | `MainGame_CloseMap` | destroys the map screen (MapScreen_IsArchiveLoaded, MapScreen_Destroy) and GbhModel_Destroy, calls ParticleMgr_ExitMapMode on ParticleMgr_Instance, resets the frame interval and frees the map heap (JKRExpHeap_Destroy); callers SceneMainGame_Exit and MainGame_UpdateMapMode |
| `8000C75C` | `StaticInit_MapRequestQueue` | ctor-table entry: ReqQueue_Init on 0x803A3B10, the queue used by MainGame_RequestMap/MainGame_TryOpenMap |
| `8000C8D8` | `MainGame_CanOpenMenu` | returns 1 only when no wipe is running (0x803A3810 == 0) and no scene change is pending (lbl_804D8088 == 0); used before opening the map and list screens |
| `8000C90C` | `MainGame_TryOpenList` | on pad button 0x10 when MainGame_CanOpenMenu: sub-mode 3, sound 0x3804, Video_SetVerticalFilter(16) and ListScreen_Create |
| `8000C9EC` | `MainGame_UpdateListMode` | sub-mode 3 counterpart of MainGame_UpdateMapMode: GbhModel_Create/Update then ListScreen_Update, closes on buttons 0x210 (MainGame_CloseList) |
| `8000CAA0` | `MainGame_DrawListMode` | draw path for the list sub-mode: camera, GbhModel_Draw, ListScreen_Draw, GameHud_Draw |
| `8000CB78` | `MainGame_CloseList` | ListScreen_Destroy, GbhModel_Destroy, frees the menu heap and restores the frame interval/filter |
| `8000CC18` | `MainGame_OpenSaveScreen` | frame interval 1, sound 0x3804, SaveScreen_Create(lbl_804D80E8) and save-active flag lbl_804D80EC |
| `8000CC60` | `MainGame_UpdateSaveMode` | sub-mode 5: opens the save screen once, then runs SaveScreen_Update and closes with MainGame_CloseSaveScreen when it returns non-zero |
| `8000CCDC` | `MainGame_DrawSaveMode` | when the save screen is active calls fn_8005DF84 and SaveScreen_Draw |
| `8000CD0C` | `MainGame_CloseSaveScreen` | clears the sub-mode, SaveScreen_Destroy, restores frame interval 2 |
| `8000CDE0` | `MainGame_UpdateControllerMode` | sub-mode 7: runs ControllerScreen_Update until it returns non-zero, then ControllerScreen_Destroy and sub-mode 0 |
| `8000D064` | `DvdLoad_StoreBufferToArg` | DvdLoad completion callback (no direct callers): stores DvdLoad_GetBuffer(request) into the pointer returned by DvdLoad_GetUserArg(request) |
| `8000EC8C` | `StaticDataArc_Get` | returns the address of StaticDataArc (the 'RARC' archive embedded in main.dol); caller fn_8005F098 |
| `8000F094` | `EvtAccount_Start` | event command ACCOUNT handler (event_scripts.md #87): sets the account-active flag lbl_804D8140, starts the money tally (AccountTally_Create), fn_8002097C(5) and replaces actor flag 0x400 with 0x800 on every character of type 4 or of object group 1 (ObjType_GetGroup) |
| `8000F140` | `MainGame_UpdateAccount` | called by SceneMainGame_Update while lbl_804D8140 is set: waits for the tally (AccountTally_Update), deletes it, opens the save screen, then requests a scene change with map 1 or 0xC depending on SaveScreen_Update's result |
| `8000F1F8` | `MainGame_DrawAccount` | SceneMainGame_Draw calls it instead of the normal draw while the account flag lbl_804D8140 (set by EvtAccount_Start) is non-zero; draws the camera view, all Character_List models (Mdl_DrawOpa/Mdl_DrawXlu) and the save screen draw fn_8000CCDC |
| `8000F3CC` | `MainGame_ExitAccount` | SceneMainGame_Exit helper: MainGame_CloseSaveScreen and clears lbl_804D8140 |
| `8000F874` | `StaffRoll_Run` | only callee of SceneStaffRoll_Update with logic: advances the staff-roll model's animation frame (wrapping at the key length), MdlInst_SetFrame/MdlInst_Calc, Clk_Play/Txp_Play every other frame, then a state machine on lbl_804D814C |
| `8000FB58` | `StaffRoll_Draw` | from SceneStaffRoll_Draw: viewport, Camera_SetPerspective, Mdl_DrawOpa/Mdl_DrawXlu of the staff-roll model and 2D overlays (fn_80116E90..fn_80117314) |
| `8000FC38` | `Math_MaxInPlace` | if *p < f, stores f into *p |
| `8000FC4C` | `Math_MinInPlace` | if *p > f, stores f into *p |
| `8000FC60` | `Rand_UnitFloat` | (float)(u32)Rand_Next() / 4294967296.0f |
| `8000FCA0` | `Vec_IsZero` | returns 1 when x, y and z all equal 0.0f |
| `8000FE3C` | `Mtx_Copy34To44` | copies a 3x4 float matrix into a 4x4 one and sets the last row to (0,0,0,1) |
| `800101FC` | `Mtx44_TransformPoint` | writes the four row dot products of a 4x4 matrix with (x,y,z,1) to four output pointers |
| `8001040C` | `Mtx_MultVecC` | out = 3x4 matrix * point (rotation plus translation column), plain FPU code; 6 callers |
| `800104B8` | `Mtx_MultVecSRC` | out = 3x3 part of a 3x4 matrix * vector (no translation) |
| `80010754` | `Math_ApproachIntPtr` | moves *p toward target by step, clamps and returns 1 when the target is reached |
| `800107A8` | `Math_ApproachInt` | moves cur toward target by step without overshooting and returns the result |
| `800107D8` | `Math_ApproachS16` | returns target if \|target-cur\| <= step (s16 difference), else cur +/- step |
| `800109D0` | `Vec_ApproachDamped` | per component cur += 0.18 * rate * (target - cur) with the difference truncated to 1/10000 |
| `80010ABC` | `Vec_GetPitchYawS16` | yaw = Math_Atan2S16(z, x) and pitch = Math_Atan2S16(sqrt(x*x+z*z), y) of a vector, stored as s16 |
| `80010C68` | `Vec_FromPitchYawS16` | out = len * (cos(p)*sin(y), sin(p), cos(p)*cos(y)) using SinTableS16/CosTableS16 |
| `80010CE0` | `Vec_AddPitchYawS16` | out = base + len * (cos(p)*sin(y), sin(p), cos(p)*cos(y)) |
| `80016B88` | `Light_AllocSlot` | returns the next free 0x24-byte dynamic light record (Light_GXLightObjs+0x200, at most 6, count lbl_804D81B8) or, when full, the record with the lowest priority byte (+0x1C) below the requested one; NULL if none |
| `80016C98` | `Light_Add` | unless lights are disabled (lbl_804D81C0 == 1) takes a record from Light_AllocSlot and stores priority (+0x1C), position (+0..+8), colour (+0x18) and two s16 parameters (+0x1E/+0x20); returns 1 on success (19 callers) |
| `80017124` | `Light_LoadActive` | GXLoadLightObjImm for the first lbl_804D81B8 entries of Light_GXLightObjs with their Light_IdMaskTable masks and returns the OR of the masks (11 callers in model/effect draw code) |
| `8001D7FC` | `RoomBin_GetBatchRenderPass` | returns part byte 0x02 if nonzero, else material byte 0x06 (the render pass) of the material used by the part's batch slot (format_room.md) |
| `8001D854` | `RoomBin_GetMatSkipTev` | returns material byte 0x0A (format_room.md: nonzero means the slot is skipped by the normal TEV stage setup) for the part's batch slot |
| `8001DBF8` | `RoomBin_GetTexAnimEntry` | when header flag 0x48 bit 0 (texture animation) is set, reads the part's texture-animation slot (+0x1A) entry index and returns bit 0 of that 0x30-byte animation entry |
| `8001DC6C` | `RoomBin_CalcTexAnimMtx` | builds the texture matrix of a 0x30-byte texture-animation entry (header 0x44) using sin/cos of its parameters (format_room.md texture-matrix animation) |
| `8002B524` | `EventSlot_Ctor` | array element constructor passed by EventMgr_Init: clears the flags (+0) and archive pointer (+0x2C) of a 0x58-byte event slot |
| `8002B6A4` | `Event_OnArchiveLoaded` | DvdLoad completion callback given by EventMgr_Update: takes the event from DvdLoad_GetUserArg and sets its flag 0x10 |
| `8002BA54` | `Event_Finish` | EventMgr_Update teardown: EvtCamera_End, MsgWindow_CloseAll, EvtScr_Clear, EvtPathLight_Stop, flag/progress updates and the CANCEL check (fn_80066D74, event_scripts.md) |
| `8002BC24` | `EventMgr_Init` | clears the 109-byte per-event table at 0x803CD168 and the count, then allocates count*0x58+8 bytes and constructs the slots with EventSlot_Ctor (array ctor Runtime_ConstructNewArray) into lbl_804D8370; from EventInfo_Load |
| `8002BD00` | `EventMgr_AddEvent` | fills the next event slot from an event record (position, room via Room_FindAtPos, per-kind trigger/update callbacks chosen by a 7-way switch, entry from the callback table at 0x803002C4) and increments lbl_804D8374 (formats.md) |
| `8002BF68` | `EventMgr_GetCurrentEventNo` | returns the s16 event number (+0x38) of the current event lbl_804D8378; event_scripts.md: the interpreter idles while it differs from the script's event number |
| `8002BF80` | `EventMgr_GetCurrentPos` | copies the position vector (+4..+0xC, set by EventMgr_AddEvent from the event record) of the current event to the output |
| `8002BFB0` | `EventMgr_GetCurrentArchive` | returns +0x2C of the current event, the archive returned by DvdLoad_SzpAsync for /Event/event%02d.szp in EventMgr_Update |
| `8002BFBC` | `EventMgr_UpdateAll` | for each of the lbl_804D8374 0x58-byte event slots in lbl_804D8370 sets the current event lbl_804D8378 and calls EventMgr_Update; from SceneMainGame_Update |
| `8002C020` | `EventMgr_DestroyAll` | SceneMainGame_Exit path: for each active event calls Event_ForceEnd and its end callback (+0x28), deletes the event archive (+0x2C) through its vtable and updates per-event progress bytes |
| `8002CB28` | `Event_ForceEnd` | same teardown calls as Event_Finish (EvtCamera_End, MsgWindow_CloseAll, EvtScr_Clear, EvtScr_ClearFlag, EvtPathLight_Stop); only caller EventMgr_DestroyAll |
| `80039464` | `ScreenWipe_Ctor` | builds a J2DPicture/J2DTexture_k at +0x14, clears state, colour (0,0,0,255) at +0x192 and duration 30 at +0x196 |
| `80039550` | `ScreenWipe_Dtor` | destructor shape: restores __vt__12J2DTexture_k on +0x14, __dt__10J2DPictureFv, then operator delete when the flag is > 0 |
| `800395BC` | `ScreenWipe_StartOut` | (wipe, kind, time): phase 1, pending kind (clamped to 3), progress 0, duration +0x196 = time, then ScreenWipe_SetKindColor and ScreenWipe_ApplyPendingKind |
| `80039628` | `ScreenWipe_StartIn` | phase 2 and the start progress (full duration, 0 or 255 depending on kind), then ScreenWipe_ApplyPendingKind |
| `800396C4` | `ScreenWipe_SetKindColor` | kind 2 sets the wipe colour to black (0,0,0,255), kind 3 to white (255,255,255,255), both become the plain fade kind 1 |
| `80039754` | `ScreenWipe_ApplyPendingKind` | moves a non-zero pending kind (+4) into the active kind (+0) and clears it |
| `80039770` | `ScreenWipe_Update` | per kind (jump table) advances the progress +0xC by Video_GetFrameInterval in phase 1 (up to the duration) or phase 2 (down to 0) and returns 1 when the phase ends |
| `80039A84` | `ScreenWipe_DrawQuad` | GXClearVtxDesc/GXSetVtxDesc and a GXBegin quad; callers ScreenWipe_Draw and ScreenWipe_DrawTexQuad |
| `80039B90` | `ScreenWipe_DrawTexQuad` | Gfx_Begin2D, loads the wipe texture, modulate TEV and alpha blend, then ScreenWipe_DrawQuad |
| `80039C74` | `ScreenWipe_Draw` | draws the wipe for its kind: J2DOrthoGraph set-up, J2D_FillBoxXYWH fades and textured quads (ScreenWipe_DrawTexQuad); only caller Wipe_Draw |
| `8003A318` | `J2DPane_MoveTo` | shared slot +0xC of the J2DPane-derived vtables (J2DPane, J2DScreen, J2DWindow, J2DTexture_k...): JUTRect_MoveTo on the pane rectangle at +0x14 |
| `8003A33C` | `J2DPane_Move` | shared slot +0x10 of the same vtables: JUTRect_Move on the pane rectangle at +0x14 |
| `8003A360` | `J2DPane_Resize` | shared slot +0x14 of the J2DPane-derived vtables: JUTRect_Resize on the pane rectangle at +0x14 |
| `8003EBB0` | `FontTest_Draw` | unused.md/japanese_text.md: draws 12 rows of kana/kanji sample strings with J2DPrint only when the u16 at 0x804D8488 is non-zero, which nothing writes (dead in USA); called from GameHud_Draw |
| `8003EC7C` | `SysText_Print` | core text routine: builds the string with strcpy/strncat and draws it with a temporary J2DPrint (J2DPrint_Ctor, J2DPrint_Print, __dt__8J2DPrintFv); all other SysText_* wrappers end here |
| `8003EF18` | `SysText_PrintAtScale` | SysText_Print with the caller's scale and zeroed extra arguments (caller fn_80046DF4) |
| `8003EF40` | `SysText_PrintAt` | SysText_Print with default scale (lbl_804DA2B0) and zeroed extra arguments; unused.md: the debug overlay's "overlay text at x,y" (only caller Player_DrawDebugInfo) |
| `8003F4E0` | `SysText_GetWidth` | temporary J2DPrint (J2DPrint_CtorWithSpacing) and J2DPrint_PrintfGetWidth of a string; used by MsgWindow_Run/SetText to lay out text |
| `8003F54C` | `SysText_GetHeight` | temporary J2DPrint and J2DPrint_PrintfGetHeight of a string |
| `8003F5FC` | `StaticInit_SystemFontObj` | ctor-table entry: JUTResFont_CtorDefault on a global font object and __register_global_object with JUTResFont_Dtor |
| `800439E4` | `MsgWindow_CheckPrintDone` | ANYKEY state helper in EvtScr_Interpret: if any window state is 4 (text finished), plays sound 0x380B and returns 1 (event_scripts.md state 3) |
| `80043A60` | `MsgWindow_FinishText` | per-window part of MsgWindow_FinishAllText: uses strlen of the window's text in MsgWindow_TextBuffers to complete printing, with sound Sound_PlaySeNoPos |
| `80043B98` | `MsgWindow_FinishAllText` | ANYKEY state helper: calls MsgWindow_FinishText for windows 0-3 when the text has not finished printing (event_scripts.md "finish the text at once") |
| `80043EDC` | `MsgWindow_ApplyColor` | moves the pending per-window colour stored by MsgWindow_SetColor (0x803CF4B8[w]) into the active colour array 0x803CF4A8[w] and marks the pending slot -1; callers MsgWindow_Run/MsgWindow_SetText |
| `80044058` | `MsgWindow_IsAnyActive` | returns 1 if any of the four window states at 0x803CF4C8 is non-zero or lbl_804D8508 is set; the END state waits until it returns 0 (event_scripts.md) |
| `800441A0` | `MsgWindow_IsWindow2Open` | returns 1 when the state of message window 2 (0x803CF4C8+8) is non-zero; callers are GameHud functions |
| `800441C4` | `MsgWindow_GetChoice` | returns the s16 lbl_804D8548; event_scripts.md CHOICE state: the interpreter waits while it returns -1, then jumps to the chosen label |
| `8004696C` | `SysMsg_DrawFatalError` | japanese_text.md: draws the fatal-error message "An error has occurred. Turn the power OFF ... Instruction Booklet" (pointer table 0x80306448) in a J2D box; only caller SysMsg_DrawDiscError |
| `80046B74` | `SysMsg_DrawDiscError` | draws the disc-status message box selected by the stored status (J2DOrthoGraph, J2D_FillBoxXYWH, SysText_GetWidth/Height) and falls back to SysMsg_DrawFatalError; only caller DiscError_Draw |
| `80046DF4` | `SysMsg_DrawProgressivePrompt` | draws the progressive-scan choice box (J2D_FillBoxXYWH, SysText_PrintAtScale, sprintf) for the system-message object; reached only through SysMsg_ShowProgressivePrompt |
| `800473F8` | `DiscError_Draw` | clamps the drive status passed by DiscError_Check to -1..11, stores it in the system-message object 0x803CF99C and calls SysMsg_DrawDiscError |
| `80047444` | `SysMsg_ShowProgressivePrompt` | SysMsg_DrawProgressivePrompt(0x803CF99C, choice); callers Progressive_DrawPrompt and Progressive_DrawResult |
| `80047470` | `StaticInit_SysMsg` | ctor-table entry: constructs the system-message object 0x803CF99C (fn_80046904) and registers its destructor fn_800468B0 |
| `8004D104` | `DataSelect_SetSlot` | stores the selected save slot in lbl_804D85F9 and resets it to 0 when outside 0..2 |
| `8004D134` | `DataSelect_EraseSlot` | SaveMgr_EraseSlot(slot, SaveFile_BannerIcons); called from DataSelect_Run |
| `8004D15C` | `DataSelect_CopySlot` | (src, dst): reads src's first halfword, restores the game state from src with SaveSlot_RestoreGame, stores the halfword into dst's slot and saves the state to dst with SaveMgr_SaveGame(dst, SaveFile_BannerIcons) |
| `8004D1C8` | `SaveScreen_SaveToSlot` | when a slot is selected (lbl_804D85F9 != -1): Player_SendMessage(0, 0x3B), GameOptions_ApplyOSSoundMode and SaveMgr_SaveGame(slot, SaveFile_BannerIcons); called from SaveScreen_Run |
| `8004D594` | `Math_AddClampMax` | returns min(a + b, max) |
| `8004D5AC` | `Math_SubClampMin` | returns max(a - b, min) |
| `800517D8` | `ControllerScreen_Update` | runs ControllerScreen_Run on the object lbl_804D862C created by ControllerScreen_Create |
| `800517FC` | `ControllerScreen_Draw` | J2DOrthoGraph 640x480 and J2DScreen_Draw of the controller screen (callers SceneMainGame_Draw, DataSelect_Draw) |
| `800518A0` | `ControllerScreen_Destroy` | tears down and deletes the object lbl_804D862C (callers MainGame_UpdateControllerMode, DataSelect_Destroy) |
| `800533E8` | `SaveScreen_Init` | clears the state of the 0x278-byte save screen object and picks mode 1 or 2 from Player_GetProgressStage |
| `80054508` | `SaveScreen_Run` | save screen state machine: SaveMgr_GetStatus/SaveMgr_RequestFormat, memory-card messages and text (jump tables at 0x80338508/2C) |
| `80055114` | `SaveScreen_Create` | news a 0x278-byte screen object (ten Runtime_ConstructArray array ctors), initialises it with SaveScreen_Init and stores it in lbl_804D8654 |
| `80055270` | `SaveScreen_Update` | runs SaveScreen_Run on lbl_804D8654 |
| `80055294` | `SaveScreen_Draw` | J2DOrthoGraph and J2DScreen_Draw for the save screen object |
| `80055338` | `SaveScreen_Destroy` | deletes the save screen object |
| `8005FD80` | `NoiseBytes_Fill` | fills NoiseBytes_Buffer's 0x2000 bytes with Rand_Next()>>28 (unused.md); from SceneBoot_Init |
| `800620CC` | `CharArc_LoadCallback` | DvdLoad completion callback passed by CharArc_LoadAsync: CharArc_Load(request archive +0x6C, see DvdLoad_GetArchive; user argument +0x70) |
| `800620F4` | `CharArc_LoadAsync` | copies the CharArc_Table path and starts DvdLoad_SzpAsync with CharArc_LoadCallback for one character archive (5 callers) |
| `80062258` | `CharArc_LoadForType` | CharArc_LoadAsync(ObjType_GetId(type)) |
| `800624BC` | `CharArc_Unload` | for CharArc_Table entry n: releases the archive object (+4) through its vtable, clears the state (+0x30) and every key pointer (+0x10, count +0xC), then ObjArc_ClearSlot(n) |
| `80062674` | `CharArc_UnloadAll` | CharArc_Unload for all 262 (0x106) character archives; from SceneMainGame_Exit cleanup |
| `800626B0` | `PlayTime_Reset` | zeroes the play-time counters lbl_804D8710..lbl_804D8720; from SceneSelect_Init and SceneMainGame_Init |
| `800626CC` | `PlayTime_Update` | while lbl_804D0840 is set (cleared by TIMESTOP, event_scripts.md) increments the 64-bit frame count lbl_804D8710/14 and converts it with __div2u/__mod2u into the time fields; from SceneMainGame_Update |
| `800627D0` | `StartPoint_Set` | stores the argument in lbl_804D872C (the SETLUIGI value, event_scripts.md); called by SceneTitle_Init |
| `800627D8` | `StartPoint_Take` | returns lbl_804D872C and clears it; event_scripts.md: SETLUIGI's value is read once by this function |
| `8006605C` | `EvtScr_GetState` | returns the interpreter state word (+0x1C) of EvtScr_Context (event_scripts.md: game code reads state 2 = SPEAK with it; callers MsgWindow_Run/Render) |
| `8006606C` | `EvtScr_IncCounter` | increments script counter 0 (byte +9 of EvtScr_Context, used by CLEARCOUNT/COUNTUP/COUNTJMP/CHECKTELESA in event_scripts.md) |
| `80066494` | `EvtScr_SetCounter` | stores a value into script counter n (EvtScr_Context+9+n); event_scripts.md "game code sets them with fn_80066494(n, value)"; 31 callers |
| `80066D74` | `EvtScr_IsCancelled` | returns +0x24 of EvtScr_Context, the word set by the CANCEL command and tested at event teardown (event_scripts.md) |
| `80066D84` | `StaticInit_EvtScr` | ctor-table entry: EvtScr_ResetContext(EvtScr_Context) and PlayerMessage_InitDefaults(EvtScr_PlayerMsg) |
| `80067050` | `SaveSlot_RestoreGame` | inverse of SaveSlot_StoreGame: from a save slot restores the script flags (EvtScr_RestoreSavedFlags on slot+2), the 0x2D-entry table returned by PlayerStatus_Get(0) from slot+0x234, four words at slot+0x3A0 and the 0x44-entry GameProgress_State table from slot+0x14 |
| `800671E8` | `Movie_ThreadMain` | thread entry given to OSCreateThread by Movie_Init: sets GQR2-5 and calls Sound_UpdateMovieStream in an endless loop |
| `8006722C` | `Movie_Init` | from SceneMovie_Init: clears the 0x1000-byte state, creates and resumes the decode thread Movie_ThreadMain (prio 0x12), allocates and zeroes 640x480 + 320x240 texture buffers (lbl_804D8748), then Movie_SetupLockedCache and Video_SetVerticalFilter(0) |
| `800673E0` | `Movie_Update` | from SceneMovie_Update: returns 1 when pad button 0x1000 is pressed or the finished flag lbl_804D8740 is set, otherwise counts the frame (lbl_804D8744) and returns 0 |
| `80067420` | `Movie_Draw` | from SceneMovie_Draw: fetches the decoded frame (fn_8018C9B0/fn_8018DC80/fn_8018DF08), Gfx_Begin2D and draws it as two textured quads (GXInitTexObj/GXLoadTexObj, GXBegin) |
| `8006775C` | `Movie_Exit` | from SceneMovie_Exit: Video_SetVerticalFilter(6), Sound_StopMovieStream, resets the TEV swap tables and OSCancelThread of the decode thread |
| `800679F8` | `Character_GetCurrentKey` | returns CharArc_Table[ObjType_GetId(type)].keys[+0xC8], the key file of the current motion |
| `80067A94` | `Character_SetMaterialFlags` | ORs bits into material byte +8 (format_mdl.md: bit 1 hides the material) of material n of the character's model (+4 -> +4 -> materials +0x68, 0x120-byte entries); returns 0 without a model |
| `80067ACC` | `Character_ClearMaterialFlags` | clears bits of the same material flag byte as Character_SetMaterialFlags |
| `80067C30` | `Character_SetVelocity` | copies a vector to +0x6C, stores its PSVECMag at +0x68 and the normalised direction at +0x78; Character_Move adds +0x6C to the position (+0x44) each frame; LUIGISTOP uses it to stop Luigi (event_scripts.md); 430 callers |
| `80067D3C` | `Character_TestTypeFlags` | ObjType_TestFlags(type +0x3C, mask) |
| `80067D60` | `Character_TestActionFlags` | MotionTbl_TestFlags(type +0x3C, current action +0xC4, mask) |
| `80067D90` | `Character_StepColor` | moves each RGBA byte at +0xE0 toward the target at +0xE4 by at most the step byte at +0xE8 |
| `80067F84` | `Character_ApplyAction` | looks up the motion entry of the current action (MotionTbl_GetKeyIndex -> +0xC8) and attaches the key, clk (ObjArc_GetClk) and txp (ObjArc_GetTxp) animations to the model instance (format_lm_anim.md) |
| `80068238` | `Character_SetAction` | if the action index differs from +0xC4, stores it and restarts the animation with Character_ApplyAction (71 callers; Character_SetActionByName resolves a name and calls it) |
| `80069058` | `Character_DeleteAll` | calls the virtual destructor (slot +8, flag 1) of every non-null Character_List entry up to the count lbl_804D8750 |
| `80069130` | `Character_GetByIndex` | returns Character_List[i] (49 callers) |
| `80069B50` | `Character_Move` | unless flags 0x60 are set: position (+0x44) += velocity (+0x6C), refreshes the speed (+0x68), then the collision/room steps (fn_800696A0, fn_800698B4, fn_8006A204) |
| `8006A354` | `ObjType_GetId` | returns word +0x00 of the 0x1C-byte ObjType_Table entry (object_table.md "id"), used to index CharArc_Table |
| `8006A36C` | `ObjType_GetGroup` | returns the u16 at +0x04 of an ObjType_Table entry, the "group" column of object_table.md |
| `8006A3BC` | `ObjType_TestFlags` | returns (u16 at +0x08 of the ObjType_Table entry) & mask |
| `8006A3D8` | `ObjType_GetEntry` | returns &ObjType_Table[type] (0x1C-byte entries) |
| `8006A3EC` | `MotionTbl_GetKeyIndex` | returns word 0 of entry m in MotionTbl_ByObjType[type], the key index used for CharArc key arrays |
| `8006A4C0` | `MotionTbl_TestFlags` | returns (entry m word +0x14) & mask for object type t |
| `8006A4E8` | `MotionTbl_FindByName` | strcmp of a name against the name pointer (+0x1C) of each 0x20-byte entry in MotionTbl_ByObjType[type]; returns the index or -1 |

</details>

### Event hook tables

`EventMgr_AddEvent` (`8002BD00`) indexes three parallel tables of 109 function
pointers by event number (from the base `0x80300280`, at +0x44, +0x1F8 and
+0x3AC) and stores the entries in the event slot at +0x1C, +0x20 and +0x28.
They were one 0x528-byte object together with the string "dkopabody"; now
split into `EventMgr_StartHooks` (`0x803002C4`, run on the script's first
frame), `EventMgr_FrameHooks` (`0x80300478`, run on every frame after the first,
right after `EvtScr_Run`; first named "end hooks" here by mistake) and
`EventMgr_TeardownHooks` (`0x8030062C`). Of the 327 entries, all but 21 point
at empty functions.

### Enemy states, effects, save and sound front end (0x800F0000-0x8019C000)

Descriptive names (ours). Enemy state handlers come from the 0x1C-byte state tables, which are empty in the DOL and filled at start-up by the .ctors static initialisers; the tables were rebuilt by simulating those initialisers. A handler is named Class_Enter<Action> / Class_Exec<Action> only when its enter handler passes exactly one action-name string (such as "HIT" or "ORORO") to Character_SetActionByName or its wrapper; handlers shared between states, or with no action string, are left unnamed. Other names come from strings, panic messages, pool create arguments, vtable slot behaviour and callers.

529 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `800F1898` | `TParamTVec3f_Read` | TParamT<JGeometry::TVec3<f>> vtable slot 2: reads a 4-byte header from the JSUInputStream, then 12 bytes (the vector value) into this+0x10 |
| `800F18EC` | `TParamTUc_Read` | TParamT<unsigned char> vtable slot 2: reads a 4-byte header from the JSUInputStream, then 1 byte (the value) into this+0x10 |
| `800F5880` | `AEnZakoBase_Ctor` | calls SaEnZakoUtility_Ctor and EnemyStrategy's constructor, then stores __vt__11AEnZakoBase at this+0x60 (and the CharacterEventObserver vtable at +0x78); called by the AEnBeamBase, AEnSimple1/2, SaEnTelesa2, SaEnBatBase, SaEnRatBase and khEnStar constructors |
| `800F60F0` | `StaticInit_AEnZakoBaseStateTable` | .ctors entry: copies the PTMF templates into the AEnZakoBase state table at 803663C0 (the table AEnZakoBase_ExecState/AEnZakoBase_EnterState index) |
| `800F64E0` | `AEnKaguBase_EnterNormal` | enter handler of state 0x1 in the AEnKaguBase state table (80366628, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `800F652C` | `AEnKaguBase_ExecNormal` | exec handler of state 0x1 in the AEnKaguBase state table (80366628, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `800F6564` | `AEnKaguBase_EnterOpen` | enter handler of state 0x2 in the AEnKaguBase state table (80366628, 0x1C-byte entries filled by its .ctors init); sets the character action "OPEN" via the SetActionByName wrapper EnThought_SetAction |
| `800F6594` | `AEnKaguBase_ExecOpen` | exec handler of state 0x2 in the AEnKaguBase state table (80366628, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OPEN" |
| `800F659C` | `AEnKaguBase_EnterClose` | enter handler of state 0x3 in the AEnKaguBase state table (80366628, 0x1C-byte entries filled by its .ctors init); sets the character action "CLOSE" via the SetActionByName wrapper EnThought_SetAction |
| `800F65CC` | `AEnKaguBase_ExecClose` | exec handler of state 0x3 in the AEnKaguBase state table (80366628, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CLOSE" |
| `800F6790` | `StaticInit_AEnKaguBaseStateTable` | .ctors entry: copies the PTMF templates into the AEnKaguBase state table at 80366628 (the table AEnKaguBase_ExecState/AEnKaguBase_EnterState index) |
| `800F7124` | `StaticInit_AEnBeamBaseStateTable` | .ctors entry: copies the PTMF templates into the AEnBeamBase state table at 80366848 (the table AEnBeamBase_ExecState/AEnBeamBase_EnterState index) |
| `800F71A8` | `AEnBeamBase_DtorThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to AEnBeamBase_Dtor; it sits in __vt__11AEnBeamBase[6] |
| `800F7990` | `StaticInit_AEnKiBaseStateTable` | .ctors entry: copies the PTMF templates into the AEnKiBase state table at 80366B10 (the table AEnKiBase_ExecState/AEnKiBase_EnterState index) |
| `800F802C` | `StaticInit_AEnKiSentakStateTable` | .ctors entry: copies the PTMF templates into the AEnKiSentak state table at 80366CC0 (the table AEnKiSentak_ExecState/AEnKiSentak_EnterState index) |
| `800F9388` | `StaticInit_AEnBeam1StateTable` | .ctors entry: copies the PTMF templates into the AEnBeam1 state table at 80366FE0 (the table AEnBeam1_ExecState/AEnBeam1_EnterState index) |
| `800FA4F8` | `StaticInit_AEnBeam2StateTable` | .ctors entry: copies the PTMF templates into the AEnBeam2 state table at 80367590 (the table AEnBeam2_ExecState/AEnBeam2_EnterState index) |
| `800FA7D0` | `StaticInit_AEnNoMove1StateTable` | .ctors entry: copies the PTMF templates into the AEnNoMove1 state table at 80367970 (the table AEnNoMove1_ExecState/AEnNoMove1_EnterState index) |
| `800FAB94` | `StaticInit_AEnNoMove2StateTable` | .ctors entry: copies the PTMF templates into the AEnNoMove2 state table at 80367B68 (the table AEnNoMove2_ExecState/AEnNoMove2_EnterState index) |
| `800FBD90` | `StaticInit_AEnSimple1StateTable` | .ctors entry: copies the PTMF templates into the AEnSimple1 state table at 80367DA8 (the table AEnSimple1_ExecState/AEnSimple1_EnterState index) |
| `800FC408` | `AEnSimple2_EnterHeat` | enter handler of state 0x2 in the AEnSimple2 state table (803680E0, 0x1C-byte entries filled by its .ctors init); sets the character action "HEAT" via the SetActionByName wrapper EnThought_SetAction |
| `800FC4C4` | `AEnSimple2_ExecHeat` | exec handler of state 0x2 in the AEnSimple2 state table (803680E0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "HEAT" |
| `800FCCD8` | `StaticInit_AEnSimple2StateTable` | .ctors entry: copies the PTMF templates into the AEnSimple2 state table at 803680E0 (the table AEnSimple2_ExecState/AEnSimple2_EnterState index) |
| `800FCD8C` | `AEnSimple2_DtorThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to AEnSimple2_Dtor; it sits in __vt__10AEnSimple2[6] |
| `800FD048` | `AEnAtUpper_ExecOu` | exec handler of state 0x0 in the AEnAtUpper state table (80368420, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OU" |
| `800FD4AC` | `AEnAtUpper_EnterKamaeru2` | enter handler of state 0x3 in the AEnAtUpper state table (80368420, 0x1C-byte entries filled by its .ctors init); sets the character action "KAMAERU2" via the SetActionByName wrapper EnThought_SetAction |
| `800FD4E0` | `AEnAtUpper_ExecKamaeru2` | exec handler of state 0x3 in the AEnAtUpper state table (80368420, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KAMAERU2" |
| `800FD558` | `AEnAtUpper_EnterUpper` | enter handler of state 0x4 in the AEnAtUpper state table (80368420, 0x1C-byte entries filled by its .ctors init); sets the character action "UPPER" via the SetActionByName wrapper EnThought_SetAction |
| `800FD59C` | `AEnAtUpper_ExecUpper` | exec handler of state 0x4 in the AEnAtUpper state table (80368420, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "UPPER" |
| `800FDAE8` | `StaticInit_AEnAtUpperStateTable` | .ctors entry: copies the PTMF templates into the AEnAtUpper state table at 80368420 (the table AEnAtUpper_ExecState/AEnAtUpper_EnterState index) |
| `800FE038` | `AEnAtThrow_EnterCreate` | enter handler of state 0x1 in the AEnAtThrow state table (80368838, 0x1C-byte entries filled by its .ctors init); sets the character action "CREATE" via the SetActionByName wrapper EnThought_SetAction |
| `800FE068` | `AEnAtThrow_ExecCreate` | exec handler of state 0x1 in the AEnAtThrow state table (80368838, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CREATE" |
| `800FE1C8` | `AEnAtThrow_EnterChase` | enter handler of state 0x2 in the AEnAtThrow state table (80368838, 0x1C-byte entries filled by its .ctors init); sets the character action "CHASE" via the SetActionByName wrapper EnThought_SetAction |
| `800FE1F8` | `AEnAtThrow_ExecChase` | exec handler of state 0x2 in the AEnAtThrow state table (80368838, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CHASE" |
| `800FE5D4` | `AEnAtThrow_EnterCast` | enter handler of state 0x3 in the AEnAtThrow state table (80368838, 0x1C-byte entries filled by its .ctors init); sets the character action "CAST" via the SetActionByName wrapper EnThought_SetAction |
| `800FE604` | `AEnAtThrow_ExecCast` | exec handler of state 0x3 in the AEnAtThrow state table (80368838, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CAST" |
| `800FEA4C` | `StaticInit_AEnAtThrowStateTable` | .ctors entry: copies the PTMF templates into the AEnAtThrow state table at 80368838 (the table AEnAtThrow_ExecState/AEnAtThrow_EnterState index) |
| `800FEE88` | `AEnAtSkull_EnterFuyu` | enter handler of state 0x0 in the AEnAtSkull state table (80368BD8, 0x1C-byte entries filled by its .ctors init); sets the character action "FUYU" via the SetActionByName wrapper EnThought_SetAction |
| `800FEEE8` | `AEnAtSkull_ExecFuyu` | exec handler of state 0x0 in the AEnAtSkull state table (80368BD8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FUYU" |
| `800FF638` | `StaticInit_AEnAtSkullStateTable` | .ctors entry: copies the PTMF templates into the AEnAtSkull state table at 80368BD8 (the table AEnAtSkull_ExecState/AEnAtSkull_EnterState index) |
| `800FF980` | `AEnAtCar_EnterCar` | enter handler of state 0x0 in the AEnAtCar state table (80368F58, 0x1C-byte entries filled by its .ctors init); sets the character action "CAR" via the SetActionByName wrapper EnThought_SetAction |
| `800FF9D8` | `AEnAtCar_ExecCar` | exec handler of state 0x0 in the AEnAtCar state table (80368F58, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CAR" |
| `800FFF58` | `StaticInit_AEnAtCarStateTable` | .ctors entry: copies the PTMF templates into the AEnAtCar state table at 80368F58 (the table AEnAtCar_ExecState/AEnAtCar_EnterState index) |
| `80100260` | `AEnAtPlane_EnterPlane` | enter handler of state 0x0 in the AEnAtPlane state table (80369358, 0x1C-byte entries filled by its .ctors init); sets the character action "PLANE" via the SetActionByName wrapper EnThought_SetAction |
| `80100644` | `AEnAtPlane_ExecPlane` | exec handler of state 0x0 in the AEnAtPlane state table (80369358, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "PLANE" |
| `80100E90` | `StaticInit_AEnAtPlaneStateTable` | .ctors entry: copies the PTMF templates into the AEnAtPlane state table at 80369358 (the table AEnAtPlane_ExecState/AEnAtPlane_EnterState index) |
| `80101BD4` | `AEnHustler_EnterKamaeru` | enter handler of state 0x4 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); sets the character action "KAMAERU" via the SetActionByName wrapper EnThought_SetAction |
| `80101C44` | `AEnHustler_ExecKamaeru` | exec handler of state 0x4 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KAMAERU" |
| `80101DE0` | `AEnHustler_EnterHit` | enter handler of state 0x5 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); sets the character action "HIT" via the SetActionByName wrapper EnThought_SetAction |
| `80101E28` | `AEnHustler_ExecHit` | exec handler of state 0x5 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "HIT" |
| `80101EF0` | `AEnHustler_EnterDown` | enter handler of state 0x6 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); sets the character action "DOWN" via the SetActionByName wrapper EnThought_SetAction |
| `80101F38` | `AEnHustler_ExecDown` | exec handler of state 0x6 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "DOWN" |
| `80101F9C` | `AEnHustler_EnterChance` | enter handler of state 0x7 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); sets the character action "CHANCE" via the SetActionByName wrapper EnThought_SetAction |
| `80101FE4` | `AEnHustler_ExecChance` | exec handler of state 0x7 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CHANCE" |
| `801020FC` | `AEnHustler_EnterCast` | enter handler of state 0x8 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); sets the character action "CAST" via the SetActionByName wrapper EnThought_SetAction |
| `80102140` | `AEnHustler_ExecCast` | exec handler of state 0x8 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CAST" |
| `80102490` | `AEnHustler_EnterKieru` | enter handler of state 0x9 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `80102618` | `AEnHustler_ExecKieru` | exec handler of state 0x9 in the AEnHustler state table (803697F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `80102DA0` | `StaticInit_AEnHustlerStateTable` | .ctors entry: copies the PTMF templates into the AEnHustler state table at 803697F0 (the table AEnHustler_ExecState/AEnHustler_EnterState index) |
| `80103C00` | `AEnFamily_EnterKieru` | enter handler of state 0x6 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `80103D88` | `AEnFamily_ExecKieru` | exec handler of state 0x6 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `80103DEC` | `AEnFamily_EnterHokan` | enter handler of state 0x7 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "HOKAN" via the SetActionByName wrapper EnThought_SetAction |
| `80103E64` | `AEnFamily_ExecHokan` | exec handler of state 0x7 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "HOKAN" |
| `80104018` | `AEnFamily_EnterSimeru` | enter handler of state 0x9 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "SIMERU" via the SetActionByName wrapper EnThought_SetAction |
| `801040FC` | `AEnFamily_ExecSimeru` | exec handler of state 0x9 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "SIMERU" |
| `80104440` | `AEnFamily_EnterOkiru` | enter handler of state 0xB in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "OKIRU" via the SetActionByName wrapper EnThought_SetAction |
| `80104538` | `AEnFamily_ExecOkiru` | exec handler of state 0xB in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OKIRU" |
| `801047A0` | `AEnFamily_EnterKamaeru3` | enter handler of state 0xD in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "KAMAERU3" via the SetActionByName wrapper EnThought_SetAction |
| `80104854` | `AEnFamily_ExecKamaeru3` | exec handler of state 0xD in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KAMAERU3" |
| `80104AC4` | `AEnFamily_EnterDamage2` | enter handler of state 0xE in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "DAMAGE2" via the SetActionByName wrapper EnThought_SetAction |
| `80104AF4` | `AEnFamily_ExecDamage2` | exec handler of state 0xE in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "DAMAGE2" |
| `80104BD4` | `AEnFamily_EnterHaihai` | enter handler of state 0xF in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "HAIHAI" via the SetActionByName wrapper EnThought_SetAction |
| `80104C0C` | `AEnFamily_ExecHaihai` | exec handler of state 0xF in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "HAIHAI" |
| `80104CF0` | `AEnFamily_EnterOroro` | enter handler of state 0x10 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "ORORO" via the SetActionByName wrapper EnThought_SetAction |
| `80104D20` | `AEnFamily_ExecOroro` | exec handler of state 0x10 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "ORORO" |
| `80104E40` | `AEnFamily_EnterTyakasu` | enter handler of state 0x11 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); sets the character action "TYAKASU" via the SetActionByName wrapper EnThought_SetAction |
| `80104E70` | `AEnFamily_ExecTyakasu` | exec handler of state 0x11 in the AEnFamily state table (80369D54, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "TYAKASU" |
| `80106AE0` | `StaticInit_AEnBarbellStateTable` | .ctors entry: copies the PTMF templates into the AEnBarbell state table at 8036A3C8 (the table AEnBarbell_ExecState/AEnBarbell_EnterState index) |
| `8010735C` | `AEnDog_EnterOkiru` | enter handler of state 0x4 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "OKIRU" via the SetActionByName wrapper EnThought_SetAction |
| `801073C8` | `AEnDog_ExecOkiru` | exec handler of state 0x4 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OKIRU" |
| `8010742C` | `AEnDog_EnterHoeru` | enter handler of state 0x5 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "HOERU" via the SetActionByName wrapper EnThought_SetAction |
| `8010746C` | `AEnDog_ExecHoeru` | exec handler of state 0x5 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "HOERU" |
| `801075CC` | `AEnDog_EnterAruku` | enter handler of state 0x6 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "ARUKU" via the SetActionByName wrapper EnThought_SetAction |
| `80107604` | `AEnDog_ExecAruku` | exec handler of state 0x6 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "ARUKU" |
| `801077B8` | `AEnDog_EnterUnclinch` | enter handler of state 0x7 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "UNCLINCH" via the SetActionByName wrapper EnThought_SetAction |
| `8010787C` | `AEnDog_ExecUnclinch` | exec handler of state 0x7 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "UNCLINCH" |
| `80107910` | `AEnDog_EnterUnclinc2` | enter handler of state 0x8 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "UNCLINC2" via the SetActionByName wrapper EnThought_SetAction |
| `801079D4` | `AEnDog_ExecUnclinc2` | exec handler of state 0x8 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "UNCLINC2" |
| `80107A68` | `AEnDog_EnterTatu2` | enter handler of state 0x9 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "TATU2" via the SetActionByName wrapper EnThought_SetAction |
| `80107A98` | `AEnDog_ExecTatu2` | exec handler of state 0x9 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "TATU2" |
| `80107B7C` | `AEnDog_EnterAruku2_S0A` | enter handler of state 0xA in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "ARUKU2" via the SetActionByName wrapper EnThought_SetAction |
| `80107BB4` | `AEnDog_ExecAruku2_S0A` | exec handler of state 0xA in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "ARUKU2" |
| `80107D18` | `AEnDog_EnterChance` | enter handler of state 0xB in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "CHANCE" via the SetActionByName wrapper EnThought_SetAction |
| `80107D54` | `AEnDog_ExecChance` | exec handler of state 0xB in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CHANCE" |
| `80107F14` | `AEnDog_EnterKieru` | enter handler of state 0xC in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `8010809C` | `AEnDog_ExecKieru` | exec handler of state 0xC in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `801082DC` | `AEnDog_EnterAruku2_S0F` | enter handler of state 0xF in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "ARUKU2" via the SetActionByName wrapper EnThought_SetAction |
| `80108328` | `AEnDog_ExecAruku2_S0F` | exec handler of state 0xF in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "ARUKU2" |
| `8010850C` | `AEnDog_EnterWait` | enter handler of state 0x10 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "WAIT" via the SetActionByName wrapper EnThought_SetAction |
| `8010853C` | `AEnDog_ExecWait` | exec handler of state 0x10 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WAIT" |
| `80108634` | `AEnDog_EnterAttack` | enter handler of state 0x11 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); sets the character action "ATTACK" via the SetActionByName wrapper EnThought_SetAction |
| `80108684` | `AEnDog_ExecAttack` | exec handler of state 0x11 in the AEnDog state table (8036A6F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "ATTACK" |
| `80109FAC` | `StaticInit_AEnSkullStateTable` | .ctors entry: copies the PTMF templates into the AEnSkull state table at 8036AD48 (the table AEnSkull_ExecState/AEnSkull_EnterState index) |
| `8010A5B4` | `StaticInit_AEnESkullStateTable` | .ctors entry: copies the PTMF templates into the AEnESkull state table at 8036B0C0 (the table AEnESkull_ExecState/AEnESkull_EnterState index) |
| `8010A774` | `AEnEBone_EnterFlyc` | enter handler of state 0x1 in the AEnEBone state table (8036B568, 0x1C-byte entries filled by its .ctors init); sets the character action "FLYC" via the SetActionByName wrapper EnThought_SetAction |
| `8010A870` | `AEnEBone_ExecFlyc` | exec handler of state 0x1 in the AEnEBone state table (8036B568, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FLYC" |
| `8010AA64` | `StaticInit_AEnEBoneStateTable` | .ctors entry: copies the PTMF templates into the AEnEBone state table at 8036B568 (the table AEnEBone_ExecState/AEnEBone_EnterState index) |
| `8010ADD8` | `AEnTwins_EnterNormal` | enter handler of state 0x1 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8010AE08` | `AEnTwins_ExecNormal` | exec handler of state 0x1 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8010AEB4` | `AEnTwins_EnterOtiru` | enter handler of state 0x2 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); sets the character action "OTIRU" via the SetActionByName wrapper EnThought_SetAction |
| `8010B038` | `AEnTwins_ExecOtiru` | exec handler of state 0x2 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OTIRU" |
| `8010B2F4` | `AEnTwins_EnterKieru` | enter handler of state 0x4 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `8010B47C` | `AEnTwins_ExecKieru` | exec handler of state 0x4 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `8010B4E0` | `AEnTwins_EnterNothing` | enter handler of state 0x5 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); sets the character action "NOTHING" via the SetActionByName wrapper EnThought_SetAction |
| `8010B58C` | `AEnTwins_ExecNothing` | exec handler of state 0x5 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NOTHING" |
| `8010B6D4` | `AEnTwins_EnterAppear2` | enter handler of state 0x6 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); sets the character action "APPEAR2" via the SetActionByName wrapper EnThought_SetAction |
| `8010B768` | `AEnTwins_ExecAppear2` | exec handler of state 0x6 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "APPEAR2" |
| `8010B7CC` | `AEnTwins_EnterAppear1` | enter handler of state 0x7 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); sets the character action "APPEAR1" via the SetActionByName wrapper EnThought_SetAction |
| `8010B9C4` | `AEnTwins_ExecAppear1` | exec handler of state 0x7 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "APPEAR1" |
| `8010BA28` | `AEnTwins_EnterLetsgo` | enter handler of state 0x8 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); sets the character action "LETSGO" via the SetActionByName wrapper EnThought_SetAction |
| `8010BA58` | `AEnTwins_ExecLetsgo` | exec handler of state 0x8 in the AEnTwins state table (8036B830, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "LETSGO" |
| `8010C5D4` | `AEnToy_EnterAppear` | enter handler of state 0x0 in the AEnToy state table (8036BD10, 0x1C-byte entries filled by its .ctors init); sets the character action "APPEAR" via the SetActionByName wrapper EnThought_SetAction |
| `8010C750` | `AEnToy_ExecAppear` | exec handler of state 0x0 in the AEnToy state table (8036BD10, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "APPEAR" |
| `8010C8C4` | `StaticInit_AEnToyStateTable` | .ctors entry: copies the PTMF templates into the AEnToy state table at 8036BD10 (the table AEnToy_ExecState/AEnToy_EnterState index) |
| `8010C900` | `AEnToy_DtorThunk` | this-adjusting thunk (subi r3 by 0x14) that branches to AEnToy_Dtor; it sits in __vt__6AEnToy[12] |
| `8010D19C` | `AEnBuilder_EnterKieru` | enter handler of state 0x5 in the AEnBuilder state table (8036C020, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `8010D324` | `AEnBuilder_ExecKieru` | exec handler of state 0x5 in the AEnBuilder state table (8036C020, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `8010D81C` | `AEnBuilder_EnterDash` | enter handler of state 0x9 in the AEnBuilder state table (8036C020, 0x1C-byte entries filled by its .ctors init); sets the character action "DASH" via the SetActionByName wrapper EnThought_SetAction |
| `8010D87C` | `AEnBuilder_ExecDash` | exec handler of state 0x9 in the AEnBuilder state table (8036C020, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "DASH" |
| `8010E2A4` | `AEnBuilder_EnterTyakasu` | enter handler of state 0xE in the AEnBuilder state table (8036C020, 0x1C-byte entries filled by its .ctors init); sets the character action "TYAKASU" via the SetActionByName wrapper EnThought_SetAction |
| `8010E2E4` | `AEnBuilder_ExecTyakasu` | exec handler of state 0xE in the AEnBuilder state table (8036C020, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "TYAKASU" |
| `8010EE50` | `StaticInit_AEnBuilderStateTable` | .ctors entry: copies the PTMF templates into the AEnBuilder state table at 8036C020 (the table AEnBuilder_ExecState/AEnBuilder_EnterState index) |
| `80110874` | `AEnItemBomb_Explode` | called from AEnItemBomb vtable slots 32/33: emits Effect_EmitBbbm (type 2 when the character's +0x3C is 0xD0, else type 1) at the character position and calls Camera_Shake on the main camera |
| `80110B94` | `AEnHeartItemEscape_Dtor` | slot 2 of __vt__18AEnHeartItemEscape; stores the class vtable, then calls __dt__11EnHeartItemFv and EnemyStrategy_OperatorDelete (destructor shape) |
| `80110E3C` | `AEnItemBomb_DtorThunk` | this-adjusting thunk (subi r3 by 0x148) that branches to AEnItemBomb_Dtor; it sits in __vt__11AEnItemBomb[39] |
| `80110E44` | `AEnHeartItemEscape_DtorThunk` | this-adjusting thunk (subi r3 by 0x148) that branches to AEnHeartItemEscape_Dtor; it sits in __vt__18AEnHeartItemEscape[39] |
| `80110E4C` | `AEnNegativeItemRandom_DtorThunk` | this-adjusting thunk (subi r3 by 0x148) that branches to AEnNegativeItemRandom_Dtor; it sits in __vt__21AEnNegativeItemRandom[39] |
| `80111538` | `StaticInit_AGeSimple1StateTable` | .ctors entry: copies the PTMF templates into the AGeSimple1 state table at 8036CEC8 (the table AGeSimple1_ExecState/AGeSimple1_EnterState index) |
| `80111C0C` | `StaticInit_AGeSimple2StateTable` | .ctors entry: copies the PTMF templates into the AGeSimple2 state table at 8036D1A0 (the table AGeSimple2_ExecState/AGeSimple2_EnterState index) |
| `801121F4` | `AGeMinigame1_PlaceAtPathPoint` | only caller is an AGeMinigame1 state handler: reads pnt0_x/pnt0_y/pnt0_z from the generator's path data (ToolData_GetFloat), checks the room and calls Character_SetPos |
| `8011231C` | `AGeMinigame1_OpenGate` | formats "gate%d", finds that character with Character_FindByName, sets its action "OPEN" with Character_SetActionByName and emits a particle at it; called from an AGeMinigame1 state |
| `801124B4` | `StaticInit_AGeMinigame1StateTable` | .ctors entry: copies the PTMF templates into the AGeMinigame1 state table at 8036D3D0 (the table AGeMinigame1_ExecState/AGeMinigame1_EnterState index) |
| `801133F0` | `AGeHideSeek_PlaceAtPathPoint` | called from three AGeHideSeek state handlers: reads pnt0_x/pnt0_y/pnt0_z of the path (Character_GetPathData + ToolData_GetFloat) and moves the character there with Character_SetPos |
| `8011351C` | `StaticInit_AGeHideSeekStateTable` | .ctors entry: copies the PTMF templates into the AGeHideSeek state table at 8036D618 (the table AGeHideSeek_ExecState/AGeHideSeek_EnterState index) |
| `801149B8` | `Demo_PlayByName` | event-script PDEMO tag handler (event_scripts.md tag 70 calls it with the name): strcmp over the 78-entry, 0x18-stride demo table at 0x80373AA4 ("donyu", "oodemo01", "codemo01" ...) and calls Demo_Play with the matching index |
| `80114A58` | `Demo_Play` | starts demo number N from the table at 0x80373AA4: copies the entry's mode word (+0x14), sets the demo globals (index 0x804D8D24, 640x480 screen size, active flag 0x804D8D18) and queues its archive load (Demo_QueueArchiveLoad); also called by Demo_PlayByName and SceneOp |
| `80124BE4` | `SaEnTelesaBase_Ctor` | calls SaEnZakoUtility_Ctor, stores the vtable at 0x80374274 (RTTI "SaEnTelesaBase") at this+0x60 and calls fn_8012526C; called by SaEnTelesa_Ctor and SaEnKoopaTelesa_Ctor |
| `80124C34` | `SaEnTelesaBase_Dtor` | stores the SaEnTelesaBase vtable at this+0x60, runs SaEnZakoUtility_Dtor and deletes when the flag is positive; destructor slot of that vtable, called by SaEnTelesa_Dtor and SaEnKoopaTelesa_Dtor |
| `80125548` | `SaEnDust_EnterDust` | enter handler of state 0x0 in the SaEnDust state table (803742F8, 0x1C-byte entries filled by its .ctors init); sets the character action "DUST" via the SetActionByName wrapper EnThought_SetAction |
| `8012560C` | `SaEnDust_ExecDust` | exec handler of state 0x0 in the SaEnDust state table (803742F8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "DUST" |
| `80125934` | `StaticInit_SaEnDustStateTable` | .ctors entry: copies the PTMF templates into the SaEnDust state table at 803742F8 (the table SaEnDust_ExecState/SaEnDust_EnterState index) |
| `80125DA0` | `StaticInit_SaEnCandleStateTable` | .ctors entry: copies the PTMF templates into the SaEnCandle state table at 80374558 (the table SaEnCandle_ExecState/SaEnCandle_EnterState index) |
| `80126078` | `SaEnKoopaTelesa_EnterNormal_S00` | enter handler of state 0x0 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8012625C` | `SaEnKoopaTelesa_ExecNormal_S00` | exec handler of state 0x0 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8012629C` | `SaEnKoopaTelesa_EnterOutKopa` | enter handler of state 0x2 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); sets the character action "OUT_KOPA" via the SetActionByName wrapper EnThought_SetAction |
| `8012639C` | `SaEnKoopaTelesa_ExecOutKopa` | exec handler of state 0x2 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OUT_KOPA" |
| `80126430` | `SaEnKoopaTelesa_EnterInKopa` | enter handler of state 0x5 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); sets the character action "IN_KOPA" via the SetActionByName wrapper EnThought_SetAction |
| `801264E8` | `SaEnKoopaTelesa_ExecInKopa` | exec handler of state 0x5 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "IN_KOPA" |
| `80126524` | `SaEnKoopaTelesa_EnterNormal_S01` | enter handler of state 0x1 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80126568` | `SaEnKoopaTelesa_ExecNormal_S01` | exec handler of state 0x1 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80126994` | `SaEnKoopaTelesa_EnterNigeru` | enter handler of state 0x3 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); sets the character action "NIGERU" via the SetActionByName wrapper EnThought_SetAction |
| `80126A60` | `SaEnKoopaTelesa_ExecNigeru` | exec handler of state 0x3 in the SaEnKoopaTelesa state table (80374818, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NIGERU" |
| `8012770C` | `StaticInit_SaEnKoopaTelesaStateTable` | .ctors entry: copies the PTMF templates into the SaEnKoopaTelesa state table at 80374818 (the table SaEnKoopaTelesa_ExecState/SaEnKoopaTelesa_EnterState index) |
| `80127868` | `SaEnKoopaTelesa_DtorThunk` | this-adjusting thunk (subi r3 by 0x1c8) that branches to SaEnKoopaTelesa_Dtor; it sits in __vt__15SaEnKoopaTelesa[32] |
| `8012E304` | `StaticInit_SaEnDancer2StateTable` | .ctors entry: copies the PTMF templates into the SaEnDancer2 state table at 80377548 (the table SaEnDancer2_ExecState/SaEnDancer2_EnterState index) |
| `80130F44` | `SaEnTelesa_EnterAppear` | enter handler of state 0x0 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "APPEAR" via the SetActionByName wrapper EnThought_SetAction |
| `80131330` | `SaEnTelesa_ExecAppear` | exec handler of state 0x0 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "APPEAR" |
| `80131370` | `SaEnTelesa_EnterWarau_S03` | enter handler of state 0x3 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "WARAU" via the SetActionByName wrapper EnThought_SetAction |
| `80131518` | `SaEnTelesa_ExecWarau_S03` | exec handler of state 0x3 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WARAU" |
| `801316B4` | `SaEnTelesa_EnterWarau_S04` | enter handler of state 0x4 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "WARAU" via the SetActionByName wrapper EnThought_SetAction |
| `801317C8` | `SaEnTelesa_ExecWarau_S04` | exec handler of state 0x4 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WARAU" |
| `80131940` | `SaEnTelesa_EnterNormal_S01` | enter handler of state 0x1 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8013199C` | `SaEnTelesa_ExecNormal_S01` | exec handler of state 0x1 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `801320D8` | `SaEnTelesa_EnterFuseru` | enter handler of state 0x5 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "FUSERU" via the SetActionByName wrapper EnThought_SetAction |
| `801321D4` | `SaEnTelesa_EnterNormal_S02` | enter handler of state 0x2 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `801322A4` | `SaEnTelesa_ExecNormal_S02` | exec handler of state 0x2 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80132410` | `SaEnTelesa_ExecFuseru` | exec handler of state 0x5 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FUSERU" |
| `801324C4` | `SaEnTelesa_EnterTere` | enter handler of state 0x6 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "TERE" via the SetActionByName wrapper EnThought_SetAction |
| `8013250C` | `SaEnTelesa_ExecTere` | exec handler of state 0x6 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "TERE" |
| `80132614` | `SaEnTelesa_EnterNigeru_S07` | enter handler of state 0x7 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "NIGERU" via the SetActionByName wrapper EnThought_SetAction |
| `80132810` | `SaEnTelesa_ExecNigeru_S07` | exec handler of state 0x7 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NIGERU" |
| `801329A4` | `SaEnTelesa_EnterNigeru_S08` | enter handler of state 0x8 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "NIGERU" via the SetActionByName wrapper EnThought_SetAction |
| `80132A54` | `SaEnTelesa_ExecNigeru_S08` | exec handler of state 0x8 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NIGERU" |
| `80132C8C` | `SaEnTelesa_EnterNormal_S09` | enter handler of state 0x9 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80132D60` | `SaEnTelesa_ExecNormal_S09` | exec handler of state 0x9 in the SaEnTelesa state table (803782F0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `801352D4` | `StaticInit_SaEnTelesaStateTable` | .ctors entry: copies the PTMF templates into the SaEnTelesa state table at 803782F0 (the table SaEnTelesa_ExecState/SaEnTelesa_EnterState index) |
| `801354F8` | `SaEnTelesa_DtorThunk` | this-adjusting thunk (subi r3 by 0x1c8) that branches to SaEnTelesa_Dtor; it sits in __vt__10SaEnTelesa[32] |
| `80136658` | `SaEnRat3_EnterNormal_S00` | enter handler of state 0x0 in the SaEnRat3 state table (803788A0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `801367D4` | `SaEnRat3_ExecNormal_S00` | exec handler of state 0x0 in the SaEnRat3 state table (803788A0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80136918` | `SaEnRat3_EnterNormal_S03` | enter handler of state 0x3 in the SaEnRat3 state table (803788A0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `801369C8` | `SaEnRat3_ExecNormal_S03` | exec handler of state 0x3 in the SaEnRat3 state table (803788A0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80136FF8` | `StaticInit_SaEnRat3StateTable` | .ctors entry: copies the PTMF templates into the SaEnRat3 state table at 803788A0 (the table SaEnRat3_ExecState/SaEnRat3_EnterState index) |
| `801377BC` | `SaEnBossTelesa_EnterRakka` | enter handler of state 0x1 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); sets the character action "RAKKA" via the SetActionByName wrapper EnThought_SetAction |
| `80137844` | `SaEnBossTelesa_ExecRakka` | exec handler of state 0x1 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "RAKKA" |
| `801378A8` | `SaEnBossTelesa_EnterWarau_S0A` | enter handler of state 0xA in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); sets the character action "WARAU" via the SetActionByName wrapper EnThought_SetAction |
| `801379A8` | `SaEnBossTelesa_ExecWarau_S0A` | exec handler of state 0xA in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WARAU" |
| `80137C70` | `SaEnBossTelesa_EnterWarau_S09` | enter handler of state 0x9 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); sets the character action "WARAU" via the SetActionByName wrapper EnThought_SetAction |
| `80137CA0` | `SaEnBossTelesa_ExecWarau_S09` | exec handler of state 0x9 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WARAU" |
| `80137DB8` | `SaEnBossTelesa_EnterFly02` | enter handler of state 0x7 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); sets the character action "FLY02" via the SetActionByName wrapper EnThought_SetAction |
| `80137E24` | `SaEnBossTelesa_ExecFly02` | exec handler of state 0x7 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FLY02" |
| `80138648` | `SaEnBossTelesa_EnterMukumuku` | enter handler of state 0x4 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); sets the character action "MUKUMUKU" via the SetActionByName wrapper EnThought_SetAction |
| `801386D4` | `SaEnBossTelesa_ExecMukumuku` | exec handler of state 0x4 in the SaEnBossTelesa state table (80378CD8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "MUKUMUKU" |
| `8013A3AC` | `StaticInit_SaEnBossTelesaStateTable` | .ctors entry: copies the PTMF templates into the SaEnBossTelesa state table at 80378CD8 (the table SaEnBossTelesa_ExecState/SaEnBossTelesa_EnterState index) |
| `8013A690` | `SaEnBossTelesa_DtorThunk` | this-adjusting thunk (subi r3 by 0x1c8) that branches to SaEnBossTelesa_Dtor; it sits in __vt__14SaEnBossTelesa[32] |
| `8013ABD8` | `SaEnBossMiniTelesa_EnterNigeru` | enter handler of state 0x9 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "NIGERU" via the SetActionByName wrapper EnThought_SetAction |
| `8013ADA4` | `SaEnBossMiniTelesa_ExecNigeru` | exec handler of state 0x9 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NIGERU" |
| `8013ADDC` | `SaEnBossMiniTelesa_EnterNormal_S01` | enter handler of state 0x1 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8013AE7C` | `SaEnBossMiniTelesa_ExecNormal_S01` | exec handler of state 0x1 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8013B3A0` | `SaEnBossMiniTelesa_EnterFuseru` | enter handler of state 0x2 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "FUSERU" via the SetActionByName wrapper EnThought_SetAction |
| `8013B49C` | `SaEnBossMiniTelesa_ExecFuseru` | exec handler of state 0x2 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FUSERU" |
| `8013B4F0` | `SaEnBossMiniTelesa_EnterTere` | enter handler of state 0x3 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "TERE" via the SetActionByName wrapper EnThought_SetAction |
| `8013B538` | `SaEnBossMiniTelesa_ExecTere` | exec handler of state 0x3 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "TERE" |
| `8013BE7C` | `SaEnBossMiniTelesa_EnterGather` | enter handler of state 0x7 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "GATHER" via the SetActionByName wrapper EnThought_SetAction |
| `8013BF80` | `SaEnBossMiniTelesa_ExecGather` | exec handler of state 0x7 in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "GATHER" |
| `8013C360` | `SaEnBossMiniTelesa_EnterNormal_S0B` | enter handler of state 0xB in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8013C458` | `SaEnBossMiniTelesa_ExecNormal_S0B` | exec handler of state 0xB in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8013C63C` | `SaEnBossMiniTelesa_EnterWarau_S0C` | enter handler of state 0xC in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "WARAU" via the SetActionByName wrapper EnThought_SetAction |
| `8013C6D4` | `SaEnBossMiniTelesa_ExecWarau_S0C` | exec handler of state 0xC in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WARAU" |
| `8013C754` | `SaEnBossMiniTelesa_EnterWarau_S0D` | enter handler of state 0xD in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); sets the character action "WARAU" via the SetActionByName wrapper EnThought_SetAction |
| `8013C7A4` | `SaEnBossMiniTelesa_ExecWarau_S0D` | exec handler of state 0xD in the SaEnBossMiniTelesa state table (803792D0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WARAU" |
| `8013D508` | `StaticInit_SaEnBossMiniTelesaStateTable` | .ctors entry: copies the PTMF templates into the SaEnBossMiniTelesa state table at 803792D0 (the table SaEnBossMiniTelesa_ExecState/SaEnBossMiniTelesa_EnterState index) |
| `801418C0` | `SaEnDancer_EnterNormal` | enter handler of state 0x0 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80141AF0` | `SaEnDancer_ExecNormal` | exec handler of state 0x0 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014208C` | `SaEnDancer_EnterKamae1` | enter handler of state 0xE in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); sets the character action "KAMAE1" via the SetActionByName wrapper EnThought_SetAction |
| `801420E4` | `SaEnDancer_ExecKamae1` | exec handler of state 0xE in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KAMAE1" |
| `80142314` | `SaEnDancer_EnterKamae0` | enter handler of state 0x11 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); sets the character action "KAMAE0" via the SetActionByName wrapper EnThought_SetAction |
| `80142360` | `SaEnDancer_ExecKamae0` | exec handler of state 0x11 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KAMAE0" |
| `8014239C` | `SaEnDancer_EnterChankama` | enter handler of state 0x13 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); sets the character action "CHANKAMA" via the SetActionByName wrapper EnThought_SetAction |
| `80142450` | `SaEnDancer_ExecChankama` | exec handler of state 0x13 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "CHANKAMA" |
| `80142504` | `SaEnDancer_EnterRechanka` | enter handler of state 0x14 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); sets the character action "RECHANKA" via the SetActionByName wrapper EnThought_SetAction |
| `80142550` | `SaEnDancer_ExecRechanka` | exec handler of state 0x14 in the SaEnDancer state table (80379D18, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "RECHANKA" |
| `80142C7C` | `StaticInit_SaEnDancerStateTable` | .ctors entry: copies the PTMF templates into the SaEnDancer state table at 80379D18 (the table SaEnDancer_ExecState/SaEnDancer_EnterState index) |
| `80143014` | `SaEnZakoUtility_Ctor` | stores the vtable at 0x8037A29C (RTTI 0x804D6028 "SaEnZakoUtility") at this+0x60 and initialises +4/+8/+0xC/+0x41; called by ten enemy constructors (EnBanana_Ctor, EnElementJewel_Ctor ...) |
| `80143040` | `SaEnZakoUtility_Dtor` | stores the SaEnZakoUtility vtable at this+0x60, then operator delete when the flag is positive (destructor shape); it is the vtable's own destructor slot and is called by 28 enemy destructors |
| `80145B24` | `SaEnSituji_EnterNormal` | enter handler of state 0x0 in the SaEnSituji state table (8037A424, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80145CD8` | `SaEnSituji_ExecNormal` | exec handler of state 0x0 in the SaEnSituji state table (8037A424, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80146674` | `SaEnSituji_EnterHetaru` | enter handler of state 0x10 in the SaEnSituji state table (8037A424, 0x1C-byte entries filled by its .ctors init); sets the character action "HETARU" via the SetActionByName wrapper EnThought_SetAction |
| `801466F8` | `SaEnSituji_ExecHetaru` | exec handler of state 0x10 in the SaEnSituji state table (8037A424, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "HETARU" |
| `801472AC` | `StaticInit_SaEnSitujiStateTable` | .ctors entry: copies the PTMF templates into the SaEnSituji state table at 8037A424 (the table SaEnSituji_ExecState/SaEnSituji_EnterState index) |
| `801489E4` | `SaEnCook_EnterNormal_S00` | enter handler of state 0x0 in the SaEnCook state table (8037A9C8, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80148AD0` | `SaEnCook_ExecNormal_S00` | exec handler of state 0x0 in the SaEnCook state table (8037A9C8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80148B1C` | `SaEnCook_EnterNormal_S01` | enter handler of state 0x1 in the SaEnCook state table (8037A9C8, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80148B4C` | `SaEnCook_ExecNormal_S01` | exec handler of state 0x1 in the SaEnCook state table (8037A9C8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80149048` | `SaEnCook_EnterKieru` | enter handler of state 0x8 in the SaEnCook state table (8037A9C8, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `801491D0` | `SaEnCook_ExecKieru` | exec handler of state 0x8 in the SaEnCook state table (8037A9C8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `80149A3C` | `StaticInit_SaEnCookStateTable` | .ctors entry: copies the PTMF templates into the SaEnCook state table at 8037A9C8 (the table SaEnCook_ExecState/SaEnCook_EnterState index) |
| `80149E64` | `SaEnEater_EnterNormal_S00` | enter handler of state 0x0 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80149F00` | `SaEnEater_ExecNormal_S00` | exec handler of state 0x0 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014A0C8` | `SaEnEater_EnterNormal_S01` | enter handler of state 0x1 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014A10C` | `SaEnEater_ExecNormal_S01` | exec handler of state 0x1 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014A178` | `SaEnEater_EnterEat01` | enter handler of state 0x2 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); sets the character action "EAT01" via the SetActionByName wrapper EnThought_SetAction |
| `8014A1C4` | `SaEnEater_ExecEat01` | exec handler of state 0x2 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "EAT01" |
| `8014A258` | `SaEnEater_EnterKyoro2` | enter handler of state 0x4 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); sets the character action "KYORO2" via the SetActionByName wrapper EnThought_SetAction |
| `8014A2EC` | `SaEnEater_ExecKyoro2` | exec handler of state 0x4 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KYORO2" |
| `8014A590` | `SaEnEater_EnterTaore01` | enter handler of state 0xD in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); sets the character action "TAORE01" via the SetActionByName wrapper EnThought_SetAction |
| `8014A5E4` | `SaEnEater_ExecTaore01` | exec handler of state 0xD in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "TAORE01" |
| `8014A76C` | `SaEnEater_EnterKieru` | enter handler of state 0x7 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `8014A8F4` | `SaEnEater_ExecKieru` | exec handler of state 0x7 in the SaEnEater state table (8037AE28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `8014B70C` | `StaticInit_SaEnEaterStateTable` | .ctors entry: copies the PTMF templates into the SaEnEater state table at 8037AE28 (the table SaEnEater_ExecState/SaEnEater_EnterState index) |
| `8014BCBC` | `SaEnFood_EnterNormal_S00` | enter handler of state 0x0 in the SaEnFood state table (8037B200, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014BDAC` | `SaEnFood_ExecNormal_S00` | exec handler of state 0x0 in the SaEnFood state table (8037B200, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014BF08` | `SaEnFood_EnterNormal_S03` | enter handler of state 0x3 in the SaEnFood state table (8037B200, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014BFA8` | `SaEnFood_ExecNormal_S03` | exec handler of state 0x3 in the SaEnFood state table (8037B200, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014C58C` | `StaticInit_SaEnFoodStateTable` | .ctors entry: copies the PTMF templates into the SaEnFood state table at 8037B200 (the table SaEnFood_ExecState/SaEnFood_EnterState index) |
| `8014C690` | `SaEnBatBase_Ctor` | stores __vt__11SaEnBatBase at this+0x60 after the AEnZakoBase_Ctor base; called by SaEnBat_Ctor and SaEnBat2_Ctor |
| `8014C87C` | `SaEnBatBase_EnterNormal_S00` | enter handler of state 0x0 in the SaEnBatBase state table (8037B518, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014C97C` | `SaEnBatBase_ExecNormal_S00` | exec handler of state 0x0 in the SaEnBatBase state table (8037B518, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014CC54` | `SaEnBatBase_EnterNormal_S05` | enter handler of state 0x5 in the SaEnBatBase state table (8037B518, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014CCAC` | `SaEnBatBase_ExecNormal_S05` | exec handler of state 0x5 in the SaEnBatBase state table (8037B518, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014CFA8` | `StaticInit_SaEnBatBaseStateTable` | .ctors entry: copies the PTMF templates into the SaEnBatBase state table at 8037B518 (the table SaEnBatBase_ExecState/SaEnBatBase_EnterState index) |
| `8014D0B4` | `SaEnBatBase_DtorThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to SaEnBatBase_Dtor; it sits in __vt__11SaEnBatBase[6] |
| `8014D2C0` | `SaEnKeito1_EnterWait` | enter handler of state 0x0 in the SaEnKeito1 state table (8037B848, 0x1C-byte entries filled by its .ctors init); sets the character action "WAIT" via the SetActionByName wrapper EnThought_SetAction |
| `8014D3C8` | `SaEnKeito1_ExecWait` | exec handler of state 0x0 in the SaEnKeito1 state table (8037B848, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WAIT" |
| `8014D4BC` | `SaEnKeito1_EnterKaiten` | enter handler of state 0x3 in the SaEnKeito1 state table (8037B848, 0x1C-byte entries filled by its .ctors init); sets the character action "KAITEN" via the SetActionByName wrapper EnThought_SetAction |
| `8014D4EC` | `SaEnKeito1_ExecKaiten` | exec handler of state 0x3 in the SaEnKeito1 state table (8037B848, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KAITEN" |
| `8014DF7C` | `StaticInit_SaEnKeito1StateTable` | .ctors entry: copies the PTMF templates into the SaEnKeito1 state table at 8037B848 (the table SaEnKeito1_ExecState/SaEnKeito1_EnterState index) |
| `8014E50C` | `SaEnWaiter_EnterNormal` | enter handler of state 0x1 in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014E598` | `SaEnWaiter_ExecNormal` | exec handler of state 0x1 in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014E8A4` | `SaEnWaiter_EnterMoru` | enter handler of state 0xB in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); sets the character action "MORU" via the SetActionByName wrapper EnThought_SetAction |
| `8014E958` | `SaEnWaiter_ExecMoru` | exec handler of state 0xB in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "MORU" |
| `8014E9F8` | `SaEnWaiter_EnterOrooro` | enter handler of state 0xE in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); sets the character action "OROORO" via the SetActionByName wrapper EnThought_SetAction |
| `8014EA3C` | `SaEnWaiter_ExecOrooro` | exec handler of state 0xE in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OROORO" |
| `8014EAF0` | `SaEnWaiter_EnterKieru` | enter handler of state 0xF in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); sets the character action "KIERU" via the SetActionByName wrapper EnThought_SetAction |
| `8014EC8C` | `SaEnWaiter_ExecKieru` | exec handler of state 0xF in the SaEnWaiter state table (8037BC28, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "KIERU" |
| `8014F4A0` | `StaticInit_SaEnWaiterStateTable` | .ctors entry: copies the PTMF templates into the SaEnWaiter state table at 8037BC28 (the table SaEnWaiter_ExecState/SaEnWaiter_EnterState index) |
| `8014F88C` | `SaEnTelephone_EnterNormal_S00` | enter handler of state 0x0 in the SaEnTelephone state table (8037C040, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014F938` | `SaEnTelephone_ExecNormal_S00` | exec handler of state 0x0 in the SaEnTelephone state table (8037C040, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014F9B8` | `SaEnTelephone_EnterNormal_S01` | enter handler of state 0x1 in the SaEnTelephone state table (8037C040, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8014F9E8` | `SaEnTelephone_ExecNormal_S01` | exec handler of state 0x1 in the SaEnTelephone state table (8037C040, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8014FAFC` | `SaEnTelephone_EnterSound` | enter handler of state 0x3 in the SaEnTelephone state table (8037C040, 0x1C-byte entries filled by its .ctors init); sets the character action "SOUND" via the SetActionByName wrapper EnThought_SetAction |
| `8014FB2C` | `SaEnTelephone_ExecSound` | exec handler of state 0x3 in the SaEnTelephone state table (8037C040, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "SOUND" |
| `8014FE30` | `StaticInit_SaEnTelephoneStateTable` | .ctors entry: copies the PTMF templates into the SaEnTelephone state table at 8037C040 (the table SaEnTelephone_ExecState/SaEnTelephone_EnterState index) |
| `80152820` | `SaEnRatBase_Ctor` | stores __vt__11SaEnRatBase at this+0x60 after the AEnZakoBase_Ctor base; called by SaEnRat_Ctor, SaEnRat2_Ctor and SaEnRat3_Ctor |
| `80152AD0` | `SaEnRatBase_EnterSmell` | enter handler of state 0x4 in the SaEnRatBase state table (8037C488, 0x1C-byte entries filled by its .ctors init); sets the character action "SMELL" via the SetActionByName wrapper EnThought_SetAction |
| `80152B98` | `SaEnRatBase_ExecSmell` | exec handler of state 0x4 in the SaEnRatBase state table (8037C488, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "SMELL" |
| `80153018` | `StaticInit_SaEnRatBaseStateTable` | .ctors entry: copies the PTMF templates into the SaEnRatBase state table at 8037C488 (the table SaEnRatBase_ExecState/SaEnRatBase_EnterState index) |
| `80153124` | `SaEnRatBase_DtorThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to SaEnRatBase_Dtor; it sits in __vt__11SaEnRatBase[6] |
| `801536D0` | `StaticInit_TelesaGeneratorStateTable` | .ctors entry: copies the PTMF templates into the TelesaGenerator state table at 8037C760 (the table TelesaGenerator_ExecState/TelesaGenerator_EnterState index) |
| `801539A0` | `SaEnTakara1_EnterNormal_S00` | enter handler of state 0x0 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80153D78` | `SaEnTakara1_ExecNormal_S00` | exec handler of state 0x0 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80153DDC` | `SaEnTakara1_EnterNormal_S02` | enter handler of state 0x2 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80153E78` | `SaEnTakara1_ExecNormal_S02` | exec handler of state 0x2 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80153F48` | `SaEnTakara1_EnterOpen` | enter handler of state 0x3 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); sets the character action "OPEN" via the SetActionByName wrapper EnThought_SetAction |
| `80153F8C` | `SaEnTakara1_ExecOpen` | exec handler of state 0x3 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OPEN" |
| `801540D0` | `SaEnTakara1_EnterWait` | enter handler of state 0x6 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); sets the character action "WAIT" via the SetActionByName wrapper EnThought_SetAction |
| `80154114` | `SaEnTakara1_ExecWait` | exec handler of state 0x6 in the SaEnTakara1 state table (8037CA6C, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WAIT" |
| `801556F8` | `StaticInit_SaEnTakara1StateTable` | .ctors entry: copies the PTMF templates into the SaEnTakara1 state table at 8037CA6C (the table SaEnTakara1_ExecState/SaEnTakara1_EnterState index) |
| `80155A40` | `SaEnTelesa2_EnterAppear` | enter handler of state 0x0 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); sets the character action "APPEAR" via the SetActionByName wrapper EnThought_SetAction |
| `80155B14` | `SaEnTelesa2_ExecAppear` | exec handler of state 0x0 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "APPEAR" |
| `80155B54` | `SaEnTelesa2_EnterNormal` | enter handler of state 0x2 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80155BB4` | `SaEnTelesa2_ExecNormal` | exec handler of state 0x2 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8015618C` | `SaEnTelesa2_EnterFuseru` | enter handler of state 0x3 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); sets the character action "FUSERU" via the SetActionByName wrapper EnThought_SetAction |
| `80156288` | `SaEnTelesa2_ExecFuseru` | exec handler of state 0x3 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FUSERU" |
| `801562DC` | `SaEnTelesa2_EnterTere` | enter handler of state 0x4 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); sets the character action "TERE" via the SetActionByName wrapper EnThought_SetAction |
| `80156324` | `SaEnTelesa2_ExecTere` | exec handler of state 0x4 in the SaEnTelesa2 state table (8037CD90, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "TERE" |
| `80156A00` | `StaticInit_SaEnTelesa2StateTable` | .ctors entry: copies the PTMF templates into the SaEnTelesa2 state table at 8037CD90 (the table SaEnTelesa2_ExecState/SaEnTelesa2_EnterState index) |
| `80156B3C` | `SaEnTelesa2_DtorThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to SaEnTelesa2_Dtor; it sits in __vt__11SaEnTelesa2[6] |
| `80156BA8` | `CoinManager_Init` | called with the CoinManager at 0x803D9604 from fn_801587A0 (boot): creates a solid heap, builds the coin J3DModels (J3DModel_Ctor, fn_801578BC) and adjusts the heap |
| `80156E1C` | `CoinManager_Update` | per-frame update of the CoinManager at 0x803D9604 (called from fn_801587D4, itself called by SceneMainGame_Update): runs fn_80156F10 for each coin and fn_801577B8 |
| `80158620` | `MapCoinMgr_CreateForTool` | MapCoinMgr vtable slot 3: for map tool entries whose "name" is "coin" reads room_no and pos_x/y/z and spawns the coin through fn_801589E4 (same slot-3 role as PECandleMgr_CreateForTool) |
| `8015873C` | `MapCoinMgr_RemoveForTool` | MapCoinMgr vtable slot 4: for a "coin" tool entry calls CoinManager_ReleaseByIndex with the entry index (same slot-4 role as PEFirepMgr_RemoveForTool) |
| `80158A88` | `CoinManager_ReleaseByIndex` | only caller MapCoinMgr_RemoveForTool: walks the active coin list of the CoinManager at 0x803D9604 and moves the coin whose index (+0x70) matches the argument to the free list at +0xDC |
| `80158ED4` | `SaEnRat_EnterNormal_S00` | enter handler of state 0x0 in the SaEnRat state table (8037D1A8, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `80159000` | `SaEnRat_ExecNormal_S00` | exec handler of state 0x0 in the SaEnRat state table (8037D1A8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80159118` | `SaEnRat_EnterNormal_S03` | enter handler of state 0x3 in the SaEnRat state table (8037D1A8, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `801591D4` | `SaEnRat_ExecNormal_S03` | exec handler of state 0x3 in the SaEnRat state table (8037D1A8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80159368` | `StaticInit_SaEnRatStateTable` | .ctors entry: copies the PTMF templates into the SaEnRat state table at 8037D1A8 (the table SaEnRat_ExecState/SaEnRat_EnterState index) |
| `801595BC` | `SaEnRat2_EnterNormal_S00` | enter handler of state 0x0 in the SaEnRat2 state table (8037D450, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `801596E8` | `SaEnRat2_ExecNormal_S00` | exec handler of state 0x0 in the SaEnRat2 state table (8037D450, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8015983C` | `SaEnRat2_EnterNormal_S03` | enter handler of state 0x3 in the SaEnRat2 state table (8037D450, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `801598FC` | `SaEnRat2_ExecNormal_S03` | exec handler of state 0x3 in the SaEnRat2 state table (8037D450, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `80159C20` | `StaticInit_SaEnRat2StateTable` | .ctors entry: copies the PTMF templates into the SaEnRat2 state table at 8037D450 (the table SaEnRat2_ExecState/SaEnRat2_EnterState index) |
| `80159D80` | `RatGenerator_ExecState` | slot of the RatGenerator vtable at 8037D8F4 (RTTI "RatGenerator") through the thunk at 8015A874; looks up the current state in its 0x1C-stride state table (8037D718, 3 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80159DE4` | `RatGenerator_EnterState` | slot of the RatGenerator vtable at 8037D8F4 (RTTI "RatGenerator") through the thunk at 8015A86C; looks up the current state in its 0x1C-stride state table (8037D718, 3 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8015A7D0` | `StaticInit_RatGeneratorStateTable` | .ctors entry: copies the PTMF templates into the 3-entry RatGenerator state table at 0x8037D718 that RatGenerator_ExecState/EnterState index |
| `8015A86C` | `RatGenerator_EnterStateThunk` | this-adjusting thunk (subi r3 by 0x60) that branches to RatGenerator_EnterState; it sits in a secondary vtable |
| `8015A874` | `RatGenerator_ExecStateThunk` | this-adjusting thunk (subi r3 by 0x60) that branches to RatGenerator_ExecState; it sits in a secondary vtable |
| `8015AA64` | `SaEnBat_EnterNormal` | enter handler of state 0x2 in the SaEnBat state table (8037D9B0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8015AAC8` | `SaEnBat_ExecNormal` | exec handler of state 0x2 in the SaEnBat state table (8037D9B0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8015ABF0` | `SaEnBat_EnterFly` | enter handler of state 0x3 in the SaEnBat state table (8037D9B0, 0x1C-byte entries filled by its .ctors init); sets the character action "FLY" via the SetActionByName wrapper EnThought_SetAction |
| `8015AD30` | `SaEnBat_ExecFly` | exec handler of state 0x3 in the SaEnBat state table (8037D9B0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FLY" |
| `8015AE94` | `StaticInit_SaEnBatStateTable` | .ctors entry: copies the PTMF templates into the SaEnBat state table at 8037D9B0 (the table SaEnBat_ExecState/SaEnBat_EnterState index) |
| `8015B108` | `SaEnBat2_EnterNormal` | enter handler of state 0x2 in the SaEnBat2 state table (8037DC48, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8015B178` | `SaEnBat2_ExecNormal` | exec handler of state 0x2 in the SaEnBat2 state table (8037DC48, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8015B2D8` | `SaEnBat2_EnterFly` | enter handler of state 0x3 in the SaEnBat2 state table (8037DC48, 0x1C-byte entries filled by its .ctors init); sets the character action "FLY" via the SetActionByName wrapper EnThought_SetAction |
| `8015B3C4` | `SaEnBat2_ExecFly` | exec handler of state 0x3 in the SaEnBat2 state table (8037DC48, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "FLY" |
| `8015B7DC` | `StaticInit_SaEnBat2StateTable` | .ctors entry: copies the PTMF templates into the SaEnBat2 state table at 8037DC48 (the table SaEnBat2_ExecState/SaEnBat2_EnterState index) |
| `8015BDDC` | `StaticInit_BatGenerator1StateTable` | .ctors entry: copies the PTMF templates into the BatGenerator1 state table at 8037DF08 (the table BatGenerator1_ExecState/BatGenerator1_EnterState index) |
| `8015C214` | `StaticInit_BatGenerator2StateTable` | .ctors entry: copies the PTMF templates into the BatGenerator2 state table at 8037E140 (the table BatGenerator2_ExecState/BatGenerator2_EnterState index) |
| `8015C584` | `SaEnAtBodyPress_EnterOu` | enter handler of state 0x0 in the SaEnAtBodyPress state table (8037E3D8, 0x1C-byte entries filled by its .ctors init); sets the character action "OU" via the SetActionByName wrapper EnThought_SetAction |
| `8015C5E8` | `SaEnAtBodyPress_ExecOu` | exec handler of state 0x0 in the SaEnAtBodyPress state table (8037E3D8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "OU" |
| `8015C8E0` | `SaEnAtBodyPress_EnterPress` | enter handler of state 0x2 in the SaEnAtBodyPress state table (8037E3D8, 0x1C-byte entries filled by its .ctors init); sets the character action "PRESS" via the SetActionByName wrapper EnThought_SetAction |
| `8015C910` | `SaEnAtBodyPress_ExecPress` | exec handler of state 0x2 in the SaEnAtBodyPress state table (8037E3D8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "PRESS" |
| `8015CE38` | `SaEnAtBodyPress_EnterWait` | enter handler of state 0x100 in the SaEnAtBodyPress state table (8037E3D8, 0x1C-byte entries filled by its .ctors init); sets the character action "WAIT" via the SetActionByName wrapper EnThought_SetAction |
| `8015CE68` | `SaEnAtBodyPress_ExecWait` | exec handler of state 0x100 in the SaEnAtBodyPress state table (8037E3D8, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "WAIT" |
| `8015CFF8` | `StaticInit_SaEnAtBodyPressStateTable` | .ctors entry: copies the PTMF templates into the SaEnAtBodyPress state table at 8037E3D8 (the table SaEnAtBodyPress_ExecState/SaEnAtBodyPress_EnterState index) |
| `801606E0` | `ParticleMgr_StopAll` | only caller Effect_StopAll: walks ParticleMgr's emitter ring (+0xAB4 -> +0x2A0, links at +0x20C) calling each emitter's virtual slot at +0x3C |
| `80160748` | `ParticleMgr_StartAll` | only caller Effect_StartAll: walks the same emitter ring as ParticleMgr_StopAll calling the virtual slot at +0x40 |
| `80160978` | `StaticInit_ParticleMgr` | .ctors entry: constructs the LPSDynamics members of ParticleMgr_Instance (fn_80160D60 at +0x4, +0x2B0, +0x55C, +0x808 ...), links each to itself and registers the global object |
| `80160D60` | `LPSDynamics_Ctor` | stores __vt__10EffectBase then __vt__11LPSDynamics at this+0; called by StaticInit_ParticleMgr for each emitter slot |
| `80160EA4` | `LPSDynamics_Stop` | LPSDynamics vtable slot 15 (+0x3C): sets bit 0x100 of the halfword +0xBE; ParticleMgr_StopAll calls this slot on every emitter |
| `80160EB4` | `LPSDynamics_Start` | LPSDynamics vtable slot 16 (+0x40): clears bit 0x100 of +0xBE; ParticleMgr_StartAll calls this slot on every emitter |
| `801628E4` | `Effect_InitAll` | called once from the boot code (fn_8000BFF0): allocates the PEDouble/PETriple/PEQuadruple pools (ctor/dtor pairs passed to the pool builder) and runs the init of every effect manager in the 0x803DA500 block |
| `80162A5C` | `Effect_UpdateAll` | called by SceneMainGame_Update: runs the per-frame update of each effect manager in the 0x803DA500 block (+0xC, +0xD8, +0x14C, +0x21C, +0x37C, +0x3B0) and of lbl_804D8E58 |
| `80162B34` | `Effect_DestroyAll` | called by SceneMainGame_Exit: frees the PEDouble/PETriple/PEQuadruple pools (with their Dtor) and calls each effect manager's teardown, mirroring Effect_InitAll |
| `80162C38` | `Effect_StopAll` | called by Character_StopAll: calls fn_801606E0 on ParticleMgr_Instance and MdlEffectMgr_StopAll on the model-effect manager at 0x803DA8B0 |
| `80162C6C` | `Effect_StartAll` | called by Character_StartAll: counterpart of Effect_StopAll (fn_80160748 on ParticleMgr_Instance, MdlEffectMgr_StartAll on 0x803DA8B0) |
| `80162CA0` | `StaticInit_EffectManagers` | .ctors entry: constructs the effect manager globals (MessageReceiver base, PECandleMgr ... PEFirepMgr vtables) and registers them with __register_global_object |
| `80163048` | `PEQuadruple_Ctor` | stores __vt__10EffectBase then __vt__11PEQuadruple and clears +4/+8; passed as the element constructor of the PEQuadruple pool by Effect_InitAll (with PEQuadruple_Dtor) |
| `801630D4` | `PETriple_Ctor` | stores __vt__10EffectBase then __vt__8PETriple; element constructor of the PETriple pool in Effect_InitAll (with PETriple_Dtor) |
| `8016315C` | `PEDouble_Ctor` | stores __vt__10EffectBase then __vt__8PEDouble and clears +4/+8; element constructor of the PEDouble pool in Effect_InitAll (with PEDouble_Dtor) |
| `80163244` | `MdlImpulseWave_Ctor` | stores __vt__10EffectBase then __vt__14MdlImpulseWave at this+0 |
| `80164368` | `PECandleMgr_Init` | called by Effect_InitAll for the manager at 0x803DA50C: builds a pool of 40 PECandle (0x50 bytes, __ct__8PECandleFv / __dt__8PECandleFv) |
| `80164540` | `PECandleMgr_Destroy` | called by Effect_DestroyAll for the same manager: frees the PECandle pool with __dt__8PECandleFv |
| `80164608` | `PECandleMgr_CreateForTool` | PECandleMgr vtable slot 3: for map tool entries whose "name" is "fire"/"sfire" reads pos_x/y/z, dir_z, arg0-2 and emits candle_moe.pcr / candle_vio.pcr (ps_ball.bti) through ParticleMgr_Emit |
| `80164BB4` | `PECandleMgr_RemoveForTool` | PECandleMgr vtable slot 4: for a "fire"/"sfire" tool entry finds the candle whose entry index (+0x38) matches, stops its emitter and moves it from the active list back to the free list |
| `80164D1C` | `PECandleMgr_PlayNamed` | PECandleMgr vtable slot 5: for the matching "fire"/"sfire" candle builds "<arg>.pcr", fetches it with GameArc_Get and emits it (special cases candle_kie / candle_fat) |
| `801662B4` | `Effect_EmitBbbm` | particle emitter: copies a name triple from the table at 0x8020D150 (bbbm_a..d.pcr / bmbm0N.pcr / bm2bm0N.pcr) and emits it with GameArc_Get + ParticleMgr_Emit; called from AEnSimple2 states and the AEnItemBomb code |
| `8016BF38` | `PEEventEffectMgr_CreateForTool` | PEEventEffectMgr vtable slot 3: reads name/pos/arg0 from a map tool entry and starts the matching looping room effect (taki, river, boseki, funsui, richroom_kira.pcr, iceroom_kira.pcr, spaceroom_*.pcr, warp key_kira.pcr) |
| `8016C70C` | `PEEventEffectMgr_RemoveForTool` | PEEventEffectMgr vtable slot 4: compares the tool entry's name against the same effect names (richroom, iceroom, spaceroom_*, taki, boseki, river, warp, funsui) and stops the matching effect |
| `8016C914` | `PEEventEffectMgr_PlayNamed` | PEEventEffectMgr vtable slot 5: plays one-shot effects selected by a name argument (hanabiLL/L/M/S via Effect_EmitFireworks, ev_ent_kie.pcr, kagusuka.pcr, kp_sui via Effect_EmitSuiWarp, tele_nuke, ereki bbbm_a.pcr, boba.pcr) |
| `8016CF20` | `PEEventEffectMgr_Init` | called by Effect_InitAll for the manager at 0x803DA5D8: builds a 16-entry pool of 0x24-byte effect slots; shares lbl_804D8E2C with PEEventEffectMgr_Update |
| `8016D0A8` | `PEEventEffectMgr_Update` | per-frame update from Effect_UpdateAll for the manager at 0x803DA5D8; checks EvtScr_GetFlag and room position like PEEventEffectMgr_CreateForTool and calls MdlEffect_SpawnAtPos |
| `8016D24C` | `PEEventEffectMgr_Destroy` | called by Effect_DestroyAll for the same manager: frees the slot pool (dtor PEEventEffectSlot_Dtor) |
| `8016DAEC` | `PEFirepMgr_Init` | called by Effect_InitAll for the manager at 0x803DA64C: builds a pool of two 0x48-byte fire slots and pre-loads the fireplace fire via Effect_EmitDanroFire |
| `8016DBD0` | `PEFirepMgr_Update` | per-frame update from Effect_UpdateAll for 0x803DA64C; re-emits the fireplace fire (Effect_EmitDanroFire) and calls PEFirepMgr_UpdateFires |
| `8016DD38` | `PEFirepMgr_Destroy` | called by Effect_DestroyAll for 0x803DA64C: frees the fire slot pool (dtor PEFirepSlot_Dtor) |
| `8016DDA4` | `PEFirepMgr_CreateForTool` | PEFirepMgr vtable slot 3: for tool entries named "burn" reads pos_x/y/z and starts a fireplace fire (Effect_EmitDanroFire, ParticleMgr_Emit) |
| `8016E178` | `PEFirepMgr_RemoveForTool` | PEFirepMgr vtable slot 4: for a "burn" tool entry finds the fire whose entry index (+0x34) matches, stops both emitters and returns it to the free list |
| `8017269C` | `MdlEffectBase_IsFree` | MdlEffectBase vtable slot 12 (shared by all Mdl* effect classes): returns 1 when the in-use bit (bit 0 of +8) is clear; the MdlData*_FindFreeInstance scans test the same bit |
| `801726B0` | `MdlEffectBase_Stop` | MdlEffectBase vtable slot 15 (+0x3C, shared by all Mdl* effects): sets bit 4 of the flag byte +8; called on every instance by the MdlData*_StopAll slots |
| `801726C0` | `MdlEffectBase_Start` | MdlEffectBase vtable slot 16 (+0x40): clears bit 4 of the flag byte +8 set by MdlEffectBase_Stop; called by the MdlData*_StartAll slots |
| `801738F4` | `MdlDataGeneral_FindFreeInstance` | MdlDataGeneral vtable slot 6: returns the first 0x24-byte instance whose in-use bit (bit 0) and bit 3 of +8 are clear, else 0 |
| `80173948` | `MdlDataGeneral_StopAll` | MdlDataGeneral vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `801739C4` | `MdlDataGeneral_StartAll` | MdlDataGeneral vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `80173E1C` | `MdlGeneral_Ctor` | stores __vt__10EffectBase then __vt__10MdlGeneral at this+0 |
| `80173F3C` | `MdlDataPeObakeP_Load` | MdlDataPeObakeP vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (gshadow.btk, gshadow.bpk, gshadow.bmd) |
| `801740D4` | `MdlDataPeObakeP_CalcModels` | MdlDataPeObakeP vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80174178` | `MdlDataPeObakeP_Update` | MdlDataPeObakeP vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `80174294` | `MdlDataPeObakeP_StopAll` | MdlDataPeObakeP vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `80174310` | `MdlDataPeObakeP_StartAll` | MdlDataPeObakeP vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `8017438C` | `MdlDataPeObakeP_FindFreeInstance` | MdlDataPeObakeP vtable slot 6: scans the 0x1C-byte instance array (+8, count +0xC) and returns the first entry whose in-use bit (bit 0 of +8) is clear, else 0 |
| `80174700` | `MdlPeObakeP_Ctor` | stores __vt__10EffectBase then __vt__11MdlPeObakeP at this+0 |
| `80174728` | `MdlDataCobweb_Load` | MdlDataCobweb vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (snet_a.bck, snet_a.bmd, snet_b.bck, snet_b.brk, snet_b.bmd) |
| `801749BC` | `MdlDataCobweb_CalcModels` | MdlDataCobweb vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80174BD4` | `MdlDataCobweb_Update` | MdlDataCobweb vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `801750DC` | `MdlDataCobweb_FindFreeInstance` | MdlDataCobweb vtable slot 6: scans the 0x2C-byte instance array (+8, count +0xC) and returns the first entry whose in-use bit (bit 0 of +8) is clear, else 0 |
| `80175128` | `MdlDataCobweb_StopAll` | MdlDataCobweb vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `801751A4` | `MdlDataCobweb_StartAll` | MdlDataCobweb vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `80175AAC` | `MdlCobweb_Ctor` | stores __vt__10EffectBase then __vt__9MdlCobweb at this+0; element constructor of the cobweb pool built by MdlCobwebMgr_Init |
| `80175BC8` | `MdlDataCrystal_CalcModels` | MdlDataCrystal vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80175C24` | `MdlDataCrystal_Update` | MdlDataCrystal vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `80175F5C` | `MdlDataCrystal_Load` | MdlDataCrystal vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (ftc.bck, ftc.bpk, ftc.btk, ftc.bmd) |
| `801760F8` | `MdlDataCrystal_StopAll` | MdlDataCrystal vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `80176130` | `MdlDataCrystal_StartAll` | MdlDataCrystal vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `801761AC` | `MdlDataCosmosBridge_CalcModels` | MdlDataCosmosBridge vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80176208` | `MdlDataCosmosBridge_Update` | MdlDataCosmosBridge vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `801762F4` | `MdlDataCosmosBridge_Load` | MdlDataCosmosBridge vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (starbridge.bpk, starbridge.btk, starbridge.bmd) |
| `80176458` | `MdlDataCosmosBridge_StopAll` | MdlDataCosmosBridge vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `80176490` | `MdlDataCosmosBridge_StartAll` | MdlDataCosmosBridge vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `80176538` | `MdlDataKekkai_CalcModels` | MdlDataKekkai vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80176624` | `MdlDataKekkai_Update` | MdlDataKekkai vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `80176828` | `MdlDataKekkai_Load` | MdlDataKekkai vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations |
| `801769C0` | `MdlDataKekkai_StopAll` | MdlDataKekkai vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `801769F8` | `MdlDataKekkai_StartAll` | MdlDataKekkai vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `80176AEC` | `MdlDataFreezing_CalcModels` | MdlDataFreezing vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80176D64` | `MdlDataFreezing_Load` | MdlDataFreezing vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (lg_icestate.bck, lg_icestate.btk, lg_icestate.bmd) |
| `801770E4` | `MdlDataFreezing_StopAll` | MdlDataFreezing vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `8017711C` | `MdlDataFreezing_StartAll` | MdlDataFreezing vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `8017723C` | `MdlDataIcicles_CalcModels` | MdlDataIcicles vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `8017738C` | `MdlDataIcicles_Update` | MdlDataIcicles vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `80177528` | `MdlDataIcicles_Load` | MdlDataIcicles vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations |
| `80177740` | `MdlDataIcicles_StopAll` | MdlDataIcicles vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `801777BC` | `MdlDataIcicles_StartAll` | MdlDataIcicles vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `8017786C` | `MdlDataIceBarrier_CalcModels` | MdlDataIceBarrier vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `8017794C` | `MdlDataIceBarrier_Update` | MdlDataIceBarrier vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `80177A0C` | `MdlDataIceBarrier_Load` | MdlDataIceBarrier vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (icejail.bmd, icejail.btk, icejail.bpk) |
| `80177BB4` | `MdlDataIceBarrier_StopAll` | MdlDataIceBarrier vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `80177BEC` | `MdlDataIceBarrier_StartAll` | MdlDataIceBarrier vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `80177C68` | `MdlIcicle_Ctor` | stores __vt__10EffectBase then __vt__9MdlIcicle at this+0 |
| `80177EF8` | `MdlDataCascade_Load` | MdlDataCascade vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (taki.btk, taki.bmd) |
| `80178024` | `MdlDataCascade_CalcModels` | MdlDataCascade vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80178104` | `MdlDataCascade_Update` | MdlDataCascade vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `801784D8` | `MdlDataCascade_StopAll` | MdlDataCascade vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `80178510` | `MdlDataCascade_StartAll` | MdlDataCascade vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `801788D8` | `MdlDataRiver_Load` | MdlDataRiver vtable slot 4: loads the effect model with J3DModelLoader_SelectByMagic and binds its animations (water_1.btk, water_2.btk, water.bmd) |
| `80178A40` | `MdlDataRiver_CalcModels` | MdlDataRiver vtable slot 5: for each active instance (flag bit 0 at +8) whose room passes MdlEffectBase_IsRoomVisible calls J3DModel_Calc and J3DModel_ViewCalc on its model |
| `80178B10` | `MdlDataRiver_Update` | MdlDataRiver vtable slot 3: per-frame pass over the in-use instances that skips those whose room fails MdlEffectBase_IsRoomVisible (frame counters / effect emission) |
| `80178D54` | `MdlDataRiver_StopAll` | MdlDataRiver vtable slot 7: calls the instance virtual at +0x3C (MdlEffectBase_Stop) on every in-use instance, as ParticleMgr_StopAll does for emitters |
| `80178D8C` | `MdlDataRiver_StartAll` | MdlDataRiver vtable slot 8: calls the instance virtual at +0x40 (MdlEffectBase_Start) on every in-use instance, as ParticleMgr_StartAll does for emitters |
| `8017A32C` | `ElemObake_InitPools` | called by Effect_InitAll: builds three 5-entry pools of 0x20-byte ElemObake (ElemObake_Ctor / ElemObake_Dtor) |
| `8017A458` | `ElemObake_DestroyPools` | called by Effect_DestroyAll: frees the three ElemObake pools with ElemObake_Dtor |
| `8017A69C` | `ElemObake_Ctor` | stores __vt__10EffectBase then __vt__9ElemObake; element constructor of the three ElemObake pools built by fn_8017A32C (with ElemObake_Dtor) |
| `8017ADD8` | `ElemBullet_InitPools` | called by Effect_InitAll: builds two pools of 0x18-byte ElemBullet (ElemBullet_Ctor / ElemBullet_Dtor) |
| `8017AE80` | `ElemBullet_DestroyPools` | called by Effect_DestroyAll: frees the ElemBullet pools with ElemBullet_Dtor |
| `8017B924` | `ElemBullet_Ctor` | stores __vt__10EffectBase then __vt__10ElemBullet; element constructor of the ElemBullet pools built by fn_8017ADD8 (with ElemBullet_Dtor) |
| `8017B97C` | `khEnElement_Ctor` | builds the EnemyStrategyDecorator / EnemyTypicalStrategy / EnStrategyContainer bases, then stores __vt__11khEnElement; called by khEnElFire_Ctor, khEnElIce_Ctor and khEnElWater_Ctor |
| `8017BA44` | `khEnElement_ExecState` | vtable slot 7 of khEnElement; looks up the current state in its 0x1C-stride state table (80386258, 5 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017BAB0` | `khEnElement_EnterState` | vtable slot 8 of khEnElement; looks up the current state in its 0x1C-stride state table (80386258, 5 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017BB1C` | `khEnElement_EnterNomapcol` | enter handler of state 0x0 in the khEnElement state table (80386258, 0x1C-byte entries filled by its .ctors init); sets the character action "NOMAPCOL" via the SetActionByName wrapper EnThought_SetAction |
| `8017BDC0` | `khEnElement_ExecNomapcol` | exec handler of state 0x0 in the khEnElement state table (80386258, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NOMAPCOL" |
| `8017BF3C` | `khEnElement_EnterNormal` | enter handler of state 0x1 in the khEnElement state table (80386258, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `8017BF6C` | `khEnElement_ExecNormal` | exec handler of state 0x1 in the khEnElement state table (80386258, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `8017CFD8` | `khGenElement_ExecState` | vtable slot 7 of khGenElement; looks up the current state in its 0x1C-stride state table (80386320, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017D044` | `khGenElement_EnterState` | vtable slot 8 of khGenElement; looks up the current state in its 0x1C-stride state table (80386320, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017D2D0` | `StaticInit_khElementStateTables` | .ctors entry: copies the PTMF templates into both the khEnElement (0x80386258) and khGenElement (0x80386320) state tables used by khEnElement_ExecState/EnterState and khGenElement_ExecState/EnterState |
| `8017D42C` | `khEnElFire_ExecState` | vtable slot 7 of khEnElFire; looks up the current state in its 0x1C-stride state table (803865C8, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017D4B8` | `khEnElFire_EnterState` | vtable slot 8 of khEnElFire; looks up the current state in its 0x1C-stride state table (803865C8, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017D790` | `khGenElFire_ExecState` | vtable slot 7 of khGenElFire; looks up the current state in its 0x1C-stride state table (80386630, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017D81C` | `khGenElFire_EnterState` | vtable slot 8 of khGenElFire; looks up the current state in its 0x1C-stride state table (80386630, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017E5F0` | `StaticInit_khElFireStateTables` | .ctors entry: fills the khEnElFire (0x803865C8) and khGenElFire (0x80386630) state tables |
| `8017E6C4` | `khEnElIce_ExecState` | vtable slot 7 of khEnElIce; looks up the current state in its 0x1C-stride state table (803869C8, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017E750` | `khEnElIce_EnterState` | vtable slot 8 of khEnElIce; looks up the current state in its 0x1C-stride state table (803869C8, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017E9EC` | `khGenElIce_ExecState` | vtable slot 7 of khGenElIce; looks up the current state in its 0x1C-stride state table (80386A30, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017EA78` | `khGenElIce_EnterState` | vtable slot 8 of khGenElIce; looks up the current state in its 0x1C-stride state table (80386A30, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017F054` | `StaticInit_khElIceStateTables` | .ctors entry: fills the khEnElIce (0x803869C8) and khGenElIce (0x80386A30) state tables |
| `8017F128` | `khEnElWater_ExecState` | vtable slot 7 of khEnElWater; looks up the current state in its 0x1C-stride state table (80386D90, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017F1B4` | `khEnElWater_EnterState` | vtable slot 8 of khEnElWater; looks up the current state in its 0x1C-stride state table (80386D90, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017F3F8` | `khGenElWater_ExecState` | vtable slot 7 of khGenElWater; looks up the current state in its 0x1C-stride state table (80386DF8, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017F484` | `khGenElWater_EnterState` | vtable slot 8 of khGenElWater; looks up the current state in its 0x1C-stride state table (80386DF8, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8017FBC4` | `StaticInit_khElWaterStateTables` | .ctors entry: fills the khEnElWater (0x80386D90) and khGenElWater (0x80386DF8) state tables |
| `8017FE54` | `khEnElDoorBase_ExecState` | vtable slot 7 of khEnElDoorBase; looks up the current state in its 0x1C-stride state table (80387158, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8017FEB8` | `khEnElDoorBase_EnterState` | vtable slot 8 of khEnElDoorBase; looks up the current state in its 0x1C-stride state table (80387158, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `8018076C` | `khEnKekkai_ExecState` | vtable slot 7 of khEnKekkai; looks up the current state in its 0x1C-stride state table (803871FC, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801807D0` | `khEnKekkai_EnterState` | vtable slot 8 of khEnKekkai; looks up the current state in its 0x1C-stride state table (803871FC, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80180D50` | `khGenElDoorBase_ExecState` | vtable slot 7 of khGenElDoorBase; looks up the current state in its 0x1C-stride state table (8038730C, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80180DB4` | `khGenElDoorBase_EnterState` | vtable slot 8 of khGenElDoorBase; looks up the current state in its 0x1C-stride state table (8038730C, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80180F50` | `StaticInit_khElDoorStateTables` | .ctors entry: fills the khEnElDoorBase (0x80387158), khEnKekkai (0x803871FC) and khGenElDoorBase (0x8038730C) state tables |
| `801810E8` | `khEnStar_ExecState` | vtable slot 32 of khEnStar; looks up the current state in its 0x1C-stride state table (80387704, 7 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80181164` | `khEnStar_EnterState` | vtable slot 33 of khEnStar; looks up the current state in its 0x1C-stride state table (80387704, 7 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80181FB8` | `khGenStar_ExecState` | vtable slot 7 of khGenStar; looks up the current state in its 0x1C-stride state table (80387864, 5 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `8018201C` | `khGenStar_EnterState` | vtable slot 8 of khGenStar; looks up the current state in its 0x1C-stride state table (80387864, 5 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80182B50` | `StaticInit_khStarStateTables` | .ctors entry: fills the khEnStar (0x80387704) and khGenStar (0x80387864) state tables |
| `80182D9C` | `khEnStar_EnterStateThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to khEnStar_EnterState; it sits in __vt__8khEnStar[12] |
| `80182DA4` | `khEnStar_ExecStateThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to khEnStar_ExecState; it sits in __vt__8khEnStar[11] |
| `80182DAC` | `khEnStar_DtorThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to khEnStar_Dtor; it sits in __vt__8khEnStar[6] |
| `80182E6C` | `khEnDemoTelesa_ExecState` | vtable slot 7 of khEnDemoTelesa; looks up the current state in its 0x1C-stride state table (80387B9C, 3 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80182ED0` | `khEnDemoTelesa_EnterState` | vtable slot 8 of khEnDemoTelesa; looks up the current state in its 0x1C-stride state table (80387B9C, 3 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80182F34` | `khEnDemoTelesa_EnterDemo` | enter handler of state 0x0 in the khEnDemoTelesa state table (80387B9C, 0x1C-byte entries filled by its .ctors init); sets the character action "DEMO" via the SetActionByName wrapper EnThought_SetAction |
| `80183108` | `khEnDemoTelesa_ExecDemo` | exec handler of state 0x0 in the khEnDemoTelesa state table (80387B9C, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "DEMO" |
| `80183738` | `khGenDemoTelesa_ExecState` | vtable slot 7 of khGenDemoTelesa; looks up the current state in its 0x1C-stride state table (80387C88, 5 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801837CC` | `khGenDemoTelesa_EnterState` | vtable slot 8 of khGenDemoTelesa; looks up the current state in its 0x1C-stride state table (80387C88, 5 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80183E60` | `StaticInit_khDemoTelesaStateTables` | .ctors entry: fills the khEnDemoTelesa (0x80387B9C) and khGenDemoTelesa (0x80387C88) state tables |
| `801840F4` | `khEnDemoTelesa2_ExecState` | vtable slot 7 of khEnDemoTelesa2; looks up the current state in its 0x1C-stride state table (80388100, 7 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80184158` | `khEnDemoTelesa2_EnterState` | vtable slot 8 of khEnDemoTelesa2; looks up the current state in its 0x1C-stride state table (80388100, 7 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801841BC` | `khEnDemoTelesa2_EnterDemo` | enter handler of state 0x0 in the khEnDemoTelesa2 state table (80388100, 0x1C-byte entries filled by its .ctors init); sets the character action "DEMO" via the SetActionByName wrapper EnThought_SetAction |
| `80184244` | `khEnDemoTelesa2_ExecDemo` | exec handler of state 0x0 in the khEnDemoTelesa2 state table (80388100, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "DEMO" |
| `80184AC8` | `khGenDemoTelesa2_ExecState` | vtable slot 7 of khGenDemoTelesa2; looks up the current state in its 0x1C-stride state table (8038820C, 3 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `80184B2C` | `khGenDemoTelesa2_EnterState` | vtable slot 8 of khGenDemoTelesa2; looks up the current state in its 0x1C-stride state table (8038820C, 3 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `80184E50` | `StaticInit_khDemoTelesa2StateTables` | .ctors entry: fills the khEnDemoTelesa2 (0x80388100) and khGenDemoTelesa2 (0x8038820C) state tables |
| `80185168` | `khEnGoldRat_ExecState` | vtable slot 32 of khEnGoldRat; looks up the current state in its 0x1C-stride state table (803884C0, 2 entries) and calls the entry's execute member pointer (+0x10) via __ptmf_scall |
| `801851F8` | `khEnGoldRat_EnterState` | vtable slot 33 of khEnGoldRat; looks up the current state in its 0x1C-stride state table (803884C0, 2 entries) and calls the entry's enter member pointer (+0x04) via __ptmf_scall |
| `801854D4` | `khEnGoldRat_EnterNormal` | enter handler of state 0x3 in the khEnGoldRat state table (803884C0, 0x1C-byte entries filled by its .ctors init); sets the character action "NORMAL" via the SetActionByName wrapper EnThought_SetAction |
| `801855AC` | `khEnGoldRat_ExecNormal` | exec handler of state 0x3 in the khEnGoldRat state table (803884C0, 0x1C-byte entries filled by its .ctors init); the same entry's enter handler sets the character action "NORMAL" |
| `801857E0` | `StaticInit_khEnGoldRatStateTable` | .ctors entry: copies the PTMF templates into the khEnGoldRat state table at 803884C0 (the table khEnGoldRat_ExecState/khEnGoldRat_EnterState index) |
| `8018584C` | `khEnGoldRat_EnterStateThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to khEnGoldRat_EnterState; it sits in __vt__11khEnGoldRat[12] |
| `80185854` | `khEnGoldRat_ExecStateThunk` | this-adjusting thunk (subi r3 by 0x64) that branches to khEnGoldRat_ExecState; it sits in __vt__11khEnGoldRat[11] |
| `80185A00` | `SaveMgr_GetSharedBlock` | SaveMgr wrapper that returns SaveData_GetSharedBlock; called by the data-select code (GameOptions_LoadFromSave, GameOptions_StoreToSave, GameOptions_ApplySoundAndStore, GameOptions_LoadAndApply) |
| `80185F24` | `MemCard_DetachCallback` | empty function (blr) passed as the detach callback argument of CARDMount by MemCard_MountAndCheck |
| `801860B0` | `SaveData_RememberFileStamp` | copies SaveData_SlotCopy+4 (the OSGetTick stamp MemCard_WriteSaveFile writes into a new file at image +0x4044) into 0x804D8E78; called by DataSelect_Run |
| `801860C4` | `SaveData_IsSameFileStamp` | returns 1 when SaveData_SlotCopy+4 is 0 or equals the stamp remembered at 0x804D8E78 (set by SaveData_RememberFileStamp and MemCard_WriteSaveFile) |
| `80186110` | `SaveData_GetSharedBlock` | returns SaveData_SlotCopy+0xB1C, the shared block that follows the three 0x3B0-byte slots (SaveData_Reset initialises it at image +0x4B5C = +0x4040+0xB1C); only caller SaveMgr_GetSharedBlock |
| `8018677C` | `MemCard_IsFileStatusValid` | only caller MemCard_ReadSaveFile: CARDGetStatus of the open file and returns 1 only if the comment offset, banner and icon format/speed fields have the values the game writes |
| `8018693C` | `StaticInit_SaveFile` | .ctors entry: for the three save images (SaveFile_Image +0x2020, +0x4040, +0x6060 and SaveData_SlotCopy) constructs the 3x0x3B0 slot arrays (Runtime_ConstructArray with fn_80186AFC/fn_80186AA4) and the block at +0xB1C, and registers their destructors |
| `80186AA4` | `SaveSlot_Dtor` | element destructor paired with SaveSlot_Ctor in StaticInit_SaveFile's array construction (operator delete when the flag is set) |
| `80186AFC` | `SaveSlot_Ctor` | element constructor passed with size 0x3B0 and count 3 to the array builder by StaticInit_SaveFile for every save image's slot array |
| `8018A2A0` | `Sound_PlaySeNoPos` | plays sound id r3 through fn_8018D6C0 with no position or actor block (args 0,0,0,4) when the id's top two bits are clear; callers are menus and windows (PauseMenu_Run, MsgWindow_Run, SaveScreen_Run, TitleScreen_Run ...) |
| `8018D6C0` | `Sound_StartId` | common sink of Sound_PlaySe, Sound_PlayBgm and Sound_PlaySeNoPos: when the id argument (r4) is non-zero forwards all arguments to AudioSys_StartSound on the sound system object (0x804D7828) |
| `8018DAE0` | `Movie_SetupLockedCache` | only caller Movie_Init: if HID2 shows the locked cache disabled, invalidates 0xE0000000-0xE0004000 and calls LCEnable, then lays out the movie's work buffers inside the 0xE0000000 locked-cache window |

</details>

### Player, enemy framework, items and map entries (0x80070000-0x800F0000)

Descriptive names (ours). State handlers follow the same rule as the 0x800F0000+ batch: Class_Enter<Action> / Class_Exec<Action> from the single action string the enter handler sets (with _S<id> added when one class uses the same action in several states); handlers that only switch to another state are Class_ExecGotoSt<n>. State tables were located by simulating each class's ExecState/EnterState. Other names come from map and parameter field strings (pos_x, appear_point, item_table, create_name, ...), constructors that store their class vtable, and calls to already-named functions.

432 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `800702E4` | `StaticInit_AIFallStateTable` | .ctors entry; only copies member-function pointers from the constant block at 0x8034C570 into the 0x1C-stride AIFall_StateTable (3 states) used by AIFall_EnterState/ExecState |
| `800716D4` | `StaticInit_AISnowmanStateTable` | .ctors entry; only copies member-function pointer pairs into AISnowman_StateTable (0x8034C938, 11 states) read by AISnowman_EnterState/ExecState |
| `80071D84` | `StaticInit_AIIceStateTable` | .ctors entry; copies the enter/exec member pointers of the single state into AIIce's state table (0x8034CC88) read by AIIce_EnterState/ExecState |
| `80072048` | `StaticInit_AILampStateTable` | .ctors entry; copies the enter/exec member pointers of the single state into AILamp's state table (0x8034CEA0) read by AILamp_EnterState/ExecState |
| `8007214C` | `MainGameMgr_Create` | allocates the 0x44-byte manager held in lbl_804D8BF0 (only global), runs its constructor fn_80072258 and then MainGameMgr_CreateLateObjects |
| `800721B8` | `MainGameMgr_Destroy` | called from SceneMainGame_Exit: MainGameMgr_Dtor(lbl_804D8BF0, 1) then clears the global pointer |
| `800721E8` | `MainGameMgr_UpdateGlobal` | called from SceneMainGame_Update: runs MainGameMgr_Update on the global manager lbl_804D8BF0 |
| `8007220C` | `MainGameMgr_UpdatePausedGlobal` | called from MainGame_UpdatePause and other paused paths: runs MainGameMgr_UpdatePaused on lbl_804D8BF0 |
| `80072230` | `MainGameMgr_DrawGlobal` | called from the scene draw functions with a pass number: MainGameMgr_Draw(lbl_804D8BF0, pass) |
| `80072258` | `MainGameMgr_Ctor` | constructor of the 0x44-byte main-game manager: news the sub-objects stored at +0x04..+0x30 (four 0xD8 objects, a KtInaduma owner at +0x28, the bed.bmd loader fn_800AA128 at +0x30), clears +0x34/+0x3C and the debug halfword +0x40 |
| `800723C0` | `MainGameMgr_Dtor` | destructor shape (null check, flag argument, final __dl__FPv): destroys every sub-object created by MainGameMgr_Ctor/CreateLateObjects with flag 1 |
| `800724EC` | `MainGameMgr_CreateLateObjects` | second creation step called by MainGameMgr_Create: news the 0xC9C object (fn_8008279C) at +0x24 and the 0x34 object (fn_800ACFC4) at +0x38 |
| `80072780` | `MainGameMgr_Update` | per-frame update: for each player (Mission_GetPlayer over count lbl_804D80B0+1) calls fn_800AE9DC and fn_800AE770, then updates the four +0x04 objects and the sub-managers at +0x34/+0x14/+0x1C/+0x20/+0x18/+0x38/+0x28 and advances the global float timer lbl_804 |
| `800728CC` | `MainGameMgr_UpdatePaused` | paused-frame variant of MainGameMgr_Update: calls Rumble_StopHard on the four +0x04 objects and fn_800AE764 (sets Player byte +0x1389) on every player |
| `800729A0` | `MainGameMgr_Draw` | draw dispatcher: loads Camera_Main's view matrix, calls Player_DrawDebugInfo for every player, then per pass draws the sub-managers (pass 2: +0x20 and the debug-flag-gated RailInfo_DebugDrawAll/fn_800ACF04; pass 3: +0x18, +0x1C, +0x28) and always +0x34, +0x3C  |
| `800785C4` | `MapCol_IsHashigoWall` | returns 1 when polygon index arg1 is not 0xFFFF, has the "hashigo" attribute (MapCol_GetPolygonBool) and its normal's Y component equals 0.0 |
| `80078654` | `MapCol_IsHashigoTopNear` | returns 1 when polygon arg1 has the "hashigo" attribute, its normal's Y component equals 1.0 and its first vertex is less than 50.0 above the Y of position arg2; called from the Luigi update code |
| `8007F59C` | `KtKagi_Ctor` | constructor: stores __vt__6KtHata, fills +0x4..+0x14 (owner arg, 0x100, 0x20, 1, 0) and then stores the final vtable __vt__6KtKagi at this+0x00; called from PlayerStatus_Init and Player_Ctor |
| `80089BD8` | `KtKuda_Ctor` | constructor: calls KtHimo_Ctor on this, stores __vt__6KtKuda, allocates the per-joint array and builds its J3DModel in a solid heap, looking up joint names such as "jnt1" |
| `8008A700` | `KtKiryuu_Ctor` | constructor: calls KtHimo_Ctor on this, stores __vt__8KtKiryuu, sets up its chain segments and J3DModel in a solid heap and looks up joint "chn15"; called by KtEnKoopahead_Ctor and two others |
| `8008CD1C` | `KtNuno_Ctor` | constructor: stores __vt__6KtNuno as the vtable at this+0x00 after base setup, then builds its J3DModel inside a JKRSolidHeap |
| `800986BC` | `KtEnTsuri_Ctor` | constructor: calls __ct__13EnemyStrategyFv, then stores __vt__12EnBasicTsuri and finally __vt__9KtEnTsuri at this+0x00; called by KtEnTsuriKihon_Ctor, KtEnTsuriYoko_Ctor and KtEnTsuriKaiten_Ctor |
| `80098914` | `KtEnTsuri_EnterMogakuA` | enter of state 0x2 in the KtEnTsuri state table (built by fn_80098EA0); the state enter sets action "MOGAKU_A" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `80098A08` | `KtEnTsuri_ExecMogakuA` | exec of state 0x2 in the KtEnTsuri state table (built by fn_80098EA0); the state enter sets action "MOGAKU_A" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `80098EA0` | `StaticInit_KtEnTsuriStateTable` | .ctors entry; copies one enter/exec member-pointer pair into the state table at 0x803551F0 read by KtEnTsuri_EnterState/ExecState |
| `8009A874` | `KtEnKihon_Ctor` | constructor: builds the EnemyStrategyDecorator/EnemyTypicalStrategy/EnTsuriStrategies base parts and an EnLight member, then stores __vt__9KtEnKihon at this+0x00; called by the KtEnUranai, KtEnObaasan, KtEnGaka, KtEnTubone, KtEnDenwa and KtEnIsu02 constructors |
| `8009AB50` | `KtEnKihon_EnterNormal` | enter of state 0x0 in the KtEnKihon state table (built by fn_8009B534); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009ACD0` | `KtEnKihon_ExecNormal` | exec of state 0x0 in the KtEnKihon state table (built by fn_8009B534); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009AF2C` | `KtEnKihon_EnterKieru` | enter of state 0x106 in the KtEnKihon state table (built by fn_8009B534); the state enter sets action "KIERU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009B020` | `KtEnKihon_ExecKieru` | exec of state 0x106 in the KtEnKihon state table (built by fn_8009B534); the state enter sets action "KIERU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009B534` | `StaticInit_KtEnKihonStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x80355980 read by KtEnKihon_EnterState/ExecState |
| `8009B9AC` | `KtEnUranai_StartWarau` | sets owner action "WARAU" via EnThought_SetAction, starts the SINPAKU helper (EnThought_StartSinpaku) and sets byte +0x1AA; called from KtEnUranai vtable slots 35/36 |
| `8009C1CC` | `KtEnObaasan_StartRandomAmimono` | picks "AMIMONO" or "AMIMONO2" with Rand_Next and sets it via EnThought_SetAction, storing a flag at +0x1D8; called from KtEnObaasan vtable slot 34 |
| `8009C27C` | `KtEnObaasan_StartOkoru` | sets owner action "OKORU", starts the SINPAKU helper and sets byte +0x1AA; called from KtEnObaasan vtable slots 35/36 |
| `8009CF7C` | `KtEnKeito_EnterNormal` | enter of state 0xE in the KtEnKeito state table (built by fn_8009D304); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009CFE4` | `KtEnKeito_ExecNormal` | exec of state 0xE in the KtEnKeito state table (built by fn_8009D304); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009D050` | `KtEnKeito_EnterKaiten` | enter of state 0xF in the KtEnKeito state table (built by fn_8009D304); the state enter sets action "KAITEN" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009D0E0` | `KtEnKeito_ExecKaiten` | exec of state 0xF in the KtEnKeito state table (built by fn_8009D304); the state enter sets action "KAITEN" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009D208` | `KtEnKeito_EnterNocol` | enter of state 0x10 in the KtEnKeito state table (built by fn_8009D304); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009D264` | `KtEnKeito_ExecNocol` | exec of state 0x10 in the KtEnKeito state table (built by fn_8009D304); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009D304` | `StaticInit_KtEnKeitoStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x80356208 read by KtEnKeito_EnterState/ExecState |
| `8009D6D0` | `KtEnGaka_StartIyaiya` | sets owner action "IYAIYA", starts the SINPAKU helper and sets byte +0x1AA; called from KtEnGaka vtable slots 35/36 |
| `8009EB64` | `KtEnBaby_ExecGotoSt2` | exec of state 0x1 in the KtEnBaby state table (built by fn_800A01E4); only calls EnemyStrategy_SetNextState(this, 0x2) and returns 1 |
| `8009EB8C` | `KtEnBaby_EnterGarawait_S02` | enter of state 0x2 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAWAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EC34` | `KtEnBaby_ExecGarawait_S02` | exec of state 0x2 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAWAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EDF8` | `KtEnBaby_EnterGaragara` | enter of state 0x3 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAGARA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EE2C` | `KtEnBaby_ExecGaragara` | exec of state 0x3 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAGARA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EE4C` | `KtEnBaby_EnterGarafir2` | enter of state 0x4 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAFIR2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EE80` | `KtEnBaby_ExecGarafir2` | exec of state 0x4 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAFIR2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EF20` | `KtEnBaby_EnterYatta_S05` | enter of state 0x5 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_YATTA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EF98` | `KtEnBaby_ExecYatta_S05` | exec of state 0x5 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_YATTA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009EFD0` | `KtEnBaby_EnterGarafire_S06` | enter of state 0x6 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAFIRE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F004` | `KtEnBaby_ExecGarafire_S06` | exec of state 0x6 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAFIRE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F0B4` | `KtEnBaby_EnterGarawait_S07` | enter of state 0x7 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAWAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F0E8` | `KtEnBaby_ExecGarawait_S07` | exec of state 0x7 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAWAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F194` | `KtEnBaby_EnterGarafire_S08` | enter of state 0x8 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAFIRE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F1DC` | `KtEnBaby_ExecGarafire_S08` | exec of state 0x8 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAFIRE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F3C8` | `KtEnBaby_EnterYatta_S09` | enter of state 0x9 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_YATTA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F440` | `KtEnBaby_ExecYatta_S09` | exec of state 0x9 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_YATTA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F478` | `KtEnBaby_EnterGarawait_S0A` | enter of state 0xA in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAWAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F4AC` | `KtEnBaby_ExecGarawait_S0A` | exec of state 0xA in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARAWAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F5BC` | `KtEnBaby_EnterYatta_S0B` | enter of state 0xB in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_YATTA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F640` | `KtEnBaby_ExecYatta_S0B` | exec of state 0xB in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_YATTA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F6F0` | `KtEnBaby_Enteramage` | enter of state 0xC in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_DAMAGE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F7A4` | `KtEnBaby_Execamage` | exec of state 0xC in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_DAMAGE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F8A4` | `KtEnBaby_EnterHazusu` | enter of state 0xE in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_HAZUSU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F8D8` | `KtEnBaby_ExecHazusu` | exec of state 0xE in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_HAZUSU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F9A8` | `KtEnBaby_EnterHazusu2` | enter of state 0xF in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_HAZUSU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009F9DC` | `KtEnBaby_ExecHazusu2` | exec of state 0xF in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_HAZUSU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FA40` | `KtEnBaby_EnterWait_S10` | enter of state 0x10 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FA9C` | `KtEnBaby_ExecWait_S10` | exec of state 0x10 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FAEC` | `KtEnBaby_EnterOkoru` | enter of state 0x11 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_OKORU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FB20` | `KtEnBaby_ExecOkoru` | exec of state 0x11 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_OKORU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FB70` | `KtEnBaby_EnterOkoru2` | enter of state 0x12 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_OKORU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FBA4` | `KtEnBaby_ExecOkoru2` | exec of state 0x12 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_OKORU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FBF4` | `KtEnBaby_EnterWait_S13` | enter of state 0x13 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FC24` | `KtEnBaby_ExecWait_S13` | exec of state 0x13 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FCA8` | `KtEnBaby_EnterPoyon` | enter of state 0x14 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_POYON" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `8009FD54` | `KtEnBaby_ExecPoyon` | exec of state 0x14 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_POYON" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A00DC` | `KtEnBaby_EnterWait_S15` | enter of state 0x15 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A0128` | `KtEnBaby_ExecWait_S15` | exec of state 0x15 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A0178` | `KtEnBaby_EnterGaradasu` | enter of state 0x16 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARADASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A01AC` | `KtEnBaby_ExecGaradasu` | exec of state 0x16 in the KtEnBaby state table (built by fn_800A01E4); the state enter sets action "KT_GARADASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A01E4` | `StaticInit_KtEnBabyStateTable` | .ctors entry; copies enter/exec member-pointer pairs into KtEnBaby_StateTable (0x803571E8) read by KtEnBaby_EnterState/ExecState |
| `800A0AE4` | `KtEnMoku_ExecGotoSt1_S00` | exec of state 0x0 in the KtEnMoku state table (built by fn_800A1D04); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800A1C24` | `KtEnMoku_ExecGotoSt1_S0A` | exec of state 0xA in the KtEnMoku state table (built by fn_800A1D04); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800A1D04` | `StaticInit_KtEnMokuStateTable` | .ctors entry; copies enter/exec member-pointer pairs into KtEnMoku_StateTable (0x80357848) read by KtEnMoku_EnterState/ExecState |
| `800A21AC` | `StaticInit_KtEnMoku2StateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x80357BA0 read by KtEnMoku2_EnterState/ExecState |
| `800A2DA4` | `KtEnBabyball_EnterNocol_S01` | enter of state 0x1 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A2E08` | `KtEnBabyball_ExecNocol_S01` | exec of state 0x1 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A2E10` | `KtEnBabyball_EnterNormal_S02` | enter of state 0x2 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A2EC8` | `KtEnBabyball_ExecNormal_S02` | exec of state 0x2 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A2F0C` | `KtEnBabyball_EnterNormal_S03` | enter of state 0x3 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A2FC4` | `KtEnBabyball_ExecNormal_S03` | exec of state 0x3 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A3044` | `KtEnBabyball_EnterNormal_S04` | enter of state 0x4 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A30B8` | `KtEnBabyball_ExecNormal_S04` | exec of state 0x4 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NORMAL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A3828` | `KtEnBabyball_EnterNocol_S07` | enter of state 0x7 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A386C` | `KtEnBabyball_ExecNocol_S07` | exec of state 0x7 in the KtEnBabyball state table (built by fn_800A39FC); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A391C` | `KtEnBabyball_ExecGotoSt1` | exec of state 0x8 in the KtEnBabyball state table (built by fn_800A39FC); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800A39FC` | `StaticInit_KtEnBabyballStateTable` | .ctors entry; copies enter/exec member-pointer pairs into KtEnBabyball_StateTable (0x80357EA0) read by KtEnBabyball_EnterState/ExecState |
| `800A49C0` | `KtEnKoopa_ExecGotoSt1` | exec of state 0x0 in the KtEnKoopa state table (built by fn_800A6BB4); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800A49F8` | `KtEnKoopa_EnterSearch` | enter of state 0x2 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "SEARCH" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4A60` | `KtEnKoopa_ExecSearch` | exec of state 0x2 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "SEARCH" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4B3C` | `KtEnKoopa_EnterWalk_S03` | enter of state 0x3 in the KtEnKoopa state table (built by fn_800A6BB4); the state exec sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4B88` | `KtEnKoopa_ExecWalk_S03` | exec of state 0x3 in the KtEnKoopa state table (built by fn_800A6BB4); the state exec sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4D20` | `KtEnKoopa_EnterJumpSt` | enter of state 0x4 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_ST" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4D74` | `KtEnKoopa_ExecJumpSt` | exec of state 0x4 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_ST" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4DAC` | `KtEnKoopa_EnterJumpLp_S05` | enter of state 0x5 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_LP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4E38` | `KtEnKoopa_ExecJumpLp_S05` | exec of state 0x5 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_LP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4E84` | `KtEnKoopa_EnterJumpLp_S06` | enter of state 0x6 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_LP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4EE0` | `KtEnKoopa_ExecJumpLp_S06` | exec of state 0x6 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_LP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A4FB8` | `KtEnKoopa_EnterJumpLp_S07` | enter of state 0x7 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_LP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5028` | `KtEnKoopa_ExecJumpLp_S07` | exec of state 0x7 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_LP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A50F8` | `KtEnKoopa_EnterJumpEd` | enter of state 0x8 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_ED" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A51B4` | `KtEnKoopa_ExecJumpEd` | exec of state 0x8 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "JUMP_ED" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A528C` | `KtEnKoopa_EnterSuikoSt` | enter of state 0x9 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "SUIKO_ST" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A52F0` | `KtEnKoopa_ExecSuikoSt` | exec of state 0x9 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "SUIKO_ST" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5328` | `KtEnKoopa_Enterire` | enter of state 0xA in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A537C` | `KtEnKoopa_Execire` | exec of state 0xA in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A54E0` | `KtEnKoopa_EnterHakidasi` | enter of state 0xB in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "HAKIDASI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5544` | `KtEnKoopa_ExecHakidasi` | exec of state 0xB in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "HAKIDASI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5624` | `KtEnKoopa_EnterireSt` | enter of state 0xC in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE_ST" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5678` | `KtEnKoopa_ExecireSt` | exec of state 0xC in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE_ST" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A56EC` | `KtEnKoopa_EnterireRot` | enter of state 0xD in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE_ROT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5744` | `KtEnKoopa_ExecireRot` | exec of state 0xD in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE_ROT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5858` | `KtEnKoopa_EnterTailatck` | enter of state 0xE in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "TAILATCK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A58C4` | `KtEnKoopa_ExecTailatck` | exec of state 0xE in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "TAILATCK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A58FC` | `KtEnKoopa_EnterireEnd` | enter of state 0xF in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE_END" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5960` | `KtEnKoopa_ExecireEnd` | exec of state 0xF in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "FIRE_END" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5A24` | `KtEnKoopa_EnteromSet` | enter of state 0x12 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "BOM_SET" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5A80` | `KtEnKoopa_ExecomSet` | exec of state 0x12 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "BOM_SET" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5B3C` | `KtEnKoopa_EnteromThrw` | enter of state 0x13 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "BOM_THRW" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5BA0` | `KtEnKoopa_ExecomThrw` | exec of state 0x13 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "BOM_THRW" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5CFC` | `KtEnKoopa_EnterWalk_S10` | enter of state 0x10 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5D50` | `KtEnKoopa_ExecWalk_S10` | exec of state 0x10 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5E6C` | `KtEnKoopa_EnterWalk_S11` | enter of state 0x11 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A5EC0` | `KtEnKoopa_ExecWalk_S11` | exec of state 0x11 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A6350` | `KtEnKoopa_EnterKubiSet_S16` | enter of state 0x16 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "KUBI_SET" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A63E4` | `KtEnKoopa_ExecKubiSet_S16` | exec of state 0x16 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "KUBI_SET" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A647C` | `KtEnKoopa_EnterKubiSet_S17` | enter of state 0x17 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "KUBI_SET" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A6514` | `KtEnKoopa_ExecKubiSet_S17` | exec of state 0x17 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "KUBI_SET" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A654C` | `KtEnKoopa_EnterWalk_S18` | enter of state 0x18 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A6630` | `KtEnKoopa_ExecWalk_S18` | exec of state 0x18 in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "WALK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A69F8` | `KtEnKoopa_EnterKubiRot` | enter of state 0x1A in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "KUBI_ROT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A6AB4` | `KtEnKoopa_ExecKubiRot` | exec of state 0x1A in the KtEnKoopa state table (built by fn_800A6BB4); the state enter sets action "KUBI_ROT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A6BB4` | `StaticInit_KtEnKoopaStateTable` | .ctors entry; copies enter/exec member-pointer pairs into KtEnKoopa_StateTable (0x80358460) read by KtEnKoopa_EnterState/ExecState (also precomputes one float into 0x804D8C24) |
| `800A7E44` | `KtEnKoopahead_ExecGotoSt1` | exec of state 0x0 in the KtEnKoopahead state table (built by fn_800A8850); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800A8000` | `KtEnKoopahead_EnterHedWait` | enter of state 0x5 in the KtEnKoopahead state table (built by fn_800A8850); the state enter sets action "HED_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A8034` | `KtEnKoopahead_ExecHedWait` | exec of state 0x5 in the KtEnKoopahead state table (built by fn_800A8850); the state enter sets action "HED_WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A813C` | `KtEnKoopahead_EnterHedHuyu_S06` | enter of state 0x6 in the KtEnKoopahead state table (built by fn_800A8850); the state enter sets action "HED_HUYU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A8190` | `KtEnKoopahead_ExecHedHuyu_S06` | exec of state 0x6 in the KtEnKoopahead state table (built by fn_800A8850); the state enter sets action "HED_HUYU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A8228` | `KtEnKoopahead_EnterHedHuyu_S07` | enter of state 0x7 in the KtEnKoopahead state table (built by fn_800A8850); the state enter sets action "HED_HUYU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A8270` | `KtEnKoopahead_ExecHedHuyu_S07` | exec of state 0x7 in the KtEnKoopahead state table (built by fn_800A8850); the state enter sets action "HED_HUYU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A8850` | `StaticInit_KtEnKoopaheadStateTable` | .ctors entry; copies enter/exec member-pointer pairs into KtEnKoopahead_StateTable (0x80358D20) read by KtEnKoopahead_EnterState/ExecState |
| `800A915C` | `KtEnKoopabomb_EnterNocol_S00` | enter of state 0x0 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A9264` | `KtEnKoopabomb_ExecNocol_S00` | exec of state 0x0 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A926C` | `KtEnKoopabomb_EnterNocol_S01` | enter of state 0x1 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A92D8` | `KtEnKoopabomb_ExecNocol_S01` | exec of state 0x1 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A92E0` | `KtEnKoopabomb_Enteranger_S2D` | enter of state 0x2 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "DANGER" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A933C` | `KtEnKoopabomb_Execanger_S2D` | exec of state 0x2 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "DANGER" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A94D0` | `KtEnKoopabomb_EnterNocol_S03` | enter of state 0x3 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A9500` | `KtEnKoopabomb_ExecNocol_S03` | exec of state 0x3 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A95C0` | `KtEnKoopabomb_Enteranger_S4D` | enter of state 0x4 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "DANGER" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A963C` | `KtEnKoopabomb_Execanger_S4D` | exec of state 0x4 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "DANGER" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A997C` | `KtEnKoopabomb_ExecGotoSt0` | exec of state 0x5 in the KtEnKoopabomb state table (built by fn_800A9B18); only calls EnemyStrategy_SetNextState(this, 0x0) and returns 1 |
| `800A99A4` | `KtEnKoopabomb_EnterNocol_S06` | enter of state 0x6 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A9A24` | `KtEnKoopabomb_ExecNocol_S06` | exec of state 0x6 in the KtEnKoopabomb state table (built by fn_800A9B18); the state enter sets action "NOCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800A9B18` | `StaticInit_KtEnKoopabombStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x80359170 read by KtEnKoopabomb_EnterState/ExecState |
| `800A9F34` | `KtEnPillar_ExecGotoSt104` | exec of state 0x0 in the KtEnPillar state table (built by fn_800AA0B4); only calls EnemyStrategy_SetNextState(this, 0x104) and returns 1 |
| `800AA0B4` | `StaticInit_KtEnPillarStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x803594F8 read by KtEnPillar_EnterState/ExecState |
| `800AB71C` | `KtOyadama_Ctor` | constructor: calls Player_Ctor (fn_800AD5AC) on this and then stores __vt__9KtOyadama as the vtable; only caller Character_Create |
| `800AD39C` | `Player_GetDataByIndex` | returns Player_GetData(Player_Get(n)), i.e. player n's +0x80C sub-structure (holds the door-number bit array at +0x5C and the object-type bit array at +0x60 read by item code); 302 callers |
| `800AD3C0` | `PlayerMessage_InitDefaults` | fills a player message struct with default values (id 0xA at +0x0, -1 markers, 0x64 at +0x48/+0x4C, a float at +0x54, ...); 119 callers fill it in before Player_SendMessage |
| `800AD5AC` | `Player_Ctor` | constructor: calls Character_Ctor and then stores __vt__6Player at this+0x00, initialising matrices/quaternions (PSMTXIdentity, Quat_FromEulerS16); base constructor used by KtOyadama_Ctor |
| `800B1B34` | `Player_GetData` | returns this + 0x80C of the player object; only caller Player_GetDataByIndex |
| `800BA8C8` | `MissionMode_Ctor` | stores __vt__Q24Koga11MissionMode, clears +0x04..+0x20, creates EnTypesManager, the 0xE48-byte EnManager (+0x08), CharacterColManager (+0x1C), a 0xDF0 object (+0x20) and the generator manager (+0x0C), then calls its own virtual slot 3 |
| `800BB20C` | `MapCol_GetPolygonBool` | reads boolean attribute arg2 of map-collision polygon arg1 from the MapCol singleton's polygon info (MapCol_GetPolygonInfo + ToolData_GetBool); returns 0 when the attribute is absent |
| `800BB5DC` | `SimpleModeler_CreateSingleton` | unless lbl_804D8C30 is set, allocates 0xC10 bytes, runs the base constructor, stores __vt__Q24Koga13SimpleModeler and constructs its three members, keeping the object in global lbl_804D8C68; called from MissionMode_Ctor |
| `800BBAC4` | `MapCol_CreateSingleton` | allocates 0x14 bytes, stores __vt__Q24Koga6MapCol, initialises fields (+0x8 = 0x8000, +0xC/+0x10 = -1) and keeps the object in global lbl_804D8C70; called from MissionMode_Ctor |
| `800BEBF4` | `IncludeStrategy_Ctor` | constructor: clears the current-strategy pointer at +0x800, stores __vt__15IncludeStrategy at +0x804 (the EnThought vtable position) and calls IncludeStrategy_DestroyStrategy; base constructor used by EnemyGenerator_Ctor |
| `800BECF4` | `IncludeStrategy_DestroyStrategy` | if the strategy pointer at +0x800 is set, calls its virtual slot 2 (destructor) with -1 and clears +0x800; used by __dt__15IncludeStrategyFv, IncludeStrategy_Ctor and the generator code |
| `800BEF6C` | `EnThought_Ctor` | clears +0x800 and stores __vt__15IncludeStrategy then __vt__9EnThought at +0x804, sets up MoveObjAlphaControl at +0x8A4 and an EnemyStrategy/EnReplace at +0x8EC; base constructor of EnZako_Ctor and EnObjThought_Ctor |
| `800BF488` | `EnThought_StartSinpaku` | when +0x818 is empty, saves Character +0xC4 to +0x890, acquires the attached helper character (EnThought_AcquireAttachedChar) into +0x818 and sets its action to "SINPAKU" |
| `800BF8C4` | `EnThought_GetMapEntryRef` | copies the 8-byte tool-data reference stored at EnThought +0x8C0/+0x8C4 (the enemy's map entry) into the output struct; used before ToolData_Get* reads of "path_name", "attack_type" etc. |
| `800BF8D8` | `EnThought_GetMapPos` | if the +0x8C0/+0x8C4 map entry is valid, reads "pos_x"/"pos_y"/"pos_z" with ToolData_GetFloat into a 3-float output and returns 1, else returns 0 |
| `800BF980` | `EnThought_GetMapDirXYZ` | reads "dir_x"/"dir_y"/"dir_z" degrees from the +0x8C0 map entry, converts each with Angle_DegToS16 and stores them into three separate s16 outputs; returns 0 if the entry is invalid |
| `800BFA5C` | `EnThought_GetMapDirY` | reads "dir_x"/"dir_y"/"dir_z" from the +0x8C0 map entry but stores only the converted Y angle (Angle_DegToS16) into the single s16 output; returns 0 if the entry is invalid |
| `800BFB98` | `EnThought_SetAction` | this+0x808 is the owner Character: calls Character_SetActionByName(char, name) and on success stores the third argument at +0x8CC and clears byte +0x8D0; 368 callers, nearly all strategy states passing strategy->+0x04 (the EnThought) |
| `800BFBF4` | `EnThought_ShowAttachedNormal` | acquires the attached helper character into +0x814 on first call (also sets flag +0x906), then sets its action to "NORMAL" and sets its alpha bytes +0xE3/+0xE7 to 0xFF |
| `800BFCCC` | `EnThought_AcquireAttachedChar` | reference-counted (+0x930) acquire of a helper character: on first use spawns type 0x3E via EnManager_SpawnCharacter, stores it at +0x92C and attaches it to the owner Character via Character_AttachChild; returns the +0x92C character |
| `800C0F08` | `EnThought_HandleMessageDefault` | 93 callers pass (thought, message); dynamic-casts the current strategy, then switches on message id at +0 (0..0x1D, jumptable_8035A298) to set "OU" action, notify the nearest player via Player_SendMessage, drop items via the "sheart" item table, release the En |
| `800C1E00` | `EnZako_Ctor` | EnThought base constructor (fn_800BEF6C) then stores __vt__6EnZako at this+0x804 and constructs a Koga::ToolData at +0x95C; called by the factory fn_800EBD90 |
| `800C1EBC` | `EnZako_Update` | EnZako vtable slot 3: copies +0x954 to +0x958, calls virtual slot 4 (Update) of the current strategy at +0x800 and then post-update fn_800C1FFC |
| `800C1F08` | `EnZako_ResetStrategyState` | EnZako vtable slot 4: sets the current strategy's owner pointer (+0x04) to this and clears the +0x93C..+0x954 working fields |
| `800C1F5C` | `EnThought_AttachMapPath` | reads "path_name" from the enemy's map entry (EnThought_GetMapEntryRef), resolves it with Mission_GetPathResource and attaches it to the path reference at +0x95C; returns 1 on success |
| `800C1FF4` | `EnThought_GetPathRef` | returns the address of the path tool-data reference at +0x95C that EnThought_AttachMapPath fills in |
| `800C2180` | `EnObjThought_Ctor` | EnThought base constructor (fn_800BEF6C) then stores __vt__12EnObjThought at this+0x804; used to build the global object registered with __dt__12EnObjThoughtFv |
| `800C24A4` | `EnemyGenerator_Ctor` | constructor: runs the base constructor fn_800BEBF4, stores __vt__14EnemyGenerator and constructs a ToolData member; passed with __dt__14EnemyGeneratorFv as the element constructor of the generator array built in EnemyGenManager_Ctor |
| `800C2944` | `EnemyGenManager_Ctor` | constructor: calls __ct__15MessageReceiverFv, stores __vt__Q24Koga15EnemyGenManager and allocates its generator array; called from MissionMode_Ctor |
| `800C2BE4` | `EnemyGenManager_RemoveGenerator` | EnemyGenManager vtable slot 4 (between EnemyGenManager_CreateGenerator and EnemyGenManager_HandleStartStop): for a CharacterInfo entry named "generator", finds the generator (0x874-byte records) with the same entry, detaches all its spawned thoughts (fn_800C0E |
| `800C3438` | `TestGenerator_ExecGotoSt103` | exec of state 0x0 in the TestGenerator state table (built by fn_800C3524); only calls EnemyStrategy_SetNextState(this, 0x103) and returns 1 |
| `800C3488` | `TestGenerator_ExecSpawnOne` | exec of state 0x104 (start) in the TestGenerator state table: spawns one thought via EnemyGenerator_SpawnOne for the generator entry (+0x8->+0x814), switching to state 0x103 (stop) if that fails, otherwise moves its Character to the point from Generator_PickRandomPathPoint (Character_SetPo |
| `800C3524` | `StaticInit_TestGeneratorStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x8035A7C8 read by TestGenerator_EnterState/ExecState |
| `800C59F0` | `StaticInit_EnPetStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x8035ABB8 read by EnPet_EnterState/ExecState |
| `800C5E90` | `EnHeyMask_EnterWait_S01` | enter of state 0x1 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C5F00` | `EnHeyMask_ExecWait_S01` | exec of state 0x1 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C5F74` | `EnHeyMask_EnterShake_S02` | enter of state 0x2 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "SHAKE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C5FC4` | `EnHeyMask_ExecShake_S02` | exec of state 0x2 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "SHAKE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C606C` | `EnHeyMask_EnterWait_S04` | enter of state 0x4 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C60B0` | `EnHeyMask_ExecWait_S04` | exec of state 0x4 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C6138` | `EnHeyMask_EnterShake_S03` | enter of state 0x3 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "SHAKE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C6168` | `EnHeyMask_ExecShake_S03` | exec of state 0x3 in the EnHeyMask state table (built by fn_800C67DC); the state enter sets action "SHAKE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C6498` | `EnZenmai_EnterStop_S00` | enter of state 0x0 in the EnZenmai state table (built by fn_800C67DC); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C64C8` | `EnZenmai_ExecStop_S00` | exec of state 0x0 in the EnZenmai state table (built by fn_800C67DC); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C6504` | `EnZenmai_EnterStop_S04` | enter of state 0x4 in the EnZenmai state table (built by fn_800C67DC); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C6588` | `EnZenmai_ExecStop_S04` | exec of state 0x4 in the EnZenmai state table (built by fn_800C67DC); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C67DC` | `StaticInit_EnHeyMaskStateTables` | .ctors entry; copies enter/exec member-pointer pairs into EnHeyMask_StateTable (0x8035AD38) and a following table (EnZenmai/EnHeySpear region) |
| `800C7B34` | `EnGhostA_EnterNone_S00` | enter of state 0x0 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "NONE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C7DC8` | `EnGhostA_ExecNone_S00` | exec of state 0x0 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "NONE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C7F1C` | `EnGhostA_EnterNone_S02` | enter of state 0x2 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "NONE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C7F64` | `EnGhostA_ExecNone_S02` | exec of state 0x2 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "NONE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C86CC` | `EnGhostA_EnterTyakasu` | enter of state 0x8 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "TYAKASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C8760` | `EnGhostA_ExecTyakasu` | exec of state 0x8 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "TYAKASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C87FC` | `EnGhostA_EnterOroro` | enter of state 0x9 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C8870` | `EnGhostA_ExecOroro` | exec of state 0x9 in the EnGhostA state table (built by fn_800C989C); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800C989C` | `StaticInit_EnGhostAStateTable` | .ctors entry; copies enter/exec member-pointer pairs into EnGhostA_StateTable (0x8035B3D0) read by EnGhostA_EnterState/ExecState |
| `800CAC3C` | `StaticInit_EnHeypoStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x8035BD38 read by EnHeypo_EnterState/ExecState |
| `800CAE54` | `EnBasicTsuri_Enteriribiri` | enter of state 0x1 in the EnBasicTsuri state table (built by StaticInit_EnBasicTsuriParams); the state enter sets action "BIRIBIRI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CAF10` | `EnBasicTsuri_Execiribiri` | exec of state 0x1 in the EnBasicTsuri state table (built by StaticInit_EnBasicTsuriParams); the state enter sets action "BIRIBIRI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CAFA8` | `EnBasicTsuri_EnterMogakuA` | enter of state 0x2 in the EnBasicTsuri state table (built by StaticInit_EnBasicTsuriParams); the state enter sets action "MOGAKU_A" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CB010` | `EnBasicTsuri_ExecMogakuA` | exec of state 0x2 in the EnBasicTsuri state table (built by StaticInit_EnBasicTsuriParams); the state enter sets action "MOGAKU_A" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBBA4` | `EnPianist_StartPlay` | EnPianist vtable slot 30: sets next state 0, sets owner action "PLAY" and passes a message (fn_800EA1B4) to EnThought_HandleMessageDefault |
| `800CBD08` | `EnPianist_EnterPlay_S01` | enter of state 0x1 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "PLAY" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBD70` | `EnPianist_ExecPlay_S01` | exec of state 0x1 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "PLAY" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBD98` | `EnPianist_EnterPlay_S02` | enter of state 0x2 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "PLAY" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBDE4` | `EnPianist_ExecPlay_S02` | exec of state 0x2 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "PLAY" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBE54` | `EnPianist_EnterKogeki` | enter of state 0x3 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "KOGEKI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBEA0` | `EnPianist_ExecKogeki` | exec of state 0x3 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "KOGEKI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBF08` | `EnPianist_EnterKyoro` | enter of state 0x5 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "KYORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CBF4C` | `EnPianist_ExecKyoro` | exec of state 0x5 in the EnPianist state table (built by StaticInit_EnPianistParams); the state enter sets action "KYORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CC0B8` | `EnPianist_EnterWait` | enter of state 0x4 in the EnPianist state table (built by StaticInit_EnPianistParams); the state exec sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CC0E0` | `EnPianist_ExecWait` | exec of state 0x4 in the EnPianist state table (built by StaticInit_EnPianistParams); the state exec sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CCF20` | `Param_LoadFromGameArc` | gets the game archive with GameArc_Get and loads the given parameter file path into the param object with Param_Load; used by EnHeartItem_LoadParams, EnNegativeItem_LoadParams, EnBanana_LoadParams and EnHeyMask_Ctor |
| `800CCFB0` | `EnThrowUp_ExecGotoSt1` | exec of state 0x0 in the EnThrowUp state table (built by fn_800CD8F0); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800CD764` | `EnHirahira_ExecGotoSt1` | exec of state 0x0 in the EnHirahira state table (built by fn_800CD8F0); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800CD8F0` | `StaticInit_EnThrowUpHirahiraStateTables` | .ctors entry; copies enter/exec member-pointer pairs into the EnThrowUp table (0x8035C9C8, 3 states) and the EnHirahira table (0x8035CA4C, 2 states) |
| `800CDBA8` | `EnAtkToritsuki_ExecGotoSt1` | exec of state 0x0 in the EnAtkToritsuki state table (built by StaticInit_EnAtkToritsuki); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800CDBD0` | `EnAtkToritsuki_EnterWait` | enter of state 0x1 in the EnAtkToritsuki state table (built by StaticInit_EnAtkToritsuki); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CDC44` | `EnAtkToritsuki_ExecWait` | exec of state 0x1 in the EnAtkToritsuki state table (built by StaticInit_EnAtkToritsuki); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CDCF4` | `EnAtkToritsuki_EnterKamae` | enter of state 0x2 in the EnAtkToritsuki state table (built by StaticInit_EnAtkToritsuki); the state enter sets action "KAMAE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CDDC0` | `EnAtkToritsuki_ExecKamae` | exec of state 0x2 in the EnAtkToritsuki state table (built by StaticInit_EnAtkToritsuki); the state enter sets action "KAMAE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CE0D8` | `EnAtkToritsuki_EnterUntie` | enter of state 0x4 in the EnAtkToritsuki state table (built by StaticInit_EnAtkToritsuki); the state enter sets action "UNTIE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CE13C` | `EnAtkToritsuki_ExecUntie` | exec of state 0x4 in the EnAtkToritsuki state table (built by StaticInit_EnAtkToritsuki); the state enter sets action "UNTIE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CED6C` | `EnKarakuri_ExecGotoSt1` | exec of state 0x0 in the EnKarakuri state table (built by fn_800CF6A8); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800CED94` | `EnKarakuri_EnterStop_S01` | enter of state 0x1 in the EnKarakuri state table (built by fn_800CF6A8); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CEDC4` | `EnKarakuri_ExecStop_S01` | exec of state 0x1 in the EnKarakuri state table (built by fn_800CF6A8); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CEF20` | `EnKarakuri_EnterStop_S02` | enter of state 0x2 in the EnKarakuri state table (built by fn_800CF6A8); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CEF90` | `EnKarakuri_ExecStop_S02` | exec of state 0x2 in the EnKarakuri state table (built by fn_800CF6A8); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CF128` | `EnKarakuri_EnterWait` | enter of state 0x6 in the EnKarakuri state table (built by fn_800CF6A8); the state exec sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CF150` | `EnKarakuri_ExecWait` | exec of state 0x6 in the EnKarakuri state table (built by fn_800CF6A8); the state exec sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800CF6A8` | `StaticInit_EnKarakuriStateTable` | .ctors entry; copies enter/exec member-pointer pairs into EnKarakuri_StateTable (0x8035D048) read by EnKarakuri_EnterState/ExecState |
| `800CF908` | `EnItem_Ctor` | constructor: calls __ct__13EnemyStrategyFv, stores __vt__6EnItem (with the CharacterEventObserver sub-vtable at +0x14) and constructs CondAlwaysTrue, EnCondStrategies and EnAppearAlpha members; called by EnFiniteItem_Ctor, EnPearl_Ctor and EnElementJewel_Ctor |
| `800D04A4` | `EnKey_SendDoorNoToPlayer` | EnKey vtable slot 28: reads the map entry's "OpenDoorNo" and sends it to player 0 as message 0x21 via Player_SendMessage |
| `800D0604` | `EnKey_LoadParams` | EnKey vtable slot 30 (the LoadParams slot of EnHeartItem's vtable): loads "/param/th/EnThrowupKey.prm" with Param_LoadFromGameArc and checks the map entry's "create_name" against a table |
| `800D20A8` | `EnThrowUp_Ctor` | constructor: calls __ct__13EnemyStrategyFv, stores __vt__9EnThrowUp and initialises its TBaseParam parameters (Param_HashName/TBaseParam_Init); called by EnPearl_Ctor and EnElementJewel_Ctor |
| `800D272C` | `EnElementJewel_SetActionNormal` | EnElementJewel vtable slot 30: sets the Character action to "NORMAL" |
| `800D3778` | `StaticInit_EnRandomMoveStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x8035E458 read by EnRandomMove_EnterState/ExecState |
| `800D4338` | `StaticInit_EnTopooStateTables` | .ctors entry; copies enter/exec member-pointer pairs (states 4, 8, 9) into the EnTopoo2 (0x8035E5C0) and EnTopoo3 (0x8035E65C) state tables |
| `800D4564` | `EnFrightenBase_ExecGotoSt1` | exec of state 0x0 in the EnFrightenBase state table (built by fn_800D4CA0); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800D458C` | `EnFrightenBase_Enterppear1` | enter of state 0x1 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "APPEAR1" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D4630` | `EnFrightenBase_Execppear1` | exec of state 0x1 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "APPEAR1" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D46A0` | `EnFrightenBase_EnterOdokasi2_S02` | enter of state 0x2 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "ODOKASI2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D46F4` | `EnFrightenBase_ExecOdokasi2_S02` | exec of state 0x2 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "ODOKASI2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D479C` | `EnFrightenBase_EnterSippai` | enter of state 0x5 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "SIPPAI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D47CC` | `EnFrightenBase_ExecSippai` | exec of state 0x5 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "SIPPAI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D483C` | `EnFrightenBase_EnterOroro` | enter of state 0x6 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D48A4` | `EnFrightenBase_ExecOroro` | exec of state 0x6 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D4914` | `EnFrightenBase_EnterOdokasi2_S03` | enter of state 0x3 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "ODOKASI2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D4948` | `EnFrightenBase_ExecOdokasi2_S03` | exec of state 0x3 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "ODOKASI2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D49B8` | `EnFrightenBase_EnterTyakasu` | enter of state 0x4 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "TYAKASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D4A24` | `EnFrightenBase_ExecTyakasu` | exec of state 0x4 in the EnFrightenBase state table (built by fn_800D4CA0); the state enter sets action "TYAKASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D4CA0` | `StaticInit_EnFrightenBaseStateTable` | .ctors entry; copies enter/exec member-pointer pairs into EnFrightenBase_StateTable (0x8035EC80) read by EnFrightenBase_EnterState/ExecState |
| `800D5010` | `StaticInit_EnReplaceStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x8035EFD0 read by EnReplace_EnterState/ExecState |
| `800D556C` | `EnItemObake_EnterWait` | enter of state 0xA in the EnItemObake state table (built by fn_800D5970); the state exec sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D5574` | `EnItemObake_ExecWait` | exec of state 0xA in the EnItemObake state table (built by fn_800D5970); the state exec sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D5970` | `StaticInit_EnItemObakeStateTable` | .ctors entry; copies one enter/exec member-pointer pair into the state table at 0x8035F258 read by EnItemObake_EnterState/ExecState |
| `800D5C2C` | `EnAtkSyougeki_ExecGotoSt1` | exec of state 0x0 in the EnAtkSyougeki state table (built by StaticInit_EnAtkSyougeki); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800D5C54` | `EnAtkSyougeki_EnterOu` | enter of state 0x1 in the EnAtkSyougeki state table (built by StaticInit_EnAtkSyougeki); the state enter sets action "OU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D5CC8` | `EnAtkSyougeki_ExecOu` | exec of state 0x1 in the EnAtkSyougeki state table (built by StaticInit_EnAtkSyougeki); the state enter sets action "OU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D5DC4` | `EnAtkSyougeki_EnterHado` | enter of state 0x2 in the EnAtkSyougeki state table (built by StaticInit_EnAtkSyougeki); the state enter sets action "HADO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D5E28` | `EnAtkSyougeki_ExecHado` | exec of state 0x2 in the EnAtkSyougeki state table (built by StaticInit_EnAtkSyougeki); the state enter sets action "HADO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D67EC` | `EnTree_EnterWait` | enter of state 0x7 in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D6854` | `EnTree_ExecWait` | exec of state 0x7 in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D68C8` | `EnTree_EnterGragra` | enter of state 0x8 in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "GRAGRA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D6930` | `EnTree_ExecGragra` | exec of state 0x8 in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "GRAGRA" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D6988` | `EnTree_EnterGrowup` | enter of state 0x9 in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "GROWUP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D6A48` | `EnTree_ExecGrowup` | exec of state 0x9 in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "GROWUP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D6A98` | `EnTree_EnterStop` | enter of state 0xA in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D6B00` | `EnTree_ExecStop` | exec of state 0xA in the EnTree state table (built by StaticInit_EnTreeParams); the state enter sets action "STOP" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D7C7C` | `EnAtkEscape_ExecGotoSt1` | exec of state 0x0 in the EnAtkEscape state table (built by fn_800D893C); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800D7CA4` | `EnAtkEscape_EnterMogakuA` | enter of state 0x1 in the EnAtkEscape state table (built by fn_800D893C); the state enter sets action "MOGAKU_A" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D7CD8` | `EnAtkEscape_ExecMogakuA` | exec of state 0x1 in the EnAtkEscape state table (built by fn_800D893C); the state enter sets action "MOGAKU_A" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D893C` | `StaticInit_EnAtkEscapeStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x803601A8 read by EnAtkEscape_EnterState/ExecState |
| `800D8BBC` | `EnTelesaBall_EnterNomapcol` | enter of state 0x0 in the EnTelesaBall state table (built by fn_800D8CDC); the state exec sets action "NOMAPCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D8BC4` | `EnTelesaBall_ExecNomapcol` | exec of state 0x0 in the EnTelesaBall state table (built by fn_800D8CDC); the state exec sets action "NOMAPCOL" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D8CDC` | `StaticInit_EnTelesaBallStateTable` | .ctors entry; copies one enter/exec member-pointer pair into the state table at 0x803602E8 read by EnTelesaBall_EnterState/ExecState |
| `800D9198` | `EnAppear_ExecGotoSt1` | exec of state 0x0 in the EnAppear state table (built by fn_800D97A4); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800D91C0` | `EnAppear_Enterppear2` | enter of state 0x1 in the EnAppear state table (built by fn_800D97A4); the state enter sets action "APPEAR2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D9234` | `EnAppear_Execppear2` | exec of state 0x1 in the EnAppear state table (built by fn_800D97A4); the state enter sets action "APPEAR2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800D94B0` | `EnAppearAlpha_ExecGotoSt1` | exec of state 0x0 in the EnAppearAlpha state table (built by fn_800D97A4); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800D96D4` | `EnAppearInPair_ExecGotoSt2` | exec of state 0x0 in the EnAppearInPair state table (built by fn_800D97A4); only calls EnemyStrategy_SetNextState(this, 0x2) and returns 1 |
| `800D97A4` | `StaticInit_EnAppearStateTables` | .ctors entry; copies enter/exec member-pointer pairs into the EnAppear (0x80360718) and EnAppearAlpha (0x80360790) state tables and one more table after them |
| `800DB0D8` | `EnThought_FilterByAttackType` | reads "attack_type" from the enemy's map entry and returns 0 when it equals 3, otherwise returns the second argument unchanged |
| `800DB7A0` | `EnChase_ExecGotoSt1` | exec of state 0x0 in the EnChase state table (built by fn_800DB970); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800DB970` | `StaticInit_EnCircleMoveChaseStateTables` | .ctors entry; copies enter/exec member-pointer pairs into the EnCircleMove (0x803610D0, 1 state) and EnChase (0x80361134, 3 states) state tables |
| `800DBB0C` | `EnLight_ExecGotoSt1` | exec of state 0x0 in the EnLight state table (built by fn_800DC07C); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800DC07C` | `StaticInit_EnLightStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x803612D0 read by EnLight_EnterState/ExecState |
| `800DC2E4` | `EnElementBase_ExecGotoSt1` | exec of state 0x0 in the EnElementBase state table (built by StaticInit_EnElementParams); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800DC664` | `EnElementFire_StartBiribiri` | EnElementFire vtable slot 9: emits element-ghost effect 1 (Effect_EmitElementGhost, handle kept at +0x14), calls fn_800BF528 and sets owner action "BIRIBIRI" |
| `800DC878` | `EnElementWater_StartBiribiri` | EnElementWater vtable slot 9: emits the element-ghost effect for water (Effect_EmitElementGhost, handle at +0x14), calls fn_800BF528 and sets owner action "BIRIBIRI" |
| `800DDCB8` | `StaticInit_EnKansiStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x80361CC0 read by EnKansi_EnterState/ExecState |
| `800DE21C` | `EnAtkPunch_ExecGotoSt1` | exec of state 0x0 in the EnAtkPunch state table (built by fn_800DEA28); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800DE244` | `EnAtkPunch_EnterOu` | enter of state 0x1 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "OU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE2B8` | `EnAtkPunch_ExecOu` | exec of state 0x1 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "OU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE3AC` | `EnAtkPunch_EnterKamaeru2_S02` | enter of state 0x2 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "KAMAERU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE3E0` | `EnAtkPunch_ExecKamaeru2_S02` | exec of state 0x2 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "KAMAERU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE5A0` | `EnAtkPunch_EnterKamaeru2_S03` | enter of state 0x3 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "KAMAERU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE618` | `EnAtkPunch_ExecKamaeru2_S03` | exec of state 0x3 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "KAMAERU2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE6BC` | `EnAtkPunch_EnterKogeki` | enter of state 0x4 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "KOGEKI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE728` | `EnAtkPunch_ExecKogeki` | exec of state 0x4 in the EnAtkPunch state table (built by fn_800DEA28); the state enter sets action "KOGEKI" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DE84C` | `EnAtkPunch_IsAttackTiming` | called from EnAtkPunch vtable slot 29 (fn_800DE184) and fn_800DE728: returns whether EnThought_GetTmbValue(owner, "attack") reaches the threshold constant |
| `800DEA28` | `StaticInit_EnAtkPunchStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x80362058 read by EnAtkPunch_EnterState/ExecState (state 0 enter is EnAtkPunch_LoadParams) |
| `800DEC70` | `EnAtkChakasuBase_ExecGotoSt1` | exec of state 0x0 in the EnAtkChakasuBase state table (built by fn_800DEFA4); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800DEC98` | `EnAtkChakasuBase_EnterOu` | enter of state 0x1 in the EnAtkChakasuBase state table (built by fn_800DEFA4); the state enter sets action "OU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DED0C` | `EnAtkChakasuBase_ExecOu` | exec of state 0x1 in the EnAtkChakasuBase state table (built by fn_800DEFA4); the state enter sets action "OU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DEDEC` | `EnAtkChakasuBase_EnterTyakasu` | enter of state 0x2 in the EnAtkChakasuBase state table (built by fn_800DEFA4); the state enter sets action "TYAKASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DEE1C` | `EnAtkChakasuBase_ExecTyakasu` | exec of state 0x2 in the EnAtkChakasuBase state table (built by fn_800DEFA4); the state enter sets action "TYAKASU" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DEFA4` | `StaticInit_EnAtkChakasuBaseStateTable` | .ctors entry; copies enter/exec member-pointer pairs into the state table at 0x80362388 read by EnAtkChakasuBase_EnterState/ExecState |
| `800DF2A4` | `EnAtkActionBase_ExecGotoSt1` | exec of state 0x0 in the EnAtkActionBase state table (built by StaticInit_EnBanana); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800DF37C` | `EnAtkBanaoba_SetActionEat` | EnAtkBanaoba vtable slot 31: sets owner action "EAT" via EnThought_SetAction |
| `800DF3A8` | `EnAtkBanaoba_IsBirthTiming` | EnAtkBanaoba vtable slot 29: returns whether EnThought_GetTmbValue(owner, "birth") is at or above the threshold constant lbl_804DBA20 |
| `800DFA1C` | `EnBanana_EnterWait` | enter of state 0x0 in the EnBanana state table (built by StaticInit_EnBanana); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800DFB80` | `EnBanana_ExecWait` | exec of state 0x0 in the EnBanana state table (built by StaticInit_EnBanana); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E02AC` | `EnAtkKage_SetActionOdokasi2` | EnAtkKage vtable slot 31: sets owner action "ODOKASI2" and stores a flag at +0x78 |
| `800E0D94` | `EnDoCreateCharacters_CreateFromArg` | reads the map entry's "string_arg0" and passes it to EnManager_CreateByCreateName on the owner's EnManager (+0x80C); only caller EnDoCreateCharacters_ExecState |
| `800E1210` | `EnAtkSpearBase_EnterWait_S01` | enter of state 0x1 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName; shared by the tables of EnAtkSpear, EnAtkSpearBase |
| `800E131C` | `EnAtkSpearBase_ExecWait_S01` | exec of state 0x1 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName; shared by the tables of EnAtkSpear, EnAtkSpearBase |
| `800E14B4` | `EnAtkSpearBase_EnterWait_S02` | enter of state 0x2 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName; shared by the tables of EnAtkSpear, EnAtkSpearBase |
| `800E14E4` | `EnAtkSpearBase_ExecWait_S02` | exec of state 0x2 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "WAIT" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName; shared by the tables of EnAtkSpear, EnAtkSpearBase |
| `800E160C` | `EnAtkSpearBase_EnterOroro` | enter of state 0x4 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName; shared by the tables of EnAtkSpear, EnAtkSpearBase |
| `800E165C` | `EnAtkSpearBase_ExecOroro` | exec of state 0x4 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName; shared by the tables of EnAtkSpear, EnAtkSpearBase |
| `800E1B40` | `EnAtkSpear_IsA1ColTiming` | EnAtkSpear vtable slot 30: returns whether EnThought_GetTmbValue(owner, "a1col_timing") reaches the threshold constant |
| `800E1BBC` | `EnAtkSpear_Enterttack1` | enter of state 0x3 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "ATTACK1" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E1BEC` | `EnAtkSpear_Execttack1` | exec of state 0x3 in the EnAtkSpear state table (built by StaticInit_EnAtkSpear); the state enter sets action "ATTACK1" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E1DA4` | `EnAtkSpear2_IsA2ColTiming` | vtable slot 30 of EnAtkSpear2 and EnAtkSpearDance: returns whether EnThought_GetTmbValue(owner, "a2col_timing") reaches the threshold constant |
| `800E1E20` | `EnAtkSpear2_Enterttack2` | enter of state 0x3 in the EnAtkSpear2 state table (built by StaticInit_EnAtkSpear); the state enter sets action "ATTACK2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E1E50` | `EnAtkSpear2_Execttack2` | exec of state 0x3 in the EnAtkSpear2 state table (built by StaticInit_EnAtkSpear); the state enter sets action "ATTACK2" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E2170` | `EnAtkSpearDance_Enterance` | enter of state 0x6 in the EnAtkSpearDance state table (built by StaticInit_EnAtkSpear); the state enter sets action "DANCE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E2220` | `EnAtkSpearDance_Execance` | exec of state 0x6 in the EnAtkSpearDance state table (built by StaticInit_EnAtkSpear); the state enter sets action "DANCE" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E2C70` | `EnAtkKarakuri_IsAttackTiming` | EnAtkKarakuri vtable slot 30: returns whether EnThought_GetTmbValue(owner, "attack") reaches the threshold constant |
| `800E2DAC` | `EnAtkKarakuri_EnterKamae4` | enter of state 0x3 in the EnAtkKarakuri state table (built by StaticInit_EnAtkSpear); the state enter sets action "KAMAE4" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E2DDC` | `EnAtkKarakuri_ExecKamae4` | exec of state 0x3 in the EnAtkKarakuri state table (built by StaticInit_EnAtkSpear); the state enter sets action "KAMAE4" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E2E94` | `EnAtkKarakuri_Enterttack` | enter of state 0x5 in the EnAtkKarakuri state table (built by StaticInit_EnAtkSpear); the state enter sets action "ATTACK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E3024` | `EnAtkKarakuri_Execttack` | exec of state 0x5 in the EnAtkKarakuri state table (built by StaticInit_EnAtkSpear); the state enter sets action "ATTACK" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E3298` | `EnAtkKarakuri_EnterOroro` | enter of state 0x4 in the EnAtkKarakuri state table (built by StaticInit_EnAtkSpear); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E32F0` | `EnAtkKarakuri_ExecOroro` | exec of state 0x4 in the EnAtkKarakuri state table (built by StaticInit_EnAtkSpear); the state enter sets action "ORORO" via EnThought_SetAction (fn_800BFB98) or Character_SetActionByName |
| `800E44C8` | `Room_IdsEquivalent` | returns true when two room-id bytes are equal, treating room ids 2 and 0x1E as the same room; only caller EnManager_CountInRoom compares Character +0xB4 against the requested room |
| `800E4514` | `EnManager_Ctor` | MessageReceiver base then __vt__Q24Koga9EnManager; constructs 0x80 0x10-byte slots at +0x04 (ctor fn_800E61FC, dtor fn_800E99A0), the table at +0x804, and a Koga::ToolData at +0xE40; created by MissionMode_Ctor |
| `800E465C` | `EnManager_LoadCharacterInfo` | loads the "CharacterInfo" resource (resource-manager virtual slot 6 with type 'JMP '), attaches it to the EnManager tool data at +0xE40 and initialises the per-player start points (EnManager_InitPlayerStartPoints); called from MissionMode_LoadMap |
| `800E4A04` | `PlayerData_TestObjTypeBit` | tests bit [objtype] of the bit array at +0x60->+0x4 of fn_800AD39C(0) (only when fn_8006A3BC accepts the type) |
| `800E4A80` | `EnManager_AddCharacterEntry` | EnManager vtable slot 3: for a non-"luige" CharacterInfo entry, checks player/room conditions and random chance, then either queues it in the pending table at +0x804 (when its name field is "----"-like) or spawns it from the pool with EnManager_SpawnFromPool |
| `800E4E3C` | `EnManager_RemoveCharacterEntry` | EnManager vtable slot 4: removes the matching entry from the pending table at +0x804 (EnEntry_Equals / EnEntryTable_Erase) and releases the active slot whose thought map entry equals it (EnSlot_Release); returns 1 if a slot was released |
| `800E5098` | `EnManager_SendStartStop` | EnManager vtable slot 5: maps the command string through the table lbl_80363B40 ("start" -> state 0x104, "stop" -> state 0x103) and calls EnemyStrategy_SetNextState on the active thought whose map entry equals the given CharacterInfo entry |
| `800E52BC` | `EnManager_InitPlayerStartPoints` | for each player (lbl_804D80B0+1) finds the "luige" CharacterInfo entry whose "appear_point" matches and stores its pos_x/pos_y/pos_z plus entry reference into the 0x1C-byte record at +0xE08 (zero position when not found) |
| `800E53C8` | `CharacterInfo_FindLuigiAppearPoint` | scans CharacterInfo entries named "luige" (ToolData_FindEntryByString on "name") and returns the index of the one whose "appear_point" equals the argument, or the entry count when none matches |
| `800E5488` | `CharacterInfo_GetLuigiAppearEntry` | same "luige"/"appear_point" search as CharacterInfo_FindLuigiAppearPoint but returns the matching tool-data reference (tool data + index) in an output struct |
| `800E5600` | `EnManager_GetPlayer` | __dynamic_cast of EnManager_GetPlayerCharacter(n) from MoveObj to Player (RTTI descriptors 0x804D3E18 "MoveObj" and 0x804D3E28 "Player") |
| `800E5634` | `EnManager_GetPlayerCharacter` | returns Character_List[index] for the character index stored in player entry n (+0xE08 + n*0x1C) of the EnManager |
| `800E5660` | `EnManager_FindPlayerInRange` | EnManager_FindNearestPlayer, then returns that index only when its distance is below the float argument, otherwise -1 |
| `800E56E4` | `EnManager_FindNearestPlayerInCylinder` | calls EnManager_FindNearestPlayer (optionally copying the offset vector out) and returns -1 unless the vertical offset is within f2 and the horizontal (x/z) distance within radius f1 |
| `800E5784` | `EnManager_FindNearestPlayer` | loops over the players (count lbl_804D80B0+1), measures PSVECMag(player pos - pos) and returns the index of the closest one (optionally writing the difference vector), -1 if none is in range |
| `800E5868` | `EnManager_SpawnCharacter` | EnManager_SpawnFromPool for a type, optionally assigns a target index (EnThought_CreateStrategy), and returns the spawned Character's +0x38 index or -1 |
| `800E58D4` | `EnManager_SpawnFromPool` | finds a slot whose type info and state match (state 1, free), hands it the arguments (fn_800BF8B8) and activates it (EnSlot_Activate), releasing it again on failure; returns the slot or 0 |
| `800E59D4` | `EnManager_ReleaseSlot` | EnSlot_Release on slot n (mgr + 0x04 + n*0x10); used by Character_Remove (KILL) |
| `800E5A00` | `EnManager_GetSlotRange` | stores {mgr+0x04, mgr+0x804}, the begin/end of the 0x80 character slots, into the output pair |
| `800E5A80` | `EnManager_GetThought` | returns the EnThought in slot n (0..0x7F, word +0x04 of the 0x10-byte entry at +0x04) or the global dummy EnObjThought at 0x803D7004 when out of range or empty |
| `800E5BF8` | `EnManager_CountInRoom` | counts active slots (state 2, alive per fn_800E9F90) whose Character room (+0xB4) matches, plus entries of the +0x804 table (count +0xE04) whose pos_x/y/z room (fn_800E601C) equals the argument |
| `800E5D18` | `EnManager_CountByCreateName` | counts active slots whose map entry "create_name" string equals the argument (strcmp), plus +0x804 table entries with the same create_name (fn_800E60A4) |
| `800E5E78` | `EnManager_CreateByCreateName` | walks the pending table at +0x804 and, for each entry whose "create_name" (EnEntry_GetCreateName) equals the string argument, activates it in a free slot (EnSlot_Activate) and erases it from the table (EnEntryTable_Erase) |
| `800E5FC4` | `EnEntry_Init` | copies an 8-byte tool-data reference into the entry and stores ObjType_FindByJmpName of it at +0x8 |
| `800E601C` | `EnEntry_GetRoom` | reads pos_x/pos_y/pos_z of the entry with ToolData_GetFloat and returns Room_FindAtPos of that point |
| `800E60A4` | `EnEntry_GetCreateName` | returns the "create_name" string (ToolData_GetString) of a 0xC-byte entry of the EnManager +0x804 table, or 0 when its tool-data reference is invalid |
| `800E6148` | `PlayerStartPoint_Set` | stores two words at +0x4/+0x8 and a 3-float position at +0xC of a per-player start record; used by EnManager_InitPlayerStartPoints |
| `800E61C0` | `StaticInit_GlobalEnObjThought` | .ctors entry: constructs the global EnObjThought at 0x803D7004 (EnObjThought_Ctor) and registers __dt__12EnObjThoughtFv with __register_global_object |
| `800E629C` | `EnEntryTable_Push` | appends a 0xC-byte element to the table whose count is at +0x600 and increments the count |
| `800E62CC` | `EnEntryTable_Erase` | removes the 0xC-byte element at the given address from a table whose count is at +0x600 by shifting later elements down and decrementing the count |
| `800E6648` | `Vec_BlendClampLength` | sets v = v*f1 + w*f3 (PSVECScale/PSVECAdd) and, when \|v\| >= f2, normalises v and rescales it to f2, returning 1 (else 0) |
| `800E6A3C` | `ToolData_GetPnt0Pos` | reads "pnt0_x"/"pnt0_y"/"pnt0_z" floats of tool-data entry (arg2, index arg3) into the 3-float output in arg1 |
| `800E6C5C` | `EnThought_GetFloatingHeight` | returns the enemy map entry's integer "floating_height" as float, or, when the entry is invalid, a value computed from two map-collision height queries (fn_800BBE08/fn_800BBE2C) at the Character position |
| `800E6DE4` | `EnThought_StartKieru` | sets the owner action "KIERU" via EnThought_SetAction and then fades/hides the Character via fn_800BF410, fn_800BFC70 and fn_800BFB48; called from three enemy strategies |
| `800E7114` | `EnThought_GetTmbValue` | returns Tmb_GetValue for the owner Character's type index (fn_8006A354 of +0x3C), current animation (+0xC8) and frame (+0xD0) with the key string passed in r4 ("attack", "birth", "a1col_timing" ...) |
| `800E83A0` | `EnThought_DropItem` | picks ItemInfo "sheart" when the item table id (EnThought_GetItemTableId) is 3 and +0x900->+0xC >= 2, otherwise ItemAppearTable_PickItem for that table, then spawns it at the enemy Character position via ItemInfo_Spawn; called from EnThought_HandleMessageDefau |
| `800E8438` | `EnThought_GetItemTableId` | returns the enemy map entry's "item_table" int when present and non-zero, otherwise a default looked up from the Character's type via EnemyParam_GetNormalItemTblId |
| `800E8658` | `ItemFishingTable_GetItem` | finds the "itemfishingtable" tool data, clamps/wraps the column index into the row's range and returns ItemInfo_FindByName of that cell, or an empty reference when the table/row is missing or the cell matches the empty-name string |
| `800E87B0` | `ItemAppearTable_MarkRowCharTypes` | for every cell of row arg2 in "itemappeartable" that is not nothing/money and has a character type, sets byte flags[fn_8006A354(type)] = 1 in the arg1 array |
| `800E8880` | `TreasureTable_MarkOtherCharType` | looks up the room's treasure-table entry (TreasureTable_FindByRoom), reads its "other" item name and marks that item's character type in the flag array with ItemInfo_MarkCharType |
| `800E8904` | `Item_SpawnCharacterAt` | spawns a character of the given type through Mission_SpawnCharacter, positions it (Character_SetPos), resets its alpha bytes +0xE3/+0xE7, calls fn_8018A1E0(0x1875) for key types (ObjType_IsKeyType) and gives it a random scatter direction (Rand_Float01, sin, co |
| `800E8E0C` | `ItemInfo_MarkCharType` | if the item is neither nothing nor money and ItemInfo_GetCharacterType >= 0, sets flags[fn_8006A354(type)] = 1 in the byte array arg2 |
| `800E8EF4` | `ItemInfo_Spawn` | returns -1 for nothing/money items or when ItemInfo_IsFlaggedInPlayerData; otherwise resolves "character_name" to an ObjType, spawns it with fn_800E8904 (special types placed relative to the room centre) and stores the ItemInfo reference at +0x98 of the spawne |
| `800E9290` | `ItemInfo_IsKeyOrListedType` | returns 1 when ItemInfo_IsKey, otherwise whether the item's "character_name" ObjType is one of the 8 ids in lbl_8020C950; ItemInfo_Spawn uses room-centre placement when true |
| `800E9358` | `ItemInfo_IsFlaggedInPlayerData` | for key items tests bit "OpenDoorNo" of the bit array at playerdata +0x5C; for others tests the ObjType bit in playerdata +0x60 (PlayerData_TestObjTypeBit); ItemInfo_Spawn refuses to spawn when true |
| `800E9464` | `ItemInfo_IsKey` | returns 0 for an invalid or "nothing" item, otherwise ObjType_IsKeyType of its "character_name" ObjType; only key items are queried for "OpenDoorNo" |
| `800E95C0` | `Mission_GetLuigiAppearPoint` | looks up the "luige" CharacterInfo entry for an appear-point number via the global MissionMode and reads its pos_x/pos_y/pos_z and optional "dir_y"; returns 0 if not found; called from EvtScr_Interpret |
| `800E96B8` | `Mission_FindPlayerInRange` | forwards its two arguments to EnManager_FindPlayerInRange on the global MissionMode's EnManager |
| `800E96E8` | `Mission_FindNearestPlayerInCylinder` | forwards its arguments to EnManager_FindNearestPlayerInCylinder on the global MissionMode's EnManager |
| `800E971C` | `Mission_FindNearestPlayer` | forwards its arguments to EnManager_FindNearestPlayer on the global MissionMode's EnManager |
| `800E9750` | `Mission_GetPlayer` | EnManager_GetPlayer(n) on the global MissionMode's EnManager; Player_Get uses it for n < 0x100 and the per-player loops (count lbl_804D80B0+1) of MainGameMgr use it |
| `800E977C` | `Mission_SpawnCharacter` | forwards (type, arg) to EnManager_SpawnCharacter on the global MissionMode's EnManager (lbl_804D8C60->+0x08); 16 callers |
| `800E98E0` | `Mission_GetEnSlotRange` | EnManager_GetSlotRange on the EnManager of the global MissionMode (lbl_804D8C60->+0x08); 50 callers iterate the result and read each slot's Character with EnSlot_GetCharacter |
| `800E9948` | `Mission_CountEnemiesInRoom` | forwards its argument to EnManager_CountInRoom on the global MissionMode's EnManager (lbl_804D8C60->+0x08); callers CondEnemyDie_ExecState and CondNotComplete_ExecState |
| `800E9974` | `Mission_CountByCreateName` | forwards to EnManager_CountByCreateName on the global EnManager; only caller CondEnemyGroupDie_ExecState |
| `800E99A0` | `EnSlot_Dtor` | array element destructor registered by EnManager_Ctor: calls the slot's EnThought virtual destructor (vtable at +0x804) with 1, then __dl__FPv when the flag is positive |
| `800E9A0C` | `EnSlot_Attach` | stores the EnThought in the slot, the type info fn_800DAC84(thought->char->+0x3C) at +0x08, sets state +0x04 = 2 and clears byte +0x0C |
| `800E9A58` | `EnSlot_Activate` | sets slot state 2, initialises the EnThought (EnThought_Activate), applies the "invisible" map flag (fn_800E9CDC) and calls its strategy's virtual slot 3; returns 0 on failure |
| `800E9ACC` | `EnSlot_Release` | sets slot state 1, shuts the EnThought down (EnThought_Deactivate) and moves its Character to the slot's reset position with Character_SetPos |
| `800E9C38` | `EnSlot_HandleMessageDefault` | passes the message to EnThought_HandleMessageDefault for the thought stored at +0x0 of the EnManager slot |
| `800E9C5C` | `EnSlot_GetCharacter` | returns slot->thought->+0x808 (the Character) or 0 when the slot has no EnThought; 64 callers |
| `800E9CDC` | `EnSlot_ApplyInvisibleFlag` | resets the character's map position (fn_800E6ED0) and sets alpha bytes +0xE3/+0xE7 of the Character to 0 or 0xFF from the entry's "invisible" bool (ToolData_GetBool) |
| `800EA0A8` | `ObjType_IsKeyType` | returns whether the ObjType id is one of the 5 entries of lbl_8020C98C; the types for which ItemInfo_IsFlaggedInPlayerData reads an "OpenDoorNo" door number |
| `800EA1B4` | `CharMessage_Init` | initialises a 0x1C-byte message: copies the id word from *arg2 to +0x0 and zeroes +0x4..+0x18; built right before calls to EnThought_HandleMessageDefault, whose switch reads the id at +0x0 |
| `800EA510` | `EnEntry_Equals` | compares two entry records: equal when their index words (+4) match and the referenced tool data objects have the same +4 word |
| `800EA820` | `JmpMessageSender_Ctor` | constructor: calls MessageSender_Ctor and then stores __vt__16JmpMessageSender at this+0x00; called from MissionMode_Ctor |

</details>

### Round 4: HUD, room archives, options, account screen, cameras (0x80005760-0x80060000)

Descriptive names (ours), worked outward from already-named anchors: HUD modules and their texture slots (named from their .bti paths and GameHud callers), room archive handles, event hook bodies (EventNN_OnStart / OnFrame / OnTeardown, from the three event hook tables), game options and save flags, the data-select and controller screens, the ACCOUNT tally screen (res_acnt.szp), the three camera controllers and the main-game world steps. Nothing was named from a virtual-slot position alone.

192 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `80006B84` | `DvdLoad_IsBusy` | returns (DvdLoad_RequestPool+0x2200 != 0); that word is incremented when DvdLoad_ReadSync/ReadQueued/SzpAsync queue a read and decremented in DvdLoad_FinishRequest, so it counts pending reads; callers (Scene_CheckChange, PauseMenu_Run, SceneBoot_LoadGameArchiv |
| `80006BA0` | `DvdLoad_GetBufferAlign` | returns DvdLoad_RequestPool+0x2204 (1 after DvdLoad_Init, -1 set by DvdLoad_SzpAsync); DvdLoad_ThreadMain multiplies it by 32 and passes it as the alignment to DvdLoad_AllocBuffer, so its sign picks head or tail allocation |
| `80007EF0` | `Video_GetSpareXfb` | returns lbl_804D8048, which Video_SetDoubleBuffer(0) sets to the frame buffer that stops being current; Wipe_Draw switches to single buffering, then uses this buffer as the GXCopyTex destination for its screen capture |
| `8000ADFC` | `MainGame_GetViewCount` | returns lbl_804CFF90; MainGame_DrawNormal loops the view index from 0 up to this value, drawing each view (fn_8000BB98) and its HUD (GameHud_Draw(i)); written only by MainGame_SetViewCount |
| `8000AE04` | `MainGame_SetViewCount` | stores its argument in lbl_804CFF90, the loop bound MainGame_DrawNormal reads through MainGame_GetViewCount; callers fn_80010F20 (1 or 2 views) and fn_80011150 |
| `8000BB98` | `MainGame_DrawView` | called by MainGame_DrawNormal once per view index (0..MainGame_GetViewCount): draws the rooms (fn_80011824/fn_80011924), the MainGameMgr_DrawGlobal passes 2-4 and, for view 0 only, particles and effects with Camera_SetPerspective |
| `8000C3B8` | `MainGame_GetMapPhase` | returns lbl_804D80D0, the map-mode phase MainGame_UpdateMapMode advances (1 = GbhModel loading, 2 = map screen running) and MainGame_CloseMap resets to 0 |
| `8000D0AC` | `Rank_CalcFromMoney` | compares the money argument against the 7 ascending thresholds at 0x8020BE00 (5,000,000 ... 100,000,000) and stores the 1-based bracket index in lbl_804D8100 (0 when money is 0); callers DataSelect_Run and the account screen |
| `8000D1C4` | `Rank_Get` | returns lbl_804D8100, the rank index written by Rank_CalcFromMoney and read by SceneEnding_Init |
| `80010D58` | `GameWorld_Init` | Only caller SceneMainGame_Init; clears the world state lbl_803A3C78 / flags lbl_804D8160-61 and runs the room/map subsystem inits including MapInfo_LoadRoomTables. |
| `80010DD4` | `GameWorld_LoadResources` | Main-game init step that calls FurnitureInfo_LoadAll, SkyBox_Init and other world-resource loaders. |
| `80010E9C` | `GameWorld_CreateCameras` | Wrapper whose only work is CamCtrl_CreateAll; called from the main-game init step fn_8000BFF0. |
| `800115B4` | `GameWorld_Update` | Only caller SceneMainGame_Update; switches on its mode argument (0: two light updates, 1: full world update fn_800114B4). |
| `800115F8` | `GameWorld_DrawViews` | Called by MainGame_DrawNormal/MainGame_DrawAccount; for each view record in lbl_803A3C98 selects the camera controller (CamCtrl_SetCurrent, CamCtrl_ApplyToMainCamera) and draws it. |
| `80011990` | `GameWorld_Destroy` | Only caller SceneMainGame_Exit; tears down the world subsystems including CamCtrl_DestroyAll. |
| `8001F2F4` | `RoomArc_CreateFromArchive` | news a 0x40-byte handle, RoomArc_Clear, then RoomArc_InitFromArchive with (archive, callback); caller fn_8001A09C |
| `8001F35C` | `RoomArc_CreateFromAram` | news a 0x40-byte handle, RoomArc_Clear, then RoomArc_InitFromAram; callers MapScreen_LoadArchive and MapScreen_LoadRooms |
| `8001F3C4` | `RoomArc_OnArcLoaded` | DvdLoad completion callback passed by RoomArc_StartLoad for .arc and .szp-without-buffer: stores DvdLoad_GetArchive into handle +8, calls the handle's callback +4 and sets state 2 |
| `8001F424` | `RoomArc_OnSzpLoaded` | DvdLoad completion callback for .szp with a buffer: Yay0_Decompress into the handle's buffer (+0x18), mounts a new JKRMemArchive on it into +8, calls the callback and sets state 2 |
| `8001F4C8` | `RoomArc_Unload` | if the handle is in use: unmounts the archive through its vtable +0xC unless borrowed, frees the +0xC/+0x10 arrays (Runtime_DestroyNewArray) and the +0x14 block, then clears all fields |
| `8001F59C` | `RoomArc_Dtor` | same release as RoomArc_Unload followed by RoomArc_Clear and __dl when the delete flag is positive; callers MapScreen destroy (fn_8002A1F4) and the room teardown |
| `8001F658` | `RoomArc_StartLoad` | state +2 = 1, then by file extension: ".szp" -> DvdLoad_ReadQueued with RoomArc_OnSzpLoaded (when a buffer is given) or DvdLoad_SzpAsync, ".arc" -> DvdLoad_ArcAsync, both with RoomArc_OnArcLoaded; stores the callback at +4 |
| `8001F734` | `RoomArc_InitFromArchive` | marks the handle as borrowed (flag 1 in +0), stores an already-mounted archive at +8 and the callback at +4, calls the callback and sets state +2 = 2 (loaded) |
| `8001F78C` | `RoomArc_InitFromAram` | state +2 = 1, stores the callback, mounts the archive with AramArc_Load into +8, calls the callback and sets state 2 |
| `8001FCCC` | `RoomArc_Clear` | zeroes every field of the 0x40-byte room archive handle (state byte +2, callback +4, archive +8, buffers +0xC..+0x38); used by both creators and by the destructor |
| `8001FDC8` | `CamCtrl_Init` | Constructor-style reset of a 0xEC camera-controller object (flags +0 cleared, 640x480 viewport fields, zeroed float params); called by CamCtrl_CreateAll. |
| `8001FEBC` | `CamCtrl_Begin` | Called by EvtCamera_Start/StartG/SetTarget: refuses or restarts when active flag bit 0 of +0 is already set, saves the live parameters (CamCtrl_SaveRestoreParams) and marks the controller active. |
| `8001FF64` | `CamCtrl_End` | Called by EvtCamera_End/EndFast: if active, optionally restores the saved parameters (CamCtrl_SaveRestoreParams mode 1) and clears flag bits 0 and 3 of +0. |
| `8002021C` | `CamCtrl_SaveRestoreParams` | Copies the live parameter block +0x80.. to the backup block +0x14.. when r4 is 0 and back again otherwise; callers CamCtrl_Begin/CamCtrl_End. |
| `800203E4` | `CamCtrl_CreateAll` | Allocates three 0xEC camera-controller objects (operator new 0xEC, defaults at +0xAC/+0xB0, CamCtrl_Init) into the array lbl_803A4C80; only caller GameWorld_CreateCameras. |
| `8002064C` | `CamCtrl_SetCurrent` | Stores its argument into the current camera-controller pointer lbl_804D8240, always passed an element of lbl_803A4C80. |
| `80020790` | `CamCtrl_ApplyToMainCamera` | Reads the current controller lbl_804D8240 and writes its computed eye/target/params into Camera_Main; called from the per-view draw loop. |
| `800208DC` | `CamCtrl_DestroyAll` | Deletes the three objects of lbl_803A4C80 created by CamCtrl_CreateAll; only caller GameWorld_Destroy. |
| `80029C08` | `MapScreen_IsArchiveLoaded` | returns 1 when the map archive handle lbl_804D8308 (created by RoomArc_CreateFromAram in MapScreen_LoadArchive/LoadRooms) exists and its state byte +2 is 2; MainGame_CloseMap only closes the map when this is true |
| `80029C38` | `MapScreen_Update` | called by MainGame_UpdateMapMode once the map phase is 2 (map screen running) |
| `8002A1F4` | `MapScreen_Destroy` | only caller MainGame_CloseMap: RoomArc_Dtor on the map archive handle lbl_804D8308 and frees the two map object arrays (lbl_804D830C, lbl_804D832C) with Runtime_DestroyNewArray |
| `8002BF48` | `EventMgr_GetCurrentFrame` | returns +0x3C of the current event slot lbl_804D8378; EventMgr_Update clears it when the event archive load starts, calls the start hook while it is 0 and increments it once per frame |
| `8002BF54` | `EventMgr_FinishCurrent` | sets flag 2 in word +0 of the current event slot; EventMgr_Update calls it when EvtScr_Run returns non-zero and calls Event_Finish for a slot with that flag |
| `8002CB84` | `Event00_OnStart` | EventMgr_StartHooks[0] (start hook of /Event/event00.szp): only calls EventMgr_GetCurrentArchive and discards the result |
| `8002CBA4` | `Event00_OnFrame` | EventMgr_EndHooks[0], which EventMgr_Update calls on every frame after the first: only reads EventMgr_GetCurrentFrame |
| `8002CBCC` | `Event01_OnFrame` | EventMgr_EndHooks[1] per-frame hook of event01: only reads EventMgr_GetCurrentFrame |
| `8002CBF0` | `Event02_OnStart` | EventMgr_StartHooks[2]: news the 0x17C-byte object lbl_804D8D50 (fn_80121D08 with mode 0) after EventMgr_GetCurrentArchive |
| `8002CC14` | `Event02_OnFrame` | EventMgr_EndHooks[2] per-frame hook: EventMgr_GetCurrentFrame then fn_80122654, which updates lbl_804D8D50 |
| `8002CC38` | `Event02_OnTeardown` | EventMgr_TeardownHooks[2]: fn_80121CD0 deletes lbl_804D8D50 |
| `8002CC5C` | `Event03_OnFrame` | EventMgr_EndHooks[3] per-frame hook of event03: only reads EventMgr_GetCurrentFrame |
| `8002CC8C` | `Event05_OnStart` | EventMgr_StartHooks[5]: news a 0x30-byte object (EvtModelTex_Init) into lbl_804D86C8 with type word 2 (MainGame_DrawNormal draws it with EvtModelTex_Render), then EvtModelTex_SpawnShower |
| `8002CCD8` | `Event05_OnFrame` | EventMgr_EndHooks[5] per-frame hook: builds a matrix (fn_80028908) and applies it (fn_80059710) to the model at +0x24 of lbl_804D86C8 |
| `8002CD14` | `Event05_OnTeardown` | EventMgr_TeardownHooks[5]: deletes lbl_804D86C8 (EvtModelTex_Dtor) and calls EvtModelTex_RemoveShower |
| `8002CD48` | `Event06_OnStart` | EventMgr_StartHooks[6]: news two 0x30-byte objects (EvtModelTex_Init) of type 5 into lbl_804D86C8 and lbl_804D86CC, then fn_80060564 |
| `8002CDB8` | `Event06_OnFrame` | EventMgr_EndHooks[6] per-frame hook: builds two matrices from the constant vectors at 0x8020C008 (C_MTXLookAt) and applies them to the models of lbl_804D86C8 and lbl_804D86CC |
| `8002CEB0` | `Event06_OnTeardown` | EventMgr_TeardownHooks[6]: fn_80060B6C, then deletes lbl_804D86C8 and lbl_804D86CC (EvtModelTex_Dtor) |
| `8002CFD4` | `Event25_OnStart` | EventMgr_StartHooks[25]: only calls fn_800376A4 |
| `8002D06C` | `Event35_OnFrame` | EventMgr_EndHooks[35] per-frame hook: only calls fn_8003783C |
| `8002D150` | `Event52_OnStart` | EventMgr_StartHooks[52]: news lbl_804D8D50 with fn_80121D08 mode 1 (Event02_OnStart uses mode 0) |
| `8002D174` | `Event52_OnFrame` | EventMgr_EndHooks[52] per-frame hook: EventMgr_GetCurrentFrame then fn_80122680 on lbl_804D8D50 |
| `8002D198` | `Event52_OnTeardown` | EventMgr_TeardownHooks[52]: fn_80121CD0 deletes lbl_804D8D50 |
| `8002D244` | `Event64_OnTeardown` | EventMgr_TeardownHooks[64]: Character_FindByName("dbaby"), takes its strategy (fn_80098058) and EnemyStrategy_SetNextState(1) |
| `8002D2A0` | `Event68_OnTeardown` | EventMgr_TeardownHooks[68]: only calls fn_800377C4 |
| `8002D310` | `Event75_OnTeardown` | EventMgr_TeardownHooks[75]: Character_FindByName("dkopabody"), its strategy (fn_80098058), EnemyStrategy_SetNextState(0xC) |
| `8003AEE0` | `StaticInit_TitleScreen` | .ctors entry: HudTexture_Init on four slots of lbl_803CE278, the texture slots TitleScreen_Run and TitleScreen_Free use |
| `8003AFEC` | `HudTex_EmitQuadVtxColors` | GXBegin of one quad (position, colour, texcoord) with four caller-supplied vertex colours; only caller HudTex_DrawQuadVtxColors |
| `8003B0E8` | `HudTex_DrawQuad` | (texture, x, y, w, h): loads the J2D texture's ResTIMG (JUTTexture_Load when +0xFC is set), sets a one-stage textured TEV with blending and emits one GX quad with full 0..1 texture coordinates; used by all HudTexture_DrawTinted* and ScreenWipe_Draw |
| `8003B264` | `HudTex_DrawQuadCentered` | subtracts half of w/h from x/y and calls HudTex_DrawQuad |
| `8003B29C` | `HudTex_DrawQuadSubRect` | like HudTex_DrawQuad but the texture coordinates are computed from a source rectangle given in texels (divided by the image width/height in ResTIMG +0x3C/+0x3E) |
| `8003B43C` | `HudTex_DrawQuadVtxColors` | loads the texture, sets TEV/blend and a channel that uses vertex colour, then HudTex_EmitQuadVtxColors |
| `8003B520` | `PaneBlink_Init` | stores the pane pointer at +0 of an alpha-blink record and calls PaneBlink_SetParams(step, half period); callers DataSelectMenu_Load, GameHud_Load, PauseMenu_LoadLayout and the save/account screen set-ups |
| `8003B54C` | `PaneBlink_SetParams` | blink record: counter +4 = half period, step +6, half period byte +8 |
| `8003B560` | `PaneBlink_Update` | counter +4 += step, then writes a triangle wave (rising for the first half period, falling for the second) into the pane alpha +0xCC of the pane at +0 |
| `8003B5C8` | `PaneBlink_UpdatePulse` | same record: counter +4 counts 0..209 and the pane alpha +0xCC is ramped up over 0-59, held over 60-119 and ramped down over 120-209, scaled by the argument (DataSelect, GameHud, PauseMenu, SaveScreen callers) |
| `8003B668` | `J2DPane_FadeIn` | adds a step to the pane byte +0xCC clamped at 255 (Math_AddClampMax); +0xCC is the pane alpha: J2DPane_Ctor sets it to 0xFF and J2DPane_Draw multiplies it with the parent's +0xCD |
| `8003B6AC` | `J2DPane_FadeInTo` | adds a step to pane alpha +0xCC clamped at a caller limit (itself capped at 255) |
| `8003B700` | `J2DPane_FadeOut` | subtracts a step from pane alpha +0xCC clamped at 0 (Math_SubClampMin) |
| `8003BD88` | `HudTexture_Init` | clears words +0/+4/+8 and sets the colour bytes +0xC..+0xF to 0xFF; called for every 0x18-byte HUD texture slot by the HUD static initialisers (GameHud_TexSlots, LifeMeter_Work, HudTimer_Work, MsgWindow_TextBuffers ...) and by HudTexture_Ctor |
| `8003BDB0` | `HudTexture_SetPos` | stores three words at +0/+4/+8 of a HUD texture slot; +0/+4 are the x/y that HudTexture_Draw passes to J2DPicture_Draw |
| `8003BDC0` | `HudTexture_SetColor` | stores four bytes at +0xC..+0xF of a HUD texture slot; HudTexture_DrawTinted* pass that word to GXSetChanMatColor as the material colour (20 HUD callers) |
| `8003BE9C` | `HudTexture_Draw` | J2DPicture_Draw of the slot's texture (+0x10) at the slot's x/y (+0/+4) with the image's width/height (ResTIMG +0x3C/+0x3E); callers GameHud_Draw/DrawParts |
| `8003BEEC` | `HudTexture_DrawAt` | J2DPicture_Draw of the slot's texture at caller-given x/y with the image's own width/height; callers MsgWindow_Render and two screens |
| `8003BF30` | `HudTexture_DrawTinted` | GXSetChanMatColor(slot colour +0xC) then HudTex_DrawQuad at the slot's x/y with the image size |
| `8003BF94` | `HudTexture_DrawTintedAt` | GXSetChanMatColor(slot colour) then HudTex_DrawQuad at caller-given x/y with the image size (MsgWindow_Render and 8 HUD callers) |
| `8003C010` | `HudTexture_DrawTintedRect` | GXSetChanMatColor(slot colour) then HudTex_DrawQuad with caller-given x, y, w, h |
| `8003C080` | `HudTexture_DrawTintedScaled` | GXSetChanMatColor(slot colour) then HudTex_DrawQuad at x/y with the image width/height multiplied by f1 |
| `8003C158` | `HudTexture_DrawTintedScaledBottom` | like HudTexture_DrawTintedScaled but y is reduced by the scaled height, so the quad's bottom edge sits at y |
| `8003C250` | `HudTexture_DrawTintedScaledCentered` | GXSetChanMatColor(slot colour) then HudTex_DrawQuadCentered at the slot's x/y with the image size times f1 |
| `8003C310` | `HudTexture_DrawTintedSubRect` | GXSetChanMatColor(slot colour) then HudTex_DrawQuadSubRect with the caller's rectangle and source rectangle |
| `8003C3C0` | `HudTexture_DrawVtxColors` | GXSetChanMatColor(slot colour) then HudTex_DrawQuadVtxColors at x/y with the image size and the caller's vertex colours |
| `8003C44C` | `HudTexture_DrawVtxColorsRect` | as HudTexture_DrawVtxColors but with caller-given width and height |
| `8003C4DC` | `HudTexture_DrawVtxColorsScaledBottom` | as HudTexture_DrawVtxColors with the image size scaled by f1 and y reduced by the scaled height |
| `8003C5E4` | `TitleScreen_FreeTexture` | same body as HudTexture_Free (virtual destructors of +0x10 and +0x14); only caller TitleScreen_Free |
| `8003C654` | `HudTexture_Free` | calls the virtual destructor (vtable +8, flag 1) of the textures at +0x10 and +0x14 of a HUD texture slot (HudTexture_Load stores its J2DNameTexture_k3 at +0x10); called by every HUD Destroy function |
| `8003EAB4` | `StaticInit_GameHud` | .ctors entry: HudTexture_Init on nine GameHud_TexSlots slots and a four-entry array at +0x120 |
| `8003F7C4` | `HudNumber_FreeTextures` | called by GameHud_Destroy; HudTexture_Free on the HudNumber_TexSlots digit slots |
| `80040560` | `StaticInit_HudNumber` | .ctors entry: two arrays of ten HudTexture_Ctor slots in HudNumber_TexSlots, one more slot at +0x1E0 and a two-entry array at lbl_804D8480 |
| `800405F0` | `HudTexture_Ctor` | array element constructor passed to Runtime_ConstructArray (stride 0x18) for the HUD texture slot arrays; calls HudTexture_Init and returns this |
| `80040F14` | `LifeMeter_Update` | GameHud_Update calls it with the LifeMeter object lbl_804D84CC (from LifeMeter_Create); reads player data and sets LifeMeter_Work slot positions/colours |
| `800417F8` | `LifeMeter_Draw` | GameHud_DrawParts calls it with lbl_804D84CC; draws LifeMeter_Work slots |
| `80041D38` | `StaticInit_LifeMeter` | .ctors entry: HudTexture_Init on seven LifeMeter_Work slots and an array of six HudTexture_Ctor slots at +0xA8 |
| `800441CC` | `StaticInit_MsgWindow` | .ctors entry: HudTexture_Init on six slots at MsgWindow_TextBuffers+0xA00 and a 19-slot HudTexture_Ctor array at +0xA90 |
| `800442EC` | `GoodNight_Update` | raises the alpha lbl_804D855C by 2 or 3 per frame (alternating with the frame count) up to 255 and applies it to the GoodNight slot lbl_803CF4E8 (used by GoodNight_Create/Destroy) |
| `80044380` | `GoodNight_Draw` | Gfx_Begin2D and HudTexture_DrawTintedAt of the GoodNight slot lbl_803CF4E8 at lbl_804D8554/8556 |
| `800443F8` | `StaticInit_GoodNight` | .ctors entry: HudTexture_Init of lbl_803CF4E8, the slot GoodNight_Create loads |
| `8004463C` | `HudTimer_Update` | GameHud_Update calls it with the HudTimer object lbl_804D8560 (created by HudTimer_Create in GameHud_Load); works on HudTimer_Work texture slots |
| `80044C4C` | `HudTimer_Draw` | draws the HudTimer_Work texture slots; called from the GameHud part drawer fn_8003D634 with the position of GameHud texture slot +0x78 |
| `80044DAC` | `HudTimer_FreeTextures` | only caller HudTimer_Destroy; HudTexture_Free on the HudTimer_Work slots |
| `80044E20` | `StaticInit_HudTimer` | .ctors entry: HudTexture_Init on the three HudTimer_Work slots and an array of 16 HudTexture_Ctor slots at +0x48 |
| `80044E80` | `HudRoomName_Create` | GameHud_Load stores the result in lbl_804D8568; calls HudRoomName_LoadTextures |
| `80044EB0` | `HudRoomName_Destroy` | GameHud_Destroy: HudRoomName_FreeTextures then __dl when the delete flag is positive |
| `80044F04` | `HudRoomName_LoadTextures` | HudTexture_Load of the floor-name textures /kawano/roomname/e_1f, e_2f, e_3f, e_r1, e_b1.bti (table 0x803058EC) and e_labo, e_galler, e_kunren, e_press.bti (table 0x8030597C) into lbl_803CF6C8, then initial positions/colours |
| `800450B0` | `HudRoomName_Update` | GameHud_Update calls it with lbl_804D8568 (the room-name object) |
| `800458D0` | `HudRoomName_DrawOnMap` | draws the floor/area name chosen from the scene id (lbl_804D80C8) over the map screen; only caller HudRoomName_DrawMap |
| `80045BDC` | `HudRoomName_Draw` | GameHud_DrawParts calls it with lbl_804D8568; unless a message window is active draws the floor-name slot and the special-room slot (lbl_803CF740 + index*0x18) at the object's stored positions |
| `80045C84` | `HudRoomName_FreeTextures` | HudTexture_Free on the room-name slots lbl_803CF6C8 (1 + 5 floor + 4 special-room slots) |
| `80045D18` | `HudRoomName_DrawMap` | called by MainGame_DrawMapMode: Gfx_Begin2D and HudRoomName_DrawOnMap for lbl_804D8568 |
| `80045D48` | `StaticInit_HudRoomName` | .ctors entry: HudTexture_Init of lbl_803CF6C8 and HudTexture_Ctor arrays of 4 and 5 slots after it (the slots HudRoomName_LoadTextures fills) |
| `80045F58` | `EMeter_Update` | GameHud_Update calls it with the EMeter object lbl_804D8588 (from EMeter_Create) |
| `80046120` | `EMeter_Draw` | GameHud_DrawParts calls it with lbl_804D8588; draws EMeter_TexSlots |
| `80046510` | `EMeter_FreeTextures` | only caller EMeter_Destroy; HudTexture_Free on EMeter_TexSlots |
| `800465A0` | `StaticInit_EMeter` | .ctors entry: HudTexture_Ctor arrays of 10 and 3 slots in EMeter_TexSlots plus one HudTexture_Init slot at +0x138 |
| `80046614` | `HudStub_Create` | GameHud_Load stores the result in lbl_804D8598; only calls HudStub_Init |
| `80046644` | `HudStub_Destroy` | GameHud_Destroy: HudStub_Free (empty) then __dl |
| `80046698` | `HudStub_Init` | writes fixed position/colour constants (0xBE, 0x190, ...) into the object and small globals at lbl_804D859C..A4; nothing reads them in the per-frame functions |
| `800466E0` | `HudStub_Update` | empty function GameHud_Update calls with lbl_804D8598 |
| `800466E4` | `HudStub_Draw` | empty function GameHud_DrawParts calls with lbl_804D8598 |
| `800466E8` | `HudStub_Free` | empty function, only caller HudStub_Destroy |
| `800493E8` | `DataSelect_UpdateModels` | only caller DataSelect_Update (with the data-select object lbl_804D85E8): MdlInst_SetFrame/MdlInst_Calc of the screen's model instances in lbl_803CF9F4 |
| `800494E4` | `DataSelect_Draw3D` | first step of DataSelect_Draw: Camera_SetPerspective, viewport/scissor, lights (fn_80057F90), MdlInst_CalcViewMtx and Mdl_DrawOpa/Mdl_DrawXlu of the data-select models, then a GXCopyTex of the frame |
| `8004CC2C` | `DataSelect_Draw2D` | DataSelect_Draw step after particles: J2D ortho set-up, J2DScreen_Draw of the menu layout plus HudTexture_DrawAt and SysText text |
| `8004CDD4` | `DataSelectMenu_Dtor` | called by DataSelect_Destroy on lbl_804D85E8 before __dl: destroys the model instances (MdlInst_Dtor), fn_801155F8 and unmounts the res_slct archive lbl_804D85E0 |
| `8004D070` | `DataSelect_GetArchive` | returns lbl_804D85E0, the archive (/Kawano/ENGLISH/res_slct.szp) DataSelectMenu_Load mounts with DvdLoad_SzpSync and fn_8004CDD4 frees; DataSelect_EmitMenuSmoke calls its vtable to fetch a resource |
| `8004D0EC` | `SaveData_SetWasReset` | stores the flag lbl_804D85F8; MemCard_ReadSaveFile sets it to 1 after re-initialising all slots and the options block, to 0 after a normal CARDRead, and DataSelect_Run clears it |
| `8004D0F8` | `SaveData_WasReset` | returns lbl_804D85F8; fn_80047798 switches the data-select menu to state 0x15 when it is set |
| `8004D12C` | `DataSelect_GetSlot` | returns the selected save slot lbl_804D85F9 that DataSelect_SetSlot stores |
| `8004D3BC` | `GameOptions_LoadFromSave` | copies the 16 bytes of SaveMgr_GetSharedBlock into the live options block lbl_803CFAA0; callers DataSelectMenu_Load and DataSelect_Run |
| `8004D400` | `GameOptions_StoreToSave` | copies the live options block lbl_803CFAA0 into SaveMgr_GetSharedBlock; callers DataSelect_Run, PauseMenu_Run and the controller screen |
| `8004D448` | `GameOptions_ApplyRumble` | GameOptions_ApplyRumbleSetting on the live options block lbl_803CFAA0 |
| `8004D470` | `GameOptions_ApplySoundAndStore` | GameOptions_ApplySoundMode on lbl_803CFAA0, then copies the block into SaveMgr_GetSharedBlock |
| `8004D4C8` | `GameOptions_LoadAndApply` | copies SaveMgr_GetSharedBlock into lbl_803CFAA0, applies it with GameOptions_ApplyAll and copies it back; only caller SceneBoot_LoadJob |
| `8004D544` | `GameOptions_ApplyPlayerSetting` | GameOptions_SendSettingToPlayer on lbl_803CFAA0; caller SceneMainGame_Init's object set-up (fn_8000C078) |
| `8004D56C` | `GameOptions_ApplyOSSoundMode` | GameOptions_SetOSSoundMode on lbl_803CFAA0; callers SaveScreen_SaveToSlot and the save-screen slot code |
| `8004D5C4` | `Math_AddClampMaxF` | float version of Math_AddClampMax: returns min(a + b, max) |
| `8004D5DC` | `Math_SubClampMinF` | float version of Math_SubClampMin: returns max(a - b, min) |
| `8004D5F4` | `Math_ApproachIntDamped` | returns cur + (target - cur) * rate, but moves by exactly one when the scaled step is below one in magnitude |
| `8004D808` | `AccountTally_Init` | Called only from AccountTally_Create; starts the async load of "/Kawano/ENGLISH/res_acnt.szp" into lbl_804D8608 and initialises the tally fields. |
| `8004DB9C` | `AccountTally_BuildLayout` | Called every frame by AccountTally_Run but only acts when load state lbl_804D860C is 1: builds the three J2DScreens in lbl_803CFA50 from the res_acnt archive and stores the tally textures. |
| `800501EC` | `AccountTally_Run` | Per-frame tally logic: calls AccountTally_BuildLayout, returns 0 until load state lbl_804D860C reaches 2, then runs a state switch on byte +1 (jumptable_80335C0C) driven by pad buttons and Sound_PlaySeNoPos. |
| `80050524` | `AccountTally_Render` | Called only by AccountTally_Draw; sets up a J2DOrthoGraph and draws the tally screens plus J2D_FillBoxXYWH boxes. |
| `8005094C` | `AccountTally_Free` | Called by AccountTally_Destroy; deletes the three J2DScreens in lbl_803CFA50, the screen at +0x134 and releases the res_acnt archive lbl_804D8608. |
| `80050A28` | `AccountTally_Create` | Only caller EvtAccount_Start (ACCOUNT event command); allocates the 0x8CC tally object, runs AccountTally_Init and stores it in lbl_804D8610. |
| `80050B04` | `AccountTally_Update` | Only caller MainGame_UpdateAccount; runs AccountTally_Run on the global tally object lbl_804D8610 and returns its result. |
| `80050B28` | `AccountTally_Draw` | Only caller MainGame_DrawAccount; renders the global tally object lbl_804D8610 through AccountTally_Render. |
| `80050B4C` | `AccountTally_Destroy` | Only caller MainGame_UpdateAccount after the tally finishes; frees the lbl_804D8610 object via AccountTally_Free and deletes it. |
| `80050B8C` | `HudTeresaR_Create` | GameHud_Load stores the result in lbl_804D8618; calls HudTeresaR_LoadTextures |
| `80050BBC` | `HudTeresaR_Destroy` | GameHud_Destroy: HudTeresaR_FreeTextures then __dl |
| `80050C10` | `HudTeresaR_LoadTextures` | HudTexture_Load("/kawano/teresar.bti") into lbl_803CFA60 and initial state |
| `80050C9C` | `HudTeresaR_Update` | alpha +0x16 fades up by 16 while player data word +0x74 is non-zero and down otherwise (0 in scenes 9-0xD except 0xC), then sets the teresar slot colour alpha |
| `80050D98` | `HudTeresaR_Draw` | GameHud_DrawParts calls it with lbl_804D8618; draws the teresar slot lbl_803CFA60 |
| `80051078` | `HudTeresaR_FreeTextures` | HudTexture_Free of lbl_803CFA60 |
| `800510A0` | `StaticInit_HudTeresaR` | .ctors entry: HudTexture_Init of lbl_803CFA60 |
| `800510C8` | `ControllerScreen_OnArchiveLoaded` | DvdLoad_SzpAsync completion callback passed by ControllerScreen_LoadArchive: sets the loaded flag lbl_804D8628 |
| `80051380` | `ControllerScreen_Run` | only caller ControllerScreen_Update (with lbl_804D862C): input handling with GameOptions_GetByte/SetByte, Player_SendMessage and sounds |
| `800516F0` | `ControllerScreen_Unload` | only caller ControllerScreen_Destroy: once the archive lbl_804D8620 is loaded, deletes the object at lbl_804D8624, unmounts the archive and clears the loaded flag |
| `800518EC` | `ControllerScreen_IsArchiveLoaded` | returns the loaded flag lbl_804D8628 (set by ControllerScreen_OnArchiveLoaded) while the controller-screen object lbl_804D862C exists, else 1; DataSelect_Update passes it to DataSelect_Run |
| `80055710` | `GameOptions_Ctor` | calls GameOptions_Init and returns this; called from StaticInit_SaveFile for the save data's options block |
| `80055740` | `GameOptions_Dtor` | destructor registered by StaticInit_GameOptions for the options block (__dl when the delete flag is positive) |
| `80055780` | `GameOptions_Init` | sets bytes +0 (sound mode) and +1 (rumble) to 1 and clears bytes +2..+0xF of a 16-byte options block |
| `800557E0` | `GameOptions_SetByte` | stores a byte at options+index (stbx); callers DataSelect_Run, PauseMenu_Run and the controller screen |
| `800557E8` | `GameOptions_GetByte` | returns the byte at options+index (lbzx); callers DataSelect_Run and the controller screen |
| `800557F0` | `GameOptions_ApplyRumbleSetting` | JUTGamePadRumble_SetEnabled(0xF0000000) when options byte +1 is set, else (0): byte +1 is the rumble switch |
| `8005582C` | `GameOptions_ApplySoundMode` | forces options byte +0 to 0 when OSGetSoundMode reports mono (and from 0 to 1 otherwise), then passes 0/1/2 to the sound output-mode call Sound_SetOutputMode |
| `800558C8` | `GameOptions_ApplyAll` | the sound-mode step of GameOptions_ApplySoundMode followed by the rumble step of GameOptions_ApplyRumbleSetting |
| `80055984` | `GameOptions_SendSettingToPlayer` | Player_SendMessage(0, 0x24) with argument 1 when options byte +2 is 0 and 2 otherwise |
| `800559F4` | `GameOptions_SetOSSoundMode` | OSSetSoundMode(0) when options byte +0 is 0 and OSSetSoundMode(1) when it is 1 or 2 |
| `80055A40` | `GameOptions_Reset` | same body as GameOptions_Init; called by SaveData_Reset and MemCard_ReadSaveFile on the shared options block at save data +0x4B5C |
| `80055AA0` | `GameOptions_CopyLiveTo` | copies the live options block lbl_803CFAA0 (16 bytes) to the destination; only caller SaveData_StoreCurrentGame |
| `80055ACC` | `StaticInit_GameOptions` | .ctors entry: initialises the record at lbl_803CFA78+0xC (fn_800554A8) and the live options block lbl_803CFAA0 (= lbl_803CFA78+0x28) with GameOptions_Init and registers their destructors |
| `80055B3C` | `ResCrcl_UpdateState` | once the res_crcl archive (lbl_804D8664) is loaded builds a J2DPicture from its "/ad_wipe_0.bti", then advances state byte +0 when the frame value from fn_80124820 passes 0x7DA, 0x80A, 0x837 and 0x83F |
| `80055C54` | `ResCrcl_Render` | 2D ortho set-up, J2D_FillBoxXYWH and J2DPicture_Draw of the ad_wipe picture; only caller ResCrcl_Draw |
| `80055FCC` | `ResCrcl_Update` | in scene 0xC only: ResCrcl_UpdateState on the ResCrcl object lbl_804D8660 (created by ResCrcl_Load); caller GameHud_Update |
| `80055FFC` | `ResCrcl_Draw` | in scene 0xC only: ResCrcl_Render on lbl_804D8660; caller GameHud_DrawParts |
| `8005602C` | `ResCrcl_Destroy` | in scene 0xC: deletes the picture (+8), unmounts the res_crcl archive lbl_804D8664 and frees lbl_804D8660; caller GameHud_Destroy |
| `80056690` | `HudList_UpdateMain` | only caller HudList_Update; walks the mission enemy slots (Mission_GetEnSlotRange/EnSlot_GetCharacter) and stores textures with JUTTexture_StoreTIMG |
| `80056F64` | `HudList_Render` | only caller HudList_Draw; J2D ortho set-up with a scissor rectangle and J2DScreen drawing |
| `800570CC` | `HudList_Create` | GameHud_Load: news a 0x144-byte object and builds its layout with ListScreen_LoadLayout (sgb_1.blo); stored in lbl_804D8674 |
| `80057194` | `HudList_Update` | GameHud_Update: HudList_UpdateMain on lbl_804D8674 |
| `800571B8` | `HudList_Draw` | called from the GameHud part drawer fn_8003D634 (when lbl_804D846C == 4): HudList_Render on lbl_804D8674 |
| `800571E8` | `HudList_Destroy` | GameHud_Destroy: frees lbl_804D8670 and deletes the lbl_804D8674 object |
| `8005831C` | `Mdl_SetZCompare` | stores a byte at Mdl render state lbl_803CFAB0+0x3C; Mdl_DrawOpa/DrawXlu/DrawSilhouette pass it as the compare-enable argument of GXSetZMode(+0x3C, LEQUAL, +0x3D) |
| `8005832C` | `Mdl_SetZUpdate` | stores a byte at lbl_803CFAB0+0x3D, the update-enable argument of the GXSetZMode call in Mdl_DrawOpa/DrawXlu/DrawSilhouette (DataSelect draws opaque with it on and translucent with it off) |
| `8005833C` | `Mdl_ResetRenderState` | sets the channel-count byte lbl_803CFAB0+0 and the Z compare/update bytes +0x3C/+0x3D of the Mdl render state to 1 |
| `80058354` | `Mdl_GetTexCoordCount` | returns lbl_804D86A0, the next texture-coordinate index that the Mdl TEV builders (fn_8005BB74, fn_8005C154) advance; caller Mdl_SetupMaterial |
| `8005835C` | `Mdl_GetTevStageCount` | returns lbl_804D86A2, the next TEV stage index that fn_8005BB74 increments for each GXSetTevOrder; caller Mdl_SetupMaterial |
| `80059710` | `MdlInst_CalcViewMtx` | copies the given matrix into the render state (lbl_803CFAB0+4), concatenates it with every joint/envelope matrix of the instance (+0x14 -> +0x18), derives the normal matrices into +0x1C (fn_8000A0D0) and flushes +0x18 with DCStoreRange; 19 callers before Mdl_D |
| `8005BAB4` | `Mdl_SetupMaterialChannels` | sets the render-state channel count (lbl_803CFAB0+0) to 2 when material byte +8 bit 0 is set, else 1, calls GXSetNumChans and copies material bytes +4/+5 into the channel-control preset table at 0x80338D10; only caller Mdl_SetupMaterial |

</details>

### Round 4: audio engine and sound front end (0x80188638-0x801ADEE4)

Descriptive names (ours; JAudio has no RTTI) from data flow: which channel, track or DSP-block fields a function reads and writes, which DSP/DVD/AI/ARQ calls it makes, and which frame loop or sequence opcode handler calls it. Sound ids: the top two bits select the class (0 = sound effect with its category in bits 12-19, 0x80000000 = sequence, 0xC0000000 = stream). Sequence parameter 1 is volume and 2 is pitch; the setters for parameters 4, 8 and 0x10 are not named because their meaning is not proven.

359 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `80188638` | `Sound_LoadDeferredWaveGroups` | calls AudioSys_LoadDeferredWaveGroups on lbl_804D7828; caller SceneBoot_LoadJob |
| `8018865C` | `Sound_Update` | calls AudioSys_UpdateOncePerFrame and then the nine deferred callbacks in lbl_803F019C, clearing each one that returns non-zero; caller Game_RunScene |
| `801886D8` | `Sound_SetListener` | stores the caller's arguments into listener record 0 of the sound system through fn_8018D6E8; caller Camera_Reset |
| `80188714` | `Sound_StartBootPcm` | calls AudioPcmBuf_Start(buf, 0x1E800, 3); caller SceneBoot_LoadJob |
| `80188740` | `Sound_IsBootPcmPlaying` | returns AudioPcmBuf_IsPlaying; caller SceneBoot_LoadJob |
| `80188760` | `Sound_RequestBgm` | when lbl_804D91B8 is 1 and lbl_804D91B1 is 0 records the id in lbl_804D9210 and starts it as a stream, special id 0x80000007, or normal BGM; 21 game callers |
| `801887CC` | `Sound_PendingBgmCallback` | deferred callback stored in lbl_803F019C+0x18: starts the pending id lbl_804D91D4 once the main BGM handle is free, else ramps its volume |
| `80188898` | `Sound_SetBgmTrackMix` | for BGM ids 0x8000002B/2E/31/52 ramps the sequence +0x4 value (fn_801981C0) and sets each of 16 track volumes to 0 or 1 from a per-variant table at lbl_8038EC08 |
| `80188D0C` | `Sound_StopAllBgm` | calls Sound_StopBgmById(-1), Sound_StopStreamBgm and clears the requested-id lbl_804D9210; called on scene exits |
| `80188D54` | `Sound_IsBgmIdActive` | returns 1 when the BGM handle lbl_804D91A4 or lbl_804D91A8 holds a sound with the given id (+8) |
| `80188D9C` | `Sound_StopBgmById` | stops the BGM handles holding an id (or all for -1), choosing lbl_804D91A4 or lbl_804D91A8 from the sound table flags |
| `80188EBC` | `Sound_StartSubBgm` | starts a sequence id (bit 31 set) into the second BGM handle lbl_804D91A8 |
| `80188F00` | `Sound_StopSubBgm` | stops the sound in the second BGM handle lbl_804D91A8 with AudioSound_Stop |
| `80188F34` | `Sound_StartStreamBgm` | starts a stream id into handle lbl_804D91AC with Sound_StartId and stops the sequence BGM with fn_80188D9C(-1) |
| `80188F7C` | `Sound_StopStreamBgm` | stops the sound in handle lbl_804D91AC with AudioSound_Stop |
| `8018A5A4` | `Sound_FadeOutCategory1` | sets byte 1 of the category table +0x44 and ramps category 1 volume to 0.0 over 60 steps |
| `8018A628` | `Sound_StopById` | calls AudioSys_StopSoundsById on the global sound system lbl_804D7828 |
| `8018A650` | `Sound_StopByOwner` | calls AudioSys_StopSoundsByOwner on the global sound system; callers are effect emitters and enemy code |
| `8018A70C` | `Sound_SetOutputMode` | passes its argument to AudioSys_SetOutputMode for the global sound system; callers include DataSelect_Run |
| `8018A734` | `Sound_StopAllCategoriesExcept3` | calls AudioSys_StopCategory for every effect category below the count lbl_804D78AC except 3; caller SceneMainGame_Exit |
| `8018C920` | `Sound_StartMovieStream` | stops the main BGM with fade 5 and calls AudioFileStream_Start; caller SceneMovie_Init |
| `8018C988` | `Sound_UpdateMovieStream` | calls AudioFileStream_Update and keeps the result in lbl_804D9260; caller Movie_ThreadMain |
| `8018C9D8` | `Sound_StopMovieStream` | calls AudioFileStream_Stop; caller Movie_Exit |
| `8018D6E8` | `AudioSys_SetListener` | stores three words into the 12-byte record idx at +0xC of the sound system |
| `8018D700` | `AudioSys_GetListenerPos` | returns word +0 of 12-byte record idx at +0xC; Sound_PlaySeAtActorOrDefault uses record 0 when no actor is given |
| `8018D8FC` | `AudioSys_GetCategoryList` | returns the head of the playing-sound list of an effect category (table +0x1E8, entry*0xC + 4) |
| `8018D998` | `AudioSys_RampCategoryVolume` | ramps volume slot 7 (AudioSeSound_RampVolume) of every playing sound in an effect category list |
| `8018E770` | `AudioSys_SetupCore` | allocates the 0x274-byte core, sets mix levels from lbl_804D78E8/EC, the data heap, init data, "Seqs/JaiArcS.hed" archive, starts sound 0x80000800 and loads banks |
| `8018EDE0` | `AudioSys_LoadBanks` | sets the "Banks/" directory with AudioBank_SetDirectory and registers wave systems (AudioWaveSys_Register) and banks (AudioBank_RegisterFromHeader) from the tables at +0x80/+0x7C or from files read with AudioSys_LoadFileToHeap |
| `8018EFE8` | `AudioSys_LoadDeferredWaveGroups` | calls AudioSys_LoadPendingWaveGroups when bit 0x20 of +0x48 is set |
| `8018F018` | `AudioSys_LoadPendingWaveGroups` | for each 12-byte wave-group entry at +0x80 whose +8 is zero calls AudioWaveSys_LoadGroupById and AudioSys_QueueLoadMarker, then sets bit 0x80 of +0x48 |
| `8018F0C8` | `AudioSys_QueueLoadMarker` | sets +0x60 to -1 and queues AudioSys_OnLoadMarker on the audio DVD loader with the id (group<<16 \| n) |
| `8018F108` | `AudioSys_OnLoadMarker` | DVD loader callback that stores its id in +0x60 of the sound system lbl_804D9270 |
| `8018F61C` | `AudioSys_StartSound` | looks up the sound id with AudioSoundTable_FindEntry and starts it with fn_8018F704 when an entry exists; called by Sound_StartId |
| `8018F8D4` | `AudioSys_StopSound` | stops the sound in a handle slot by id class (sequence: stops the root track or fades its volume ramp; effect: volume ramp to 0 or release; stream: marks the stream manager) and clears the handle |
| `8018FB0C` | `AudioSoundId_GetCategory` | returns bits 12-19 of a sound id (the effect category used by AudioSoundTable_FindEntry) |
| `8018FB14` | `AudioSys_StopCategory` | walks the playing-sound list of one effect category (table +0x1E8, 12-byte entries, link +0x2C) and stops each with AudioSys_StopSound |
| `8018FB88` | `AudioSys_StopSoundsById` | stops every playing sound whose id (+8) matches, searching the category list for effects, list +0x214 for sequences or +0x220 for streams |
| `8018FCD0` | `AudioSys_StopSoundsByIdAndOwner` | like AudioSys_StopSoundsById but also requires the sound's +0x1C word to match the second argument; used by Sound_StopSe when an owner is given |
| `8018FE48` | `AudioSys_StopSoundsByOwner` | stops every effect whose +0x1C word matches the argument, except flag-0x8000 sounds which are detached onto a record from the free list (fn_801902F0) |
| `80190894` | `AudioSys_GetSoundEntry` | calls AudioSoundTable_FindEntry for an id and returns the entry pointer it stored |
| `801908D0` | `AudioSoundEntry_GetFlags` | returns word +0 of a sound table entry (tested bit by bit by the game BGM code) |
| `80190AC4` | `AudioSys_InitDataHeap` | allocates lbl_804D78A4 bytes for the bump heap at +0x9C and, when lbl_804D78A8 is non-zero, initialises the heap header at +0xA0 over an AudioAram_Alloc block of that size |
| `80190B48` | `AudioSys_HeapAlloc` | allocates from the bump heap at +0x9C with AudioHeap_Alloc |
| `80190B6C` | `AudioSys_LoadFileToHeap` | gets a file size with AudioDvd_GetFileSizeRaw, allocates it from the bump heap and reads it with AudioDvd_ReadFileSync |
| `80190D38` | `AudioSys_SetDataHeapSize` | stores lbl_804D78A4, the size AudioSys_InitDataHeap allocates (AudioSys_Init passes 0xA6000) |
| `80190D40` | `AudioSys_SetAramBlockSize` | stores lbl_804D78A8, the ARAM size AudioSys_InitDataHeap allocates when non-zero |
| `80190D48` | `AudioSys_SetCategoryCount` | stores lbl_804D78AC, the loop bound of the effect category loops (AudioSys_StopSoundsByOwner, Sound_StopAllCategoriesExcept3); AudioSys_Init passes 5 |
| `80190D78` | `AudioSys_SetOutputScaleConfig` | stores float lbl_804D78E8, passed by AudioSys_SetupCore as the first argument of AudioMix_SetLevels |
| `80190D80` | `AudioSys_SetCmd82LevelConfig` | stores float lbl_804D78EC, passed by AudioSys_SetupCore as the second argument of AudioMix_SetLevels |
| `80190DA8` | `AudioSys_SetDeferWaveLoad` | sets bit 0x20 of byte +0x48, which makes the archive setup skip fn_80192274 and lets AudioSys_LoadDeferredWaveGroups run later |
| `80190DB8` | `AudioSys_SetOutputMode` | stores the mode at +0x41 and calls AudioCh_SetOutputMode (0 for mode 0, else 1) and fn_80194804 (1 for mode 0, else 0) |
| `80193B20` | `AudioSys_OpenStreamSound` | builds a "Stream/" path for a stream sound with strcpy/strcat, calls StereoStream_Open and stores the stream state with fn_801947E0 |
| `80193FEC` | `AudioStream_StartDspBlock` | sets up a DSP channel block (AudioDspBlk_SetVolume, InitMixEntry, SetMixEntryBus, Start, Flush); callers are the stereo stream and the file stream |
| `80194698` | `StereoStream_OnReadDone` | DVDReadAsyncPrio callback that sets lbl_804D92A0 to 2 |
| `801946A4` | `StereoStream_ReadAsync` | issues DVDReadAsyncPrio for the next block of the stream into StereoStream_Work with StereoStream_OnReadDone |
| `801947A4` | `StereoStream_RequestStop` | sets the stop flags lbl_804D92A8 and lbl_804D92A9; called from the stream branch of AudioSys_StopSound |
| `8019480C` | `StereoStream_Open` | DVDOpen and DVDReadPrio of the 0x20-byte header, resets the stream state, pauses the audio DVD loader, starts the first read and registers the frame callback with AudioFrameCb_RegisterEarly |
| `80194A80` | `StereoStream_FrameCallback` | per-frame stream callback (registered by StereoStream_Open): handles DVD drive status, buffers and DSP channel blocks, frees the DSP channel and resumes the DVD loader on stop |
| `80195C60` | `AudioRamp_Step` | advances a ramp one step (current -= step, count--) and snaps to the target when the count runs out |
| `80195E7C` | `AudioSys_ReleaseSeqSlot` | sets word +0x10 of entry idx (stride 0x14) in table +0x1EC to -1, ignoring index 0xFF |
| `80195F3C` | `AudioSys_SetSeqSlotByte` | stores a byte at entry idx (stride 0x14) of table +0x1EC |
| `80195F50` | `AudioSoundTable_FindEntry` | selects the effect, sequence (0x80000000) or stream (0xC0000000) table for a sound id and returns its 16-byte entry, or the default entry lbl_8038F1EC |
| `80196D8C` | `AudioSeqSlot_SetParamF` | stores a float at +4+param*4 of entry idx (stride 0x48) in the table at +0x48; the update writes volume as param 2 and pitch as param 3; read by the track parameter callback fn_80197190 |
| `80196DA8` | `AudioSeqSlot_SetParamW` | stores a word at +4+param*4 of entry idx (stride 0x48) in the table at +0x48 |
| `80197190` | `AudioSeqSlot_ApplyParams` | callback that pushes the dirty slot values to the track with AudioSeqTrack_SetExtParam (1 volume, 2 pitch, 4, 8, 0x10, 0x40) and raises interrupt 5 |
| `801972E4` | `AudioSys_SetupAuxBuses` | calls AudioDspAux_Setup for each of the four aux entries defined at +0x188 of the sound core |
| `8019738C` | `AudioPcmBuf_MixCallback` | DAC mix callback that returns successive 4*n byte pieces of the buffer and uninstalls itself at the end or when aborted |
| `80197400` | `AudioPcmBuf_Start` | stores a buffer, length and position 0, sets the playing flag lbl_804D92ED and installs AudioPcmBuf_MixCallback with AudioDac_SetMixCallback |
| `80197448` | `AudioPcmBuf_IsPlaying` | returns 1 while lbl_804D92ED is non-zero |
| `80197C30` | `AudioRamp_SetTarget` | stores a target value and step count in a 0x10-byte ramp (+0 target, +4 current, +8 step, +0xC count) and returns 1 when a ramp was started |
| `80197F2C` | `AudioSound_ClearHandleRef` | zeroes the handle slot that the sound's +0x30 points to and clears +0x30 |
| `80197F80` | `AudioSound_Stop` | when the sound pointer is non-null passes its system (+0x34) and a fade time to AudioSys_StopSound |
| `80197FC0` | `AudioSound_RampVolume` | dispatches on the sound id class to AudioSeqSound_RampVolume, AudioSeSound_RampVolume or AudioStreamSound_RampVolume |
| `801980C0` | `AudioSound_RampPitch` | dispatches on the sound id class to AudioSeqSound_RampPitch, AudioSeSound_RampPitch or AudioStreamSound_RampPitch |
| `80198218` | `AudioSound_RampPort` | dispatches sequence sounds to AudioSeqSound_RampPort and effects to fn_80199DAC |
| `80198774` | `AudioSeqSound_RampVolume` | ramps one of 20 sequence volume slots (+0x114 + idx*0x10, dirty mask +0x1760); their product is sent as the track volume parameter |
| `8019895C` | `AudioSeqSound_RampPitch` | ramps one of the sequence slots at +0x394 (dirty mask +0x1768) whose product the update writes to the track pitch parameter |
| `80198BF4` | `AudioSeqSound_RampPort` | ramps a port value (+0x14 + port*0x10, dirty mask +0x175C), seeding it from AudioSeq_ReadPortByPath; the update writes it back with AudioSeq_WritePortByPath |
| `80198D4C` | `AudioSeqSound_RampTrackVolume` | ramps the per-track slot at +0x754 + track*0x10 (dirty mask +0x1774) that the update sends as that track's volume parameter |
| `80198E4C` | `AudioSeqSound_SetTrackMute` | sets the pending mute bit 0x40 and dirty bit 0x20 of the per-track byte +0x17B0, which the update applies with AudioSeqTrack_SetMute |
| `801991B4` | `AudioSeqSound_RampTrackPitch` | ramps the per-track slot at +0xB54 + track*0x10 (dirty mask +0x177C) sent as that track's pitch parameter |
| `80199610` | `AudioSeSound_RampVolume` | ramps effect slot +0x124 + idx*0x10 with optional random spread (AudioRand_NextPositive); effect branch of AudioSound_RampVolume |
| `80199C30` | `AudioSeSound_RampPitch` | ramps effect slot +0x224 + idx*0x10 with optional random spread; effect branch of AudioSound_RampPitch |
| `8019A784` | `AudioStreamSound_RampVolume` | ramps stream slot +0x10 + idx*0x10 with the same 0x40000 dirty bit as the sequence volume; stream branch of AudioSound_RampVolume |
| `8019A878` | `AudioStreamSound_RampPitch` | ramps stream slot +0x150 + idx*0x10 with the 0x100000 dirty bit; stream branch of AudioSound_RampPitch |
| `8019AF3C` | `AudioSeqSound_GetVolume` | returns the current value of volume slot idx (+0x118) while the sound state is 4 or 5, else a default constant |
| `8019AF90` | `AudioSeqSound_ReadPort` | reads a port of the sequence's root track with AudioSeq_ReadPortByPath and returns the halfword |
| `8019B1AC` | `AudioSeqSound_ReadTrackPort` | builds a port path with AudioSound_MakePortPath and reads it with AudioSeq_ReadPortByPath once the sound state is at least 4 |
| `8019B340` | `AudioStreamSound_GetVolume` | returns the current value of stream volume slot idx (+0x14) while the state is 4 or 5, else a default constant |
| `8019B3D0` | `AudioSound_GetSeqData` | returns +0x38 of a sound; callers use it as the sequence data block (+0x114 ramps, +0x17D0, root track at +0) |
| `8019B3D8` | `AudioSound_GetSeData` | returns +0x38 of a sound; callers are the effect ramp functions (+0x124 slots) |
| `8019B3E0` | `AudioSound_GetStreamData` | returns +0x38 of a sound; callers are the stream functions (+0x10 ramps, +0x290) |
| `8019B3E8` | `AudioSound_MakePortPath` | builds the track/port path word (0x10000000 or 0x20000000 forms, chosen by flag 0x800 at +8) used by the port read/write functions |
| `8019BE00` | `AudioProf_BeginStub` | empty function called with a section id and label string (e.g. "MONO-MIX", "DSPMIX") before mixing work |
| `8019BE20` | `AudioProf_EndStub` | empty function called with a section id after the work bracketed by AudioProf_BeginStub |
| `8019BE40` | `AudioSys_InitHeap` | creates the audio system heap at lbl_80431344 and sets flag lbl_804D9314 |
| `8019BEA0` | `AudioSys_Alloc` | allocates from the audio heap with interrupts disabled, or from the OS heap when the audio heap flag is clear |
| `8019BF20` | `AudioDac_InitBuffers` | allocates and clears three output buffers, then calls AIInit and AIInitDMA |
| `8019BFE0` | `AudioMix_Mono` | DAC mix mode labelled "MONO-MIX"; adds each source sample with saturation to both output channels |
| `8019C2A0` | `AudioMix_Stereo` | DAC mix mode that adds 2n interleaved source samples to the output with saturation (one sample per output sample) |
| `8019C340` | `AudioDac_SetMixCallback` | stores a callback and mode in lbl_804D932C/lbl_804D9330, which AudioDac_MixNextBuffer reads at 8019C3D4 |
| `8019C5C0` | `AudioCh_SetOutputMode` | stores lbl_804D791C, which AudioCh_CalcMix reads to choose its pan formula; called from the options code (fn_80190DB8) |
| `8019C5E0` | `AudioMix_SetLevels` | calls AudioCh_SetOutputScale and AudioDsp_SetCmd82Level with its argument |
| `8019C620` | `AudioMix_Interleave` | interleaves two halfword arrays into one stereo array |
| `8019C660` | `AudioMem_Copy16` | copies n halfwords |
| `8019C6A0` | `AudioMem_Copy` | copies n bytes |
| `8019C7A0` | `AudioMem_Zero16` | zeroes n/16 16-byte blocks with word stores |
| `8019C7E0` | `AudioMem_Zero` | zero-fills a buffer: DCZeroRange when 32-byte aligned, AudioMem_Zero16 when 16-byte aligned, else byte/word loops |
| `8019C8C0` | `AudioAram_SetSize` | stores the size lbl_804D935C that AudioAram_Init uses instead of the 0x400000 default |
| `8019C8E0` | `AudioAram_Alloc` | bump-allocates from the heap lbl_804CFCFC that AudioAram_Init sets from ARGetBaseAddress |
| `8019C920` | `AudioAram_AllocRemaining` | allocates all remaining space of heap lbl_804CFCFC |
| `8019C980` | `AudioAram_Init` | sets up heap lbl_804CFCFC from ARGetBaseAddress with size lbl_804D935C or 0x400000 |
| `8019CA40` | `AudioDsp_SetSubframeCount` | stores lbl_804D9364, which AudioThread_Main decrements per sub-frame |
| `8019CA60` | `AudioDsp_GetSubframeCount` | returns lbl_804D9364 |
| `8019D520` | `AudioDsp_RunFrameFromDac` | calls the frame runner with argument 2; caller AudioDac_MixNextBuffer |
| `8019D560` | `AudioDsp_RunFrameFromThread` | calls the frame runner with argument 1 from the audio thread |
| `8019D5A0` | `AudioMixRing_Ctrl` | mode 0 initialises, mode 1 advances, mode 2 reads the index of a 3-entry buffer ring at lbl_80434DA0 |
| `8019D7A0` | `AudioMixRing_Advance` | calls AudioMixRing_Ctrl(1); AudioThread_Main calls it for message 2 |
| `8019D7E0` | `AudioFrameCb_Clear` | zeroes the 16 entries of the frame callback table lbl_80434DB0 |
| `8019D820` | `AudioFrameCb_Find` | returns the index of a free (or matching) slot in the frame callback table lbl_80434DB0 |
| `8019D880` | `AudioFrameCb_RegisterEarly` | stores a callback in lbl_80434DB0 with flag byte 1, which AudioFrameCb_RunEarly runs before AudioDspCh_UpdateAll |
| `8019D8E0` | `AudioFrameCb_Register` | stores a callback in lbl_80434DB0 with flag byte 0, which AudioFrameCb_RunLate runs after the channel update |
| `8019D9A0` | `AudioFrameCb_RunLate` | calls the flag-0 entries of lbl_80434DB0 from AudioDsp_SfrUpdate and drops entries whose callback returns -1 |
| `8019DA20` | `AudioFrameCb_RunEarly` | calls the flag-1 entries of lbl_80434DB0 from AudioDsp_SfrUpdate before AudioDspCh_UpdateAll, dropping entries that return -1 |
| `8019DD80` | `AudioDvdCmd_ReportError` | writes -1 to the command's +0x50 result pointer and calls its +0x54 callback with -1 |
| `8019DDE0` | `AudioDvdCmd_ReportDone` | writes the result to the command's +0x50 pointer and calls its +0x54 callback |
| `8019E400` | `AudioDvd_LoadToRamSync` | calls AudioDvd_LoadToRamAsync and spins until the completion word changes; returns 0 on -1 |
| `8019E660` | `AudioHeap_Alloc` | 32-byte aligned bump allocation from a heap set up by AudioHeap_Init |
| `8019E6E0` | `AudioHeap_Init` | sets base, size and current pointer of a bump heap |
| `8019ECA0` | `AudioDsp_SetCmd82Level` | scales a float into halfword lbl_804D7910, which AudioDsp_SendCmd82 reads at 8019ECF4 |
| `8019EE20` | `DspCardUnlock_SetParams` | stores three arguments in lbl_804D93EC/lbl_804D93E8/lbl_804D93F0 |
| `8019EE40` | `DspCardUnlock_ScrambleRight` | steps an LFSR-style bit scramble to the right n times |
| `8019EE80` | `DspCardUnlock_ScrambleLeft` | steps an LFSR-style bit scramble to the left n times |
| `8019EEC0` | `DspCardUnlock_PermuteBits` | rearranges the bits of a word in a fixed pattern |
| `8019F0C0` | `DspCardUnlock_RandomKey` | seeds rand with OSGetTick and returns 0x7FEC8000\|rand() aligned to 0x1000 |
| `8019F120` | `DspCardUnlock_RandomCount` | returns a rand-based value in 4..32 |
| `8019F660` | `AudioCh_SetOutputScale` | scales a float into halfword lbl_804D7918, which AudioCh_CalcMix reads at 801A03B4 |
| `8019F6A0` | `AudioChList_Count` | counts the nodes of a channel list by following the +0x24 next links from the head word; used on the four lists of a channel manager |
| `8019F6C0` | `AudioChMgr_CountGlobalLists` | calls AudioChList_Count on lists +0x8/+0xC/+0x10/+0x14 of the global channel manager lbl_8043D260 and discards the results (only caller fn_801AA460) |
| `8019F720` | `AudioChList_Remove` | unlinks a channel from the list it records at +0x8 (head or via +0x24 links), clears +0x8 and returns its index or -1 if absent |
| `8019F7A0` | `AudioChList_PopFront` | removes and returns the head channel of a list (next link +0x24), clearing its +0x8 owner-list pointer |
| `8019F7E0` | `AudioChList_PushBack` | appends a channel at the tail of a list (walks +0x24 links), storing the list in the channel's +0x8 |
| `8019F840` | `AudioChList_PushFront` | inserts a channel at the head of a list: ch+0x8 = list, ch+0x24 = old head |
| `8019F860` | `AudioChMgr_AllocFromGlobal` | moves up to n channels from the global free list (lbl_8043D260+8) into this manager's free list, sets their owner (+4), re-initialises them (fn_8019FCC0) and adjusts both counts (+0) |
| `8019F900` | `AudioChMgr_ReturnToGlobal` | puts a channel back on the global free list, decrements its old owner's count, increments the global count and sets the owner to the global manager |
| `8019F960` | `AudioChMgr_ReleaseAllToGlobal` | empties all four lists of a manager into the global free list (calling fn_801A0DA0 on channels of list +0x14) and moves its count to the global manager |
| `8019FA60` | `AudioChMgr_MoveAll` | moves every channel of the four lists of one manager into the matching lists of another and transfers the count (used by fn_801A9C20 to hand a closing track's channels to its parent) |
| `8019FB40` | `AudioCh_SumMixTerms` | sums three terms selected by a 3-byte row of lbl_80390B20 (type 1 adds a[i], type 2 adds a[i]*b[i]); only caller AudioCh_CalcMix |
| `8019FBC0` | `AudioChMgr_Init` | clears the four lists and count and writes the manager's default channel parameters (floats +0x18..+0x28, 0x7FFF unity first taps at +0x2C/+0x3C, mix bytes +0x60..+0x64) |
| `8019FCC0` | `AudioCh_Init` | resets a channel's state and copies the per-channel defaults (+0x108.., +0x120, +0x124, +0xB8..) from its owner manager (+4) or built-in values, and bumps the 16-bit id at +0x126 (never 0) |
| `8019FE00` | `AudioCh_InitDetached` | clears the list links (+0x20/+0x24) and owner (+4) then AudioCh_Init; used for the 256 pool channels |
| `8019FE40` | `AudioChMgr_InitGlobalPool` | AudioChMgr_Init on the global manager lbl_8043D260, then puts 256 0x140-byte channels from lbl_8043D2E0 on its free list (count 0x100); called from fn_801A1D20 at audio thread start |
| `8019FEC0` | `AudioCh_WriteDspStartParams` | writes a channel's parameters into its DSP block (fn_801A1740, six fn_801A1760 entries, volume +0xF8 via fn_801A1700, the 4/8-tap coefficient sets and flag byte, pause byte +2) |
| `8019FFA0` | `AudioCh_WriteDspParams` | same as AudioCh_WriteDspStartParams but uses the update setter fn_801A17A0 for the six entries and also writes +0x4C via fn_801A1A60 |
| `801A0080` | `AudioCh_WriteDspParamsAndFlush` | AudioCh_WriteDspParams then flushes the channel's DSP block (fn_801A1BE0) |
| `801A00C0` | `AudioCh_CalcMix` | recomputes the channel's output: volume halfword +0xF8 from the products of +0xB4/+0xF0/+0x104 and the six per-output values +0x114 using the table lbl_80390B20 (fn_8019FB40) and AudioMath_SinLookup |
| `801A0420` | `AudioCh_ApplyOscOutput` | applies an oscillator result to the channel by target type: 0 multiplies +0xF0, 1 multiplies +0xEC, 2/3/4 store +0xCC/+0xD8/+0xE4; called after fn_801A3200 |
| `801A04A0` | `AudioCh_DspCallback` | callback installed in the DSP channel handle by fn_801A08A0: on update steps the four oscillators (fn_801A3200), recalculates the mix, runs the user callbacks +0x2C/+0x28 with countdown +0x34, and handles the stop (2) and steal (3/4) modes |
| `801A07E0` | `AudioCh_FreeDspChannel` | stops the channel's DSP block (fn_801A1960, flush), frees its DSP handle (fn_801A0FC0) and clears +0x20 |
| `801A0860` | `AudioCh_HasSource` | returns 1 if the channel has a wave-info pointer (+0x10) or a non-zero source type (+0xC) |
| `801A08A0` | `AudioCh_StartDsp` | installs AudioCh_DspCallback in the DSP handle, sets up the source in the DSP block (fn_801A1860 for type 0, fn_801A1800 for type 2), the six mix entries, calculates and writes the mix and starts the block (fn_801A19E0) |
| `801A0A00` | `AudioCh_RefreshDsp` | AudioCh_CalcMix, AudioCh_WriteDspStartParams and a block flush for a channel that already has a DSP handle |
| `801A0A80` | `AudioCh_QueueStart` | when fewer than 32 starts are pending and a DSP channel can be freed for its priority (fn_801A1320), puts the channel in the 32-entry pending ring lbl_804512E0 |
| `801A0B40` | `AudioCh_CancelQueued` | clears a channel's entry in the pending-start ring lbl_804512E0; returns 1 if found |
| `801A0BC0` | `AudioCh_ProcessQueue` | takes channels from the pending ring, allocates a DSP handle (fn_801A0EA0), starts them (AudioCh_StartDsp) and moves them to their manager's list +0xC; with argument 1 only one |
| `801A0CC0` | `AudioCh_UpdateQueue` | AudioCh_ProcessQueue(0), then counts down the timer +0x30 of channels still pending and calls their +0x28 callback with mode 6 on expiry |
| `801A0DA0` | `AudioCh_ClearQueued` | clears every pending-ring entry equal to the channel (no result); used when channels return to the global pool |
| `801A0E00` | `AudioCh_StopDsp` | calls fn_801A12A0 on the channel's DSP handle +0x20 if it has one |
| `801A0E40` | `AudioDspCh_InitHandles` | initialises the 64 16-byte DSP channel handles at lbl_804513E0 (index byte +0, everything else zero) |
| `801A0EA0` | `AudioDspCh_Alloc` | allocates a free DSP channel handle for an owner (state +1 = 1) or, with a non-zero mode, an adjacent even/odd pair (states 2/3); resets the DSP block(s) with fn_801A1980 |
| `801A0FC0` | `AudioDspCh_Free` | frees a DSP channel handle if the owner matches (-1 null, -2 wrong owner), also freeing the paired handle of a 2/3 pair |
| `801A10A0` | `AudioDspCh_FindVictim` | scans the 64 handles for a free one, else the lowest-priority (+3) active one with the oldest counter +0x10C in its DSP block |
| `801A11C0` | `AudioDspCh_FindActiveVictim` | like AudioDspCh_FindVictim but only among handles in use |
| `801A12A0` | `AudioDspCh_ForceStop` | if the handle's DSP block is running, sets its +0x10A flag, marks the handle state 4 and flushes the block |
| `801A1320` | `AudioDspCh_StealForPriority` | finds a victim with AudioDspCh_FindVictim; if its priority is not higher than the argument, calls its callback with mode 3 and stops it |
| `801A13C0` | `AudioDspCh_StealActiveForPriority` | same as AudioDspCh_StealForPriority but with AudioDspCh_FindActiveVictim; used by fn_801A1460 when the frame time is too high |
| `801A1460` | `AudioDspCh_UpdateAll` | per sound-frame update from AudioDsp_SfrUpdate: measures the frame time with OSGetTime, steals a channel when overloaded, runs each handle's callback (end 2, counter 4, countdown 0), processes the start queue and PPCSync |
| `801A16C0` | `AudioDspBlk_Get` | returns DSP channel block n (AudioDsp_ChannelBlocks + n*0x180) |
| `801A16E0` | `AudioDspAux_Get` | returns entry n of the 0x20-byte block array lbl_80457820 (four entries flushed and sent to the DSP with the channel blocks) |
| `801A1700` | `AudioDspBlk_SetVolume` | stores a halfword clamped to 0x7FFF at block+0x4; the value is the channel volume +0xF8 computed by AudioCh_CalcMix |
| `801A1760` | `AudioDspBlk_InitMixEntry` | sets mix entry n (block+0x10+n*8): +2 and +4 to the value, +6 to the byte duplicated in both halves |
| `801A17A0` | `AudioDspBlk_UpdateMixEntry` | sets mix entry n target (+2) and the high byte of +6, skipped once the block's +0x10A stop flag is set |
| `801A1800` | `AudioDspBlk_SetRawSource` | source set-up for channel source type 2: +0x118 = 0, +0x64 = 0x10, +0x100 = argument |
| `801A1840` | `AudioDspBlk_SetPaused` | stores a byte at block+0xC; the value is the channel byte +2 which fn_801AA720 sets from the track pause/unpause code |
| `801A1860` | `AudioDspBlk_SetWaveSource` | fills the source part of a DSP block from a wave-info record: format byte mapped through lbl_804D7920/lbl_804D7928, loop flag and the +0x10/+0x14/+0x18/+0x1C/+0x20 words, the argument at +0x118, and clears 16 halfwords at +0xB0 |
| `801A1920` | `AudioDspBlk_SetMixEntryBus` | stores a halfword from the table lbl_80390BC0 (indexed by the argument) at mix entry n +0x0 |
| `801A1960` | `AudioDspBlk_ClearActive` | clears the active halfword +0 of a DSP block |
| `801A1980` | `AudioDspBlk_Reset` | clears +0xC, +0x2, +0x10A and +0 of a DSP block and flushes it |
| `801A19E0` | `AudioDspBlk_Start` | clears the counters/history of a DSP block (+0x10C, +0x68, +0x78.., +0x80..) and sets the active halfword +0 to 1 |
| `801A1A80` | `AudioDsp_CopyHalfwords` | copies n signed halfwords |
| `801A1AC0` | `AudioDspBlk_SetCoefs4` | copies four halfwords into block+0x148 (from manager +0x3C, whose default set is 0x7FFF,0,0,0) |
| `801A1B00` | `AudioDspBlk_SetCoefs8` | copies eight halfwords into block+0x120 (from manager +0x2C, default 0x7FFF followed by zeros) |
| `801A1B40` | `AudioDspBlk_SetFilterMode` | stores (flag 0x20) + (low 5 bits clamped to 0x14 or 0x18) at block+0x108; the same flag byte selects whether the 4/8-coefficient sets are written |
| `801A1BA0` | `AudioDspBlk_FlushAll` | DCFlushRange of all 64 DSP channel blocks (0x6000) and the 0x80-byte aux array lbl_80457820 |
| `801A1BE0` | `AudioDspBlk_Flush` | DCFlushRangeNoSync of one 0x180-byte DSP channel block |
| `801A1C20` | `AudioDspBlk_InvalidateAll` | DCInvalidateRange of all 64 DSP channel blocks; called by AudioDsp_SfrUpdate |
| `801A1C60` | `AudioDspBlk_ClearAll` | zeroes all 64 DSP channel blocks with AudioMem_Zero |
| `801A1CC0` | `AudioDsp_SendChannelTable` | AudioDsp_SendCmd81 with the channel block array (count 0x40), AudioDsp_FilterWaveTable, lbl_80390BE0 and the aux array lbl_80457820 |
| `801A1D20` | `AudioDsp_InitChannels` | called by AudioThread_Main: clears the four aux blocks (fn_801A1D80), zeroes the channel blocks, sends the table to the DSP, inits the DSP handles and the global channel pool, flushes |
| `801A1D80` | `AudioDspAux_Setup` | with interrupts off fills aux block n from a parameter record (halfwords through the table lbl_80391220, 8 coefficients) and attaches a cleared, flushed buffer of count*0xA0 bytes |
| `801A1EC0` | `AudioBank_RelocPtr` | turns an offset field into a pointer by adding the base when it is non-zero and below the base |
| `801A1F00` | `AudioBank_Relocate` | checks the "BANK" tag at +0x20 and converts the instrument, percussion and oscillator offsets into pointers with AudioBank_RelocPtr |
| `801A2180` | `AudioBank_Register` | records the file bank id mapping (fn_801A2DE0) and stores the parsed "BANK" data (fn_801A1F00) at AudioBank_Table[n]; returns 1 on success |
| `801A2200` | `AudioBank_RegisterFromHeader` | AudioBank_Register using the id word +8 of the data |
| `801A2240` | `AudioBank_ClearTable` | zeroes the 256 AudioBank_Table entries |
| `801A2280` | `AudioBank_Get` | returns AudioBank_Table[n] (0 for n >= 256) |
| `801A22C0` | `AudioWaveSys_RelocPtr` | same relocation as AudioBank_RelocPtr (clears a zero field first); used by the wave-system parser fn_801A2300 |
| `801A2300` | `AudioWaveSys_Parse` | walks the WINF and WBCT chunks of a wave-system image and relocates their offsets with AudioWaveSys_RelocPtr |
| `801A25A0` | `AudioWaveSys_Register` | records the wave-system id mapping (fn_801A2D80), parses the data (fn_801A2300) into AudioWaveSys_Table[n] and keeps the word +0x10 in lbl_80457CA0[n] |
| `801A2640` | `AudioWaveSys_ClearTable` | zeroes the 256 AudioWaveSys_Table entries |
| `801A2680` | `AudioWaveSys_GetForWave` | maps the wave id's upper halfword through the id table (fn_801A2D40), or uses the bank's own wave system for 0xFFFF, and returns the AudioWaveSys_Table entry |
| `801A2700` | `AudioWaveSys_LoadGroupById` | if group n exists in wave system slot s, loads it (fn_801A29A0) with the slot's word from lbl_80457CA0 |
| `801A2780` | `AudioWaveSys_AssignGroupWaves` | points each wave of a group at its archive entry (+0x34) and, when the archive is resident, registers its memory range (fn_801A47E0) |
| `801A2820` | `AudioWaveSys_LinkSharedWaves` | for waves of a group that are not loaded, finds the same wave id in another loaded group and shares its archive entry/memory link |
| `801A29A0` | `AudioWaveSys_LoadGroup` | loads a wave group: loads the group archive through the load hook unless resident, assigns its waves, links waves shared with other groups and recursively loads the groups it depends on (+0x18 list) |
| `801A2B40` | `AudioWaveSys_FindWaveInList` | returns the wave entry whose low 16-bit id matches, from a group's wave list |
| `801A2BA0` | `AudioWaveSys_FindLoadedWave` | searches a group's two wave lists and its dependent groups recursively for a wave with a resident archive entry |
| `801A2CC0` | `AudioWaveSys_GetLoadedWave` | AudioWaveSys_FindLoadedWave from the wave system's current group; returns 0 unless the wave's archive is resident |
| `801A2D40` | `AudioWaveSys_MapId` | returns the 16-bit entry n of the wave-system id map lbl_804584A0 |
| `801A2D60` | `AudioBank_MapId` | returns the 16-bit entry n of the bank id map lbl_804586A0; the note-on path maps the bank number from register 6 with it |
| `801A2D80` | `AudioWaveSys_SetIdMapping` | stores a slot in the wave-system id map lbl_804584A0[id] if that entry is still -1 |
| `801A2DE0` | `AudioBank_SetIdMapping` | stores a slot in the bank id map lbl_804586A0[id] if that entry is still -1 |
| `801A2E40` | `AudioBank_ResetIdMaps` | fills both 256-entry id maps (lbl_804584A0, lbl_804586A0) with -1 |
| `801A2E80` | `AudioBankData_GetInst` | returns word +4+n*4 of a bank (0 for a null bank); used for instruments |
| `801A2EC0` | `AudioBankData_GetPerc` | same code as AudioBankData_GetInst; used for percussion programs |
| `801A2F00` | `AudioInst_FindKeyRegion` | returns the index of the first key region (+0x2C list, count +0x28) whose top key byte >= the key, or -1 |
| `801A2F60` | `AudioInst_FindVelRegion` | finds the key region (AudioInst_FindKeyRegion) then the first velocity entry (+8 list) whose top byte >= the velocity |
| `801A3000` | `AudioPerc_FindVelRegion` | percussion key entry +0x88+key*4, then the first velocity entry (+0x14 list, count +0x10) whose top byte >= the velocity |
| `801A3080` | `AudioInst_CalcSenseValue` | key/velocity curve: interpolates between the floats +4 and +8 of an effect record around its centre byte +2 (0 or 0x7F = linear over the whole range) |
| `801A31A0` | `AudioInst_CalcRandomValue` | AudioRand_NextFloat scaled by the record's +8 and offset by +4 (1.0 constant for a null record) |
| `801A3200` | `AudioOsc_Step` | steps an oscillator state record (+0 state 0-8, +2 index, +4 timer, +8 value, +0xC/+0x10) through the oscillator's 3-halfword tables (+8 normal, +0xC release, lbl_80391238 for the fast release) and returns value*scale(+0x10)+offset(+0x14) |
| `801A3AC0` | `AudioWaveSys_LoadArchiveViaHook` | calls the load hook lbl_804D7938 (initialised to AudioBank_LoadWaveBank) with zero offset and size for a whole wave archive |
| `801A3B00` | `AudioWaveSys_LoadPartViaHook` | calls the load hook lbl_804D7938 (AudioBank_LoadWaveBank) with an offset and size for part of a wave archive |
| `801A3B40` | `AudioMath_Sqrt` | wrapper of the float square root fn_800259D0 (frsqrte iteration); only caller AudioOsc_Step |
| `801A3C40` | `AudioSeqData_AllocPages` | reserves ceil(size/0x1000) free pages in the page table and returns the first page id, or 0xFFFF when none fit |
| `801A3D20` | `AudioSeqData_FreePages` | releases a page run allocated by AudioSeqData_AllocPages and compacts the following entries |
| `801A3F60` | `AudioSeqData_CopyToPages` | copies data into an allocated page run with AudioMem_Copy |
| `801A4120` | `AudioCallbackList_PopFront` | unlinks and returns the first node of a callback list |
| `801A4160` | `AudioCallbackList_RunAndClear` | calls every node of the one-shot callback list lbl_804D9420 and empties it |
| `801A41C0` | `AudioCallbackList_RunAll` | calls every node of the persistent callback list lbl_804D9428 without removing them |
| `801A4220` | `AudioCallbackList_Dispatch` | frame callback registered by AudioCallbackList_InitAll; runs the one-shot list then the persistent list |
| `801A4260` | `AudioCallbackList_Init` | zeroes a two-word list head |
| `801A4280` | `AudioCallbackList_InitAll` | initialises lists lbl_804D9420 and lbl_804D9428 and registers AudioCallbackList_Dispatch with AudioFrameCb_Register |
| `801A42C0` | `AudioFileReg_LoadArchive` | calls AudioFileReg_RegisterArchive with no buffer |
| `801A4300` | `AudioFileReg_RegisterArchive` | loads an archive header (AudioDvd_GetFileSize, AudioDvd_LoadToRamSync) unless one is given, and records its directory, file name and header in AudioFileReg_DirNames/FileNames |
| `801A4440` | `AudioFileReg_Find` | compares a name against AudioFileReg_FileNames and returns index<<16, or -1 |
| `801A44C0` | `AudioFileReg_GetEntry` | splits an id into archive and entry index and returns the 0x20-byte entry, following the +0xE link until it reads 0xFFFF |
| `801A4540` | `AudioFileReg_GetEntryWord1C` | returns word +0x1C of the entry found by AudioFileReg_GetEntry, or 0 |
| `801A4580` | `AudioFileReg_LoadEntrySync` | builds "dir/archive" from the registry and loads the entry with AudioDvd_LoadToRamAsync, spinning until it completes |
| `801A4740` | `AudioMemBlock_InitWithId` | calls AudioMemBlock_Init and stamps the block with the next serial number from lbl_804D9440 |
| `801A47A0` | `AudioMemBlock_Init` | initialises a 0x2C-byte memory block record (address +8, size +0x10, flags, links cleared) |
| `801A47E0` | `AudioMemHeap_InsertBlock` | inserts a block record into a heap's address-sorted list (+0x14, links +0x1C), updates the heap's end (+0xC) and count (+2); fails if the record is already placed |
| `801A48E0` | `AudioMemBlock_LinkOwner` | links a block record into an owner list (+0x24 head, +0x28 next) unless already linked |
| `801A4920` | `AudioMemHeap_Init` | stores a 32-byte aligned base and adjusted size, a serial id from lbl_804D9440 and clears the list fields of a heap header |
| `801A4E80` | `AudioSeqTrack_TestCondition` | reads track register 3 and tests it by the low nibble of the argument (0 always, 1 zero, 2 non-zero, 3 equal 1, 4 >= 0x8000, 5 < 0x8000); used by the conditional opcodes AudioSeq_CmdC4/AudioSeq_CmdC6 |
| `801A4F60` | `AudioSeqTrack_ScaleTime` | scales a tick count by a percentage-like byte and the track's timebase (+0x330 float or +0x334 halfword by mode +0x338) and returns an integer; used by the note-on path for the gate time |
| `801A5000` | `AudioSeqTrack_Exec` | one tick of a track: tempo accumulator for child tracks, interrupts 7/6 (fn_801A75C0) and timer +0x3CC, interrupt dispatch, then reads opcodes (<0x80 note-on, 0x8x note-off/wait, 0x9x ramps, 0xAx register ops, 0xB0+/0xC0+ commands) until a wait, updates the ra |
| `801A5820` | `AudioSeqTrack_ApplyUpdates` | ORs the pending update flags (+0x3D4 and the external block's +0xA) and applies them with fn_801A6D60, then recurses into the child tracks |
| `801A58E0` | `AudioSeq_SignExtendByte` | returns a byte sign-extended into the upper 16 bits (bit 7 set -> value - 0x100 in the low halfword) |
| `801A5900` | `AudioSeqTrack_OpSetRamp` | handler of opcodes 0x90-0x9F (called from AudioSeqTrack_Exec): reads a ramp index, a target value (register/byte/byte<<8/u16 by opcode bits) and a duration, and sets the 16-byte ramp at +0x148+i*0x10 (value, target, count, step) |
| `801A5AC0` | `AudioSeqTrack_WriteRegister` | writes a track register: 0-2 sign-extended bytes, 0x20/0x21 by recursion, 0x22 splits a 16-bit value into two registers; stores into +0x268[reg] and the result register +0x26E |
| `801A5B80` | `AudioSeqTrack_ReadTableEntry` | reads element n of a table in the sequence data with element size by type (4 byte, 5 u16, 6 u24, 7 u32 scaled, 8 u32 at a byte offset) via AudioSeqTrack_Read*At |
| `801A5C20` | `AudioSeqTrack_OpRegisterArith` | handler of opcodes 0xA0-0xAF (from AudioSeqTrack_Exec): register load/add/sub/compare/multiply/shift/and/or/xor/negate, AudioRand_Next modulo, table reads (AudioSeqTrack_ReadTableEntry), writes back with AudioSeqTrack_WriteRegister |
| `801A60C0` | `AudioSeqTrack_GetRegisterValue` | register read with special registers 0x20-0x30 (pair 0x22, active-child mask from +0x44.., free-note-slot mask via fn_801A9160, a value from +0x2A[+8]) and byte/high-byte truncation for registers 0-2/0x20/0x21 |
| `801A6300` | `AudioSeqTrack_WriteRegister32` | writes the high halfword of a 32-bit value to register 4 and the low halfword to register 5 (inverse of AudioSeqTrack_ReadRegister32) |
| `801A63A0` | `AudioSeq_WritePortByPath` | looks up a root track by slot (fn_801A93C0) and writes a port value with AudioSeqTrack_WritePortByPath; used by game-side JAI code |
| `801A6400` | `AudioSeq_ReadPortByPath` | looks up a root track by slot and reads a port value with AudioSeqTrack_ReadPortByPath |
| `801A6460` | `AudioSeqTrack_WritePortByPath` | follows the child-track path in the nibbles of the argument (+0x44 table), stores the value in port n (+0x2EE+n*4) with its written flag +0x2EC and raises interrupt 3 for port 0 or 4 for port 1 |
| `801A6500` | `AudioSeqTrack_ReadPortByPath` | follows the child-track path, returns port n's value (+0x2EE+n*4) through a pointer and clears its +0x2ED flag |
| `801A6560` | `AudioSeqTrack_WritePort` | stores a port value and written flag on a track and raises interrupt 3/4 for ports 0/1; used by AudioSeq_CmdD1/AudioSeq_CmdD2 |
| `801A65E0` | `AudioSeqTrackReg_Init` | clears the 32-entry {track, key} table lbl_80459F28 and its count lbl_804D944C; called from the track pool init |
| `801A6620` | `AudioSeqTrackReg_Add` | adds a {track, key} pair to the 32-entry table lbl_80459F28 unless the key is present, marking the track (+0x3DE = 1); only caller AudioSeq_CmdE5 |
| `801A66E0` | `AudioSeqTrackReg_Remove` | removes a track from the lbl_80459F28 table and trims the count; called when a track is closed (fn_801A9C20) and by AudioSeq_CmdE6 |
| `801A6780` | `AudioSeqExt_Init` | clears an external track control block (+0, +4 reference count, +8/+0xA flag halfwords) |
| `801A67A0` | `AudioSeqExt_Attach` | stores an external control block at track+0x2A8 and increments the block's reference count +4 |
| `801A67E0` | `AudioSeqExt_SetCoefs8` | copies eight halfwords to the external block +0x24 and sets flag 0x80 in +8/+0xA; the track copies them to +0x104 when flag 0x80 is set; only caller AudioSeq_CmdED |
| `801A6840` | `AudioSeqExt_SetParam` | stores a float in the external block by flag (1 +0xC, 2 +0x18, 4 +0x10, 8 +0x1C, 0x10 +0x14, 0x40 +0x20) and ORs the flag into +0xA; the track multiplies or blends these into its outputs |
| `801A6900` | `AudioSeqExt_SetFlags` | ORs flags into both flag halfwords (+8 enable, +0xA dirty) of an external track control block |
| `801A6940` | `AudioSeqTrack_SetExtParam` | AudioSeqExt_SetParam on the track's external block (+0x2A8); used by the game-side sound objects |
| `801A6980` | `AudioSeqTrack_SetExtFlags` | AudioSeqExt_SetFlags on the track's external block (+0x2A8) |
| `801A69C0` | `AudioSeq_SetCallbackHandler` | stores a pointer at lbl_804D9448 and returns 1; called from slot 6 of the JAAMain and JAIBasic vtables with a function pointer |
| `801A69E0` | `AudioSeq_BlendValue` | combines two floats by mode: 0 keeps the first, 1 takes the second, 2 interpolates first*(1-t)+second*t |
| `801A6A40` | `AudioSeqTrack_InitOutputs` | computes all of a track's outputs (+0xF0 volume from ramp 0, +0xF4 pitch via fn_801A9E20, +0xF8/+0xFC/+0x100 from ramps 3/2/4) with the external block and parent (+0x40) values and the blend modes +0x3D8..+0x3DD |
| `801A6D60` | `AudioSeqTrack_UpdateOutputs` | like AudioSeqTrack_InitOutputs but only for the outputs whose bits are set in the update mask; called by AudioSeqTrack_ApplyUpdates |
| `801A7180` | `AudioSeqTrack_UpdateTempo` | recomputes the tick step +0x330 from tempo +0x334 and timebase +0x336 (scaled by the external block +0x20 when flag 0x40) on root tracks, copies the parent's values on child tracks, and recurses |
| `801A72A0` | `AudioSeqTrack_SetMute` | sets the mute byte +0x39A (combined with the parent's) and the bit in the parent's +0x39C mask, flags an update, and releases all notes when the mute mode bit 0x20 of +0x399 is set |
| `801A7380` | `AudioSeqTrack_Pause` | sets +0x398, releases or pauses (fn_801AA720(ch,1)) the notes per the mode bits of +0x399, raises interrupt 0 and optionally recurses into the children |
| `801A74C0` | `AudioSeqTrack_Unpause` | clears +0x398, unpauses the notes (fn_801AA720(ch,0)), raises interrupt 1 and optionally recurses into the children |
| `801A75C0` | `AudioSeqTrack_RaiseInterrupt` | sets pending bit n (+0x3A1) when interrupt n is enabled in +0x3A2 |
| `801A7600` | `AudioSeqTrack_CheckInterrupt` | when no handler is running (+0x3A0), takes the first pending enabled interrupt, saves the read position (+4 -> +0x3C4) and wait (+0x8C -> +0x3C8) and jumps to the handler address +0x3A4[n] |
| `801A8CA0` | `AudioSeqTrack_NoteOn` | starts a note in slot n: picks the channel manager from the track or its parents (+0xD8), splits register 6 into bank (mapped by fn_801A2D60) and program, and starts an instrument (fn_801AAA20), percussion (program >= 0xE4, fn_801AACA0) or plain-oscillator (>= |
| `801A9020` | `AudioSeqTrack_NoteOff` | releases the channel in note slot n (if its id still matches +0xBC[n]) with AudioCh_Release or with a release time, and clears the slot |
| `801A90C0` | `AudioSeqTrack_NoteOffDefault` | AudioSeqTrack_NoteOff with release argument 0 |
| `801A9100` | `AudioSeqTrack_NoteUpdate` | if note slot n holds a channel, updates it with a new note/velocity/gate (fn_801AA640); used for tied notes by AudioSeqTrack_Exec |
| `801A9160` | `AudioSeqTrack_IsNoteSlotFree` | returns 1 if note slot n is empty, its channel id no longer matches (and clears it) or the channel's byte +1 is 0xFF |
| `801A91E0` | `AudioSeqTrack_InitPool` | initialises the 256 tracks of AudioSeqTrack_Pool (state +0x3C = 0) with their external blocks (AudioSeqExt_Init/Attach), clears AudioSeq_RootTracks and the lbl_80459F28 table |
| `801A92A0` | `AudioSeqTrack_AllocFromPool` | returns the first track of AudioSeqTrack_Pool with state 0 and marks it 2, or 0 |
| `801A9300` | `AudioSeq_RegisterRootTrack` | stores a track in the first empty AudioSeq_RootTracks slot and returns the slot, or -1 |
| `801A9360` | `AudioSeq_UnregisterRootTrack` | clears the AudioSeq_RootTracks slot holding a track and returns it, or -1 |
| `801A93C0` | `AudioSeq_GetRootTrack` | returns AudioSeq_RootTracks[slot] |
| `801A93E0` | `AudioSeqTrack_Init` | initialises a track for a data pointer and optional parent: defaults (timebase 0x78, tempo 0x30) or the parent's timing, ramps, registers, oscillator slots, note slots and ports |
| `801A9760` | `AudioSeq_StopRootTrack` | stops the root track in a slot: a track in state 1 is freed at once (state 0, unregistered), others get state 3 which the tick callback turns into a finish |
| `801A9800` | `AudioSeqTrack_Finish` | applies pending updates, closes the track tree (fn_801A9C20), unregisters it and frees its data page when it uses paged data (+0x3D == 1) |
| `801A9860` | `AudioSeq_OpenRootTrack` | allocates (or takes) a track, registers it as root, sets its data by mode (0 pointer, 1 copied into a page via fn_801A3C40/fn_801A3F60, 2 page id), initialises it with 0x18 channels and returns the slot |
| `801A99A0` | `AudioSeq_StartRootTrack` | marks a registered root track running (state 2 -> 1) and registers the tick callback AudioSeqTrack_RootTick with fn_8019D880 |
| `801A9A60` | `AudioSeqTrack_OpenChild` | opens child track n (+0x44 table, index from a register when flag 0x20) at a data offset: allocates from the pool or closes the old one, inherits the parent's data mode and external block, inits it; used by AudioSeq_CmdC1/AudioSeq_CmdC2 |
| `801A9BA0` | `AudioSeqTrack_AllNotesOff` | AudioSeqTrack_NoteOff with release 10 for the 8 note slots and clears their records |
| `801A9C20` | `AudioSeqTrack_Close` | closes a track and its children recursively: all notes off, state 0, detaches child external blocks, hands its channels to the parent (AudioChMgr_MoveAll) or the global pool, removes it from the lbl_80459F28 table |
| `801A9D20` | `AudioSeqTrack_RootTick` | tick callback of a root track (registered by AudioSeq_StartRootTrack): adds the tick step +0x330 to +0x32C and runs AudioSeqTrack_Exec per whole tick, finishing the track when it ends or is in state 3 |
| `801A9E20` | `AudioSeq_CalcPitchRatio` | converts a semitone offset (float plus the track's halfword) into a frequency ratio from AudioSeq_NotePitchTable and AudioSeq_FinePitchTable |
| `801A9F00` | `AudioSeqTrack_ApplyRampToOsc` | stores ramp values 6-11 into the track oscillator slot fields (+0x34C, +0x340, +0x350, +0x364, +0x358, +0x368); called from AudioSeqTrack_Exec for those ramps |
| `801A9FA0` | `AudioSeqTrack_SetOscPresetA` | copies a 0x18-byte preset (lbl_80391A9C) into track oscillator slot n (+0x33C+n*0x18) |
| `801A9FE0` | `AudioSeqTrack_SetOscPresetB` | copies a 0x18-byte preset (lbl_80391AB4) into track oscillator slot n |
| `801AA020` | `AudioSeqTrack_SetOscPreset` | selects preset A or B for oscillator slot 1 by the argument; only caller AudioSeq_CmdD6 |
| `801AA080` | `AudioSeqTrack_ClearOscRouting` | sets both oscillator routing bytes +0x36C/+0x36D to 0xF (none) |
| `801AA0A0` | `AudioSeqTrack_ResetOsc` | copies the default oscillator record lbl_80391ACC into slot 0 and clears the routing |
| `801AA100` | `AudioSeqTrack_SetOscTable` | sets oscillator slot 0's table pointer (+0x344, after resetting it from lbl_80391ACC) or +0x348 to a pointer into the sequence data; only caller AudioSeq_CmdD7 |
| `801AA1A0` | `AudioSeqTrack_SetOscCustom` | builds a custom oscillator record in slot 0 from lbl_80391A48 tables with five halfword arguments written into its local tables (+0x36E/+0x386); only caller AudioSeq_CmdD8 |
| `801AA260` | `AudioSeqTrack_ConfigOsc` | sets up oscillator slot n from a flag byte: reset from lbl_80391ACC and mode, and the +0x344/+0x348 table pointers from sequence data; only caller AudioSeq_CmdF2 |
| `801AA380` | `AudioChMgr_Reset` | returns a channel manager's channels to the global pool if it has any, re-initialises it (AudioChMgr_Init) and takes n channels from the global pool (AudioChMgr_AllocFromGlobal); used when opening tracks with 0x18 or 0 channels |
| `801AA3E0` | `AudioCh_Release` | calls fn_801AA840 with mode 0 (release) if the channel has a DSP handle, else mode 6 (drop a queued channel); used by AudioSeqTrack_NoteOff |
| `801AA420` | `AudioCh_ReleaseWithTime` | like AudioCh_Release but first stores the release time at +0x5C when the channel has a DSP handle |
| `801AA460` | `AudioChMgr_ReleaseAllPlaying` | counts the lists (AudioChMgr_CountGlobalLists/AudioChList_Count, results unused) then AudioCh_Release on every channel of the manager's list +0xC; only caller AudioSeq_CmdE8 |
| `801AA4E0` | `AudioCh_PitchSweepCallback` | channel callback (+0x2C) installed by fn_801AA560: adds +0xF4/count to the pitch ratio +0xB0 each call, counting +0xFA down and removing itself at 0 |
| `801AA560` | `AudioCh_SetPitch` | sets the pitch ratio +0xB0 at once, or with a frame count stores the target in +0xF4/+0xFA and installs AudioCh_PitchSweepCallback |
| `801AA5A0` | `AudioCh_GlideToNote` | computes the ratio for a note relative to the wave's base key (wave info byte +2, AudioSeq_NotePitchTable) and moves the channel pitch to it with AudioCh_SetPitch; used by AudioSeqTrack_Exec for the glide note flag |
| `801AA640` | `AudioCh_UpdateTiedNote` | for a held channel (gate +0x30 == -1) stores the new gate, note and velocity and recomputes the pitch (+0xB0) and velocity-squared volume (+0xB4) |
| `801AA720` | `AudioCh_SetPauseByte` | stores the pause byte +2 of a channel (written to DSP block +0xC by AudioCh_WriteDspParams); called by AudioSeqTrack_Pause (1) and AudioSeqTrack_Unpause (0) |
| `801AA740` | `AudioCh_SetMixWeights` | normalises three floats by their sum (unless 0) into +0xBC/+0xC0/+0xC4; the note-on path passes the track halfwords +0x278..+0x27E |
| `801AA780` | `AudioChMgr_ForceReleaseFinish` | for every channel on the manager's releasing list +0x10 sets its oscillator states (+0x48 records) to 6 unless already 6/7 and rotates it to the tail; called by AudioSeq_CmdE8/AudioSeq_CmdE9 |
| `801AA840` | `AudioCh_ReleaseOrFree` | mode 0: puts the oscillators into release state 4, moves the channel to the manager's releasing list +0x10 and raises its DSP priority; modes 1/2/6: unlinks it, returns it to the pool (or the manager free list), frees its DSP channel (or dequeues it for 6) and |
| `801AAA20` | `AudioCh_StartInstNote` | starts an instrument note: bank instrument (fn_801AB760), velocity region (fn_801AB7C0), wave system (fn_801A2680) and loaded wave (fn_801A2CC0), allocates a channel (fn_801AB5A0), pitch from AudioSeq_NotePitchTable and the base key, instrument effects (fn_801 |
| `801AACA0` | `AudioCh_StartPercNote` | starts a percussion note: bank percussion set (fn_801AB700), key/velocity region (fn_801A3000), wave lookup, channel allocation, percussion effects (fn_801AB2A0) and start (fn_801AB480); used for programs >= 0xE4 |
| `801AAEC0` | `AudioCh_StartOscNote` | starts a channel with no wave (source pointer +0x14 = argument), pitch from the note table, a default oscillator (fn_801AB380) and start; used for programs >= 0xF0 |
| `801AB000` | `AudioSeq_GetNoteKeyOrVel` | returns byte 0 (source 1) or byte 1 (source 2) of a note record, 0 otherwise; selects the input of an instrument effect |
| `801AB040` | `AudioMath_Clamp01` | clamps a float between the constants lbl_804DD430 and lbl_804DD434 |
| `801AB080` | `AudioCh_ClampMixParams` | clamps the channel floats +0xC8, +0xD4 and +0xE0 with AudioMath_Clamp01 |
| `801AB0E0` | `AudioCh_ApplyEffectValue` | applies an instrument-effect value by target: 0 multiplies +0xB4, 1 multiplies +0xB0, 2/3/4 store +0xCC/+0xD8/+0xE4 |
| `801AB160` | `AudioCh_ApplyInstEffects` | applies an instrument's key/velocity curve effects (fn_801A3080), random effects (fn_801A31A0) and its oscillators (fn_801A3200/AudioCh_ApplyOscOutput) to a new channel, then clamps |
| `801AB2A0` | `AudioCh_ApplyPercEffects` | percussion variant of AudioCh_ApplyInstEffects: random effects, a default oscillator record lbl_80391B30 in slot 0, clamp |
| `801AB380` | `AudioCh_SetDefaultOsc` | sets the channel's default parameters and the oscillator record lbl_80391B48 in slot 0 and runs its first step; used by AudioCh_StartOscNote |
| `801AB400` | `AudioCh_SetOscillator` | stores an oscillator record in slot n (+0x38) of a channel, runs its first step (fn_801A3200) and applies the result; used for the track oscillators on note-on |
| `801AB480` | `AudioCh_Start` | sets the gate (+0x30/+0x34) and the release callback fn_801AA840 (+0x28), allocates a DSP channel and starts it, or queues it (AudioCh_QueueStart), and puts it on the manager's playing or waiting list |
| `801AB5A0` | `AudioChMgr_AllocChannel` | gets a channel for a manager: its free list, else the global pool, else steals one from its releasing/playing lists (stopping its DSP channel), re-initialises it and sets source and mix weights |
| `801AB700` | `AudioBank_GetPercById` | AudioBank_Get(bank) then the entry at +4+n*4 (fn_801A2EC0); used by AudioCh_StartPercNote |
| `801AB760` | `AudioBank_GetInstById` | AudioBank_Get(bank) then the entry at +4+n*4 (fn_801A2E80); used by AudioCh_StartInstNote |
| `801AB7C0` | `AudioInst_GetRegion` | fn_801A2F60 (key then velocity region) or 0 |
| `801AB800` | `AudioCh_SetPauseAndDirty` | sets the channel pause byte +2 and the update flag +3 |
| `801AB820` | `AudioCh_CheckGroupLimit` | counts playing/releasing channels with the same 32-bit group id (+0x128) against a limit from lbl_80391B60; stops or pauses the excess channels or reports that the new one may not start |
| `801AB980` | `AudioCh_UpdateGroupOnRelease` | called from AudioCh_ReleaseOrFree with the released channel's group id: walks the playing channels of that group and adjusts their counters +0x12C, resuming them with AudioCh_SetPauseAndDirty |
| `801ABA80` | `AudioFileStream_StopDspBlock` | calls AudioDspBlk_ClearActive and AudioDspBlk_Flush for a stream channel |
| `801ABAC0` | `AudioFileStream_OnReadDone` | DVD read callback that updates the slot found in AudioFileStream_Slots |
| `801ABB40` | `AudioFileStream_ReadAsync` | issues DVDReadAsyncPrio for a slot with AudioFileStream_OnReadDone |
| `801ABCA0` | `AudioFileStream_OpenChannel` | DVDOpen and header DVDReadPrio for a slot of AudioFileStream_Slots and registers AudioFileStream_FrameCallback with AudioFrameCb_RegisterEarly |
| `801ABFA0` | `AudioFileStream_FrameCallback` | per-frame callback registered by AudioFileStream_OpenChannel: drives the DSP channel blocks and DVD reads and closes the file at the end |
| `801AD3A0` | `AudioFileStream_Start` | resets the file stream state, gets the file size and starts the first loads with AudioDvd_LoadToRamAsync |
| `801AD720` | `AudioFileStream_Update` | per-call file stream update using OSGetTime and the block loaders; called through Sound_UpdateMovieStream |
| `801ADAC0` | `AudioFileStream_Stop` | calls fn_801ACBA0 for slot 0, clears lbl_804D9480 and, when a load is outstanding, waits until state lbl_804D9460 becomes 1; caller Sound_StopMovieStream |

</details>

### Round 4: state handlers by behaviour, effects and particles (0x80140000-0x80188638)

Descriptive names (ours). State handlers with no action string are named from what they do: _EnterNop/_ExecNop for handlers that return at once with nothing to fall back to; _UseBase where the class's EnterState/ExecState calls the base class's dispatcher when the handler returns 0 (checked by reading each dispatcher); ExecGotoSt<n> and ExecWaitThenGotoSt<n> (frame counter at strategy +0x10). Effect and particle names come from manager vtable slots whose behaviour was read, their callers (for example MainGame_TryOpenMap), and the pcr/bti emit tables.

220 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `80141EF8` | `SaEnDancer_ExecNop` | State 0x6 exec handler: returns 1 immediately (does nothing). |
| `80141F10` | `SaEnDancer_ExecUseBase_S0A` | State 0xA exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `80141F18` | `SaEnDancer_EnterUseBase` | State 0x2 enter handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `80141F20` | `SaEnDancer_ExecUseBase_S02` | State 0x2 exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `80141F28` | `SaEnDancer_EnterNop_S09` | State 0x9 enter handler: returns 1 immediately (does nothing). |
| `80142140` | `SaEnDancer_EnterNop_S12` | State 0x12 enter handler: returns 1 immediately (does nothing). |
| `80142248` | `SaEnDancer_ExecWaitThenGotoSt9` | State 0xF exec handler: when the state frame counter exceeds lbl_804D5F24 it sets next state 9 and calls fn_8014294C. |
| `801422DC` | `SaEnDancer_ExecWaitThenGotoSt2` | State 0x10 exec handler: when the state frame counter (+0x10) exceeds lbl_804D5F14 it sets next state 2. |
| `801425B8` | `SaEnDancer_EnterNop_S15` | State 0x15 enter handler: returns 1 immediately (does nothing). |
| `801425C0` | `SaEnDancer_ExecStopMoving` | State 0x15 exec handler: calls Character_SetVelocity with the zero vector lbl_8021DA40 and returns 1. |
| `801442B0` | `Generator_PickRandomPathPoint` | Picks a random path index with Rand_Next, steps to the next index if it equals the previous one stored at +0x18, stores it at +0x18 and reads that point's pnt0_x/y/z; called from TestGenerator_ExecSpawnOne and two generator helpers. |
| `80145ED4` | `SaEnSituji_EnterStopMoving` | State 0x12 enter handler: calls Character_SetVelocity with the zero vector lbl_8021DA40 and returns 1. |
| `80145F7C` | `SaEnSituji_EnterUseBase_S03` | State 0x3 enter handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `801461D8` | `SaEnSituji_ExecNop` | State 0x6 exec handler: returns 1 immediately (does nothing). |
| `801464E0` | `SaEnSituji_ExecStopWaitThenGotoSt15` | State 0xE exec handler: zeroes velocity each frame and sets next state 0xF once the frame counter exceeds lbl_804D60A4. |
| `8014653C` | `SaEnSituji_EnterUseBase_S0C` | State 0xC enter handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `80146544` | `SaEnSituji_ExecUseBase` | State 0xC exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8014663C` | `SaEnSituji_ExecWaitThenGotoSt2` | State 0xF exec handler: when the state frame counter (+0x10) exceeds lbl_804D6095 it sets next state 2. |
| `80148CBC` | `SaEnCook_ExecNop_S02` | State 0x2 exec handler: returns 1 immediately (does nothing). |
| `80148ED0` | `SaEnCook_EnterStopMoving` | State 0x4 enter handler: calls Character_SetVelocity with the zero vector lbl_8021DA40 and returns 1. |
| `80148F04` | `SaEnCook_ExecNop_S04` | State 0x4 exec handler: returns 1 immediately (does nothing). |
| `80148F0C` | `SaEnCook_EnterGotoSt2` | State 0x5 enter handler: clears +0x1E8/+0x1BC and calls EnemyStrategy_SetNextState(2). |
| `80148F40` | `SaEnCook_ExecNop_S05` | State 0x5 exec handler: returns 1 immediately (does nothing). |
| `80149234` | `SaEnCook_EnterNop_S07` | State 0x7 enter handler: returns 1 immediately (does nothing). |
| `80149280` | `SaEnCook_EnterNop_S09` | State 0x9 enter handler: returns 1 immediately (does nothing). |
| `801494E4` | `SaEnCook_ReadRailInfo` | Looks up the "RailInfo" tool data entry with Mission_FindToolData and reads its name/next/do_type/arg0 fields; called from the EnterNormal handlers of SaEnCook, SaEnDancer and SaEnSituji (all derived from SaEnCook). |
| `80149874` | `SaEnCook_GetPathPoint` | Reads the pnt0_x/pnt0_y/pnt0_z floats of path entry r5 from EnThought_GetPathRef into the vector at r6; sits in the SaEnCook code and is called by SaEnDancer and SaEnSituji helpers. |
| `8014A688` | `SaEnEater_EnterNop_S06` | State 0x6 enter handler: returns 1 immediately (does nothing). |
| `8014A958` | `SaEnEater_EnterNop_S0C` | State 0xC enter handler: returns 1 immediately (does nothing). |
| `8014AA34` | `SaEnEater_EnterGotoSt7_S08` | State 0x8 enter handler: clears +0x144 and calls EnemyStrategy_SetNextState(7). |
| `8014AA64` | `SaEnEater_ExecNop_S08` | State 0x8 exec handler: returns 1 immediately (does nothing). |
| `8014AA6C` | `SaEnEater_EnterNop_S09` | State 0x9 enter handler: returns 1 immediately (does nothing). |
| `8014AA74` | `SaEnEater_ExecNop_S09` | State 0x9 exec handler: returns 1 immediately (does nothing). |
| `8014AA7C` | `SaEnEater_EnterGotoSt7_S0A` | State 0xA enter handler: clears a field and calls EnemyStrategy_SetNextState(7), same as the state 8 enter handler. |
| `8014AAAC` | `SaEnEater_ExecNop_S0A` | State 0xA exec handler: returns 1 immediately (does nothing). |
| `8014B6C4` | `SaEnEater_IsMotionTaore02` | Returns whether the character's current motion (+0xC4) equals MotionTbl_FindByName("TAORE02"); called from SaEnEater_ExecTaore01. |
| `8014BE20` | `SaEnFood_EnterNop_S01` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `8014BE90` | `SaEnFood_EnterNop_S02` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `8014BF00` | `SaEnFood_ExecNop` | State 0x4 exec handler: returns 1 immediately (does nothing). |
| `8014CC34` | `SaEnBatBase_EnterNop_S02` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `8014CC3C` | `SaEnBatBase_ExecNop_S02` | State 0x2 exec handler: returns 1 immediately (does nothing). |
| `8014CC44` | `SaEnBatBase_EnterNop_S03` | State 0x3 enter handler: returns 1 immediately (does nothing). |
| `8014CC4C` | `SaEnBatBase_ExecNop_S03` | State 0x3 exec handler: returns 1 immediately (does nothing). |
| `8014D42C` | `SaEnKeito1_EnterNop_S0D` | State 0xD enter handler: returns 1 immediately (does nothing). |
| `8014D7A0` | `SaEnKeito1_ExecNop_S06` | State 0x6 exec handler: returns 1 immediately (does nothing). |
| `8014D874` | `SaEnKeito1_ExecNop_S0A` | State 0xA exec handler: returns 1 immediately (does nothing). |
| `8014D87C` | `SaEnKeito1_EnterNop_S0B` | State 0xB enter handler: returns 1 immediately (does nothing). |
| `8014ECF0` | `SaEnWaiter_EnterUseBase` | State 0x8 enter handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8014EE4C` | `SaEnWaiter_ExecNop` | State 0x6 exec handler: returns 1 immediately (does nothing). |
| `8014FA5C` | `SaEnTelephone_EnterNop` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `8014FA64` | `SaEnTelephone_ExecWaitFlagThenGotoSt3` | State 0x2 exec handler: holds the character at its stored position (zero velocity, Character_SetPos) and sets next state 3 once EvtScr_GetFlag(+0x18) is set. |
| `8014FB70` | `SaEnTelephone_TrySetArgFlag` | Finds the nearest player in a cylinder; if found and checks fn_8014FD64/fn_8014FC60 pass, reads the map entry "arg0" and calls EvtScr_SetFlag(arg0), returning 1; called from SaEnTelephone_ExecSound. |
| `80152A38` | `SaEnRatBase_ExecNop_S02` | State 0x2 exec handler: returns 1 immediately (does nothing). |
| `80152A40` | `SaEnRatBase_EnterNop_S03` | State 0x3 enter handler: returns 1 immediately (does nothing). |
| `80152A48` | `SaEnRatBase_ExecNop_S03` | State 0x3 exec handler: returns 1 immediately (does nothing). |
| `80152A98` | `SaEnRatBase_ExecWaitThenGotoSt2` | State 0x5 exec handler: sets next state 2 once the strategy frame counter (+0x74) reaches 20. |
| `80152D94` | `SaEnRatBase_EnterNop_S06` | State 0x6 enter handler: returns 1 immediately (does nothing). |
| `801533B4` | `TelesaGenerator_ExecGotoSt1` | State 0x0 exec handler: only calls EnemyStrategy_SetNextState(1). |
| `801533DC` | `TelesaGenerator_EnterNop` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `801533E4` | `TelesaGenerator_ExecWaitThenGotoSt2` | State 0x1 exec handler: when the state frame counter (+0x10) exceeds lbl_804D2E78 it sets next state 2. |
| `80153D94` | `SaEnTakara1_ExecWaitRoomClearThenGotoSt2` | State 0x1 exec handler: sets next state 2 once Mission_CountEnemiesInRoom returns 0. |
| `80153EC4` | `SaEnTakara1_EnterNop` | State 0x4 enter handler: returns 1 immediately (does nothing). |
| `8015676C` | `SaEnTelesa2_EnterNop` | State 0x6 enter handler: returns 1 immediately (does nothing). |
| `80156774` | `SaEnTelesa2_ExecWaitThenGotoSt2` | State 0x6 exec handler: sets next state 2 once the strategy frame counter (+0x74) reaches lbl_804D6836. |
| `80159E7C` | `RatGenerator_EnterNop_S00` | State 0x0 enter handler: returns 1 immediately (does nothing). |
| `80159F08` | `RatGenerator_EnterNop_S01` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `80159F10` | `RatGenerator_ExecWaitThenGotoSt2` | State 0x1 exec handler: calls fn_8015A61C then sets next state 2 once the strategy frame counter (+0x70) exceeds lbl_804D2E78. |
| `8015BAD8` | `BatGenerator1_ExecGotoSt2` | State 0x0 exec handler: only calls EnemyStrategy_SetNextState(2). |
| `8015BB00` | `BatGenerator1_EnterNop` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `8015BB08` | `BatGenerator1_ExecWaitThenGotoSt2` | State 0x1 exec handler: when the state frame counter (+0x10) exceeds lbl_804D2E78 it sets next state 2. |
| `8015C16C` | `BatGenerator2_ExecGotoSt2` | State 0x0 exec handler: only calls EnemyStrategy_SetNextState(2). |
| `8015C710` | `SaEnAtBodyPress_EnterNop` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `8015F7DC` | `LPSDynamics_FreeParticles` | Returns every particle node in the emitter list (+0x6C, count +0x74) to the manager free pool (+0x78 -> +0x64). |
| `8015F990` | `LPSDynamics_CheckRoomVisible` | Finds the room at the emitter position (+0x214) with Room_FindAtPos, tests that room's flag halfword, and clears or sets the 0x40 hidden bit in +0xBE, returning 1 when visible. |
| `8015FA9C` | `ParticleMgr_Init` | Allocates the LPSDynamics pool (0x2A0-byte objects), 0x64 particle nodes (ctor fn_80160BB8/dtor fn_80160B78) and 0x2C element nodes for the particle manager. |
| `8015FD30` | `ParticleMgr_InitForDataSelect` | Called only by DataSelect_Create; runs ParticleMgr_Init and then sets bit 0 of +0xB74. |
| `8015FD68` | `ParticleMgr_EnterMapMode` | Sets the active emitter list pointer +0xAB4 to this+0x2B0 and sets bit 1 of +0xB74; called by MainGame_TryOpenMap. |
| `8015FD80` | `ParticleMgr_ExitMapMode` | Kills the emitters in the +0x550 list and restores +0xAB4 to this+4; called by MainGame_CloseMap. |
| `801604FC` | `ParticleMgr_Draw` | Called from MainGame_DrawView, DataSelect_Draw and MainGame_DrawMapMode; sets GX state and walks the emitter list calling LPSDynamics_CheckRoomVisible and the per-emitter draw LPSDraw_DrawChildren. |
| `801607B0` | `ParticleMgr_Destroy` | Frees the particle manager pools; called from DataSelect_Destroy and SceneMainGame_Exit. |
| `80160B78` | `LPSParticle_Dtor` | Destructor paired with LPSParticle_Ctor in the array allocation in ParticleMgr_Init. |
| `80160BB8` | `LPSParticle_Ctor` | Constructor for the 0x64-byte particle nodes allocated in ParticleMgr_Init, clearing the list links at +0x5C/+0x60. |
| `80160F68` | `LPSDynamics_IsEmpty` | Returns whether the emitter has no live particles and no child elements ((+0x74 + +0xB0) == 0). |
| `80162AC0` | `Effect_DrawMdlBuf0` | calls MdlEffectMgr_DrawBuf0 on the manager lbl_803DA8B0; called from the frame draw fn_8000BB98 |
| `80162AE8` | `Effect_DrawMdlBuf1` | second effect draw pass from fn_8000BB98: MdlEffectMgr_DrawBuf1, SparkLineMgr_Draw with the camera matrix, GlowSprite_DrawRoom and the lbl_804D8E58 draw (GlowSpriteMgr_Draw) |
| `801633C4` | `SparkLine_Dtor` | element destructor paired with SparkLine_Ctor in SparkLineMgr_Init / SparkLineMgr_Destroy (operator delete when the flag is set) |
| `80163470` | `PEFirepSlot_Dtor` | element destructor paired with PEFirepSlot_Ctor in PEFirepMgr_Init and PEFirepMgr_Destroy |
| `80163564` | `PEEventEffectSlot_Dtor` | element destructor paired with PEEventEffectSlot_Ctor in PEEventEffectMgr_Init and PEEventEffectMgr_Destroy (operator delete when the flag is set) |
| `8016453C` | `PECandleMgr_Update` | called by Effect_UpdateAll for the PECandleMgr at effect block +0xC; empty |
| `80164F5C` | `Effect_EmitById` | 102 callers pass (id, pos, vec): looks up {pcr, bti, bti} in the 12-byte table at lbl_80381B58+0xA90 (id 0 obk_sui_s_a.pcr, 1 obk_sui_s_b.pcr, 2 poo_hit1.pcr ...), emits it with ParticleMgr_Emit from GameArc_Get and stores the vectors at emitter +0x214/+0x220; |
| `8016677C` | `Effect_EmitMusicNote` | emits one of note_drum/note_marimba/note_contrabass/note_horn/note_saxhorn/note_harp.pcr through ParticleMgr_Emit |
| `8016696C` | `Effect_EmitObkSui` | emits the obk_sui_m_a/b/c.pcr and obk_sui_l_a/b/c.pcr particles (hokori4/glow2_i/ps_ball/ps_glow textures); the small obk_sui_s variants are Effect_EmitById ids 0/1; callers are Luigi vacuum code fn_800821D8/fn_800B1F3C |
| `80167128` | `Effect_EmitMapById` | same shape as Effect_EmitById but with the second table at lbl_80381B58+0x12AC (jouki_a2.pcr, entotsu1.pcr, yakan.pcr, gomibako.pcr, ef_gaku_*.pcr, end_kemu*.pcr) and the archive returned by fn_800B9F44 instead of GameArc_Get; records id+0x118 in the same hist |
| `8016A0F8` | `PEQuadruple_Stop` | PEQuadruple vtable slot 15 (+0x3C, the LPSDynamics_Stop slot): forwards +0x3C to its four child effects |
| `8016A170` | `PEQuadruple_Start` | PEQuadruple vtable slot 16 (+0x40, the LPSDynamics_Start slot): forwards +0x40 to its four child effects |
| `8016A520` | `PETriple_Stop` | PETriple vtable slot 15 (+0x3C, the LPSDynamics_Stop slot): forwards +0x3C to its three child effects |
| `8016A584` | `PETriple_Start` | PETriple vtable slot 16 (+0x40, the LPSDynamics_Start slot): forwards +0x40 to its three child effects |
| `8016A868` | `PEDouble_Stop` | PEDouble vtable slot 15 (the slot LPSDynamics_Stop fills and Effect_StopAll reaches via +0x3C): calls slot +0x3C on both child effects (+4, +8) |
| `8016A8B8` | `PEDouble_Start` | PEDouble vtable slot 16 (LPSDynamics_Start's slot, +0x40): calls slot +0x40 on both child effects (+4, +8) |
| `8016AA8C` | `Fireworks_StepLL` | per-frame fireworks sequence installed in lbl_804D8E2C by Effect_EmitFireworks(0) (PEEventEffectMgr_PlayNamed "hanabiLL") and run by PEEventEffectMgr_Update; switches on the frame counter lbl_804D8E24 to emit bursts and play sounds |
| `8016B0E8` | `Fireworks_StepL` | fireworks sequence installed by Effect_EmitFireworks(1) ("hanabiL") into lbl_804D8E2C and run from PEEventEffectMgr_Update |
| `8016B72C` | `Fireworks_StepM` | fireworks sequence installed by Effect_EmitFireworks(2) ("hanabiM") into lbl_804D8E2C and run from PEEventEffectMgr_Update |
| `8016BB78` | `Fireworks_StepS` | fireworks sequence installed by Effect_EmitFireworks(3) ("hanabiS") into lbl_804D8E2C and run from PEEventEffectMgr_Update |
| `8016D2B8` | `PEEventEffectSlot_Ctor` | element constructor passed with size 0x24 and count 16 to the pool builder Runtime_ConstructNewArray by PEEventEffectMgr_Init (self-linked list node at +0x1C/+0x20, zero position) |
| `8016E2C8` | `PEFirepMgr_PlayNamed` | PEFirepMgr vtable slot 5 (PlayNamed slot of PECandleMgr/PEEventEffectMgr): stub returning 0 |
| `8016E740` | `PEFirepSlot_Ctor` | element constructor passed with size 0x48 and count 2 to the pool builder by PEFirepMgr_Init (self-linked node at +0x40/+0x44, cleared fields) |
| `8016ECFC` | `PEBurstVacuum_Stop` | Empty implementation in the Stop slot (15) of the PEBurstVacuum effect vtable. |
| `8016ED00` | `PEBurstVacuum_Start` | Empty implementation in the Start slot (16) of the PEBurstVacuum effect vtable. |
| `8016ED04` | `ParticlePool_Init` | called by Effect_InitAll for lbl_803DAACC/AAEC/AB0C/AB2C with (count 10, kind 0..3): allocates count emitter pointers and pre-emits them with ParticlePool_EmitAll |
| `8016ED88` | `ParticlePool_EmitAll` | emits the pool's count emitters of its kind (pcr/bti from lbl_80383AC8: coin_ef, kaen_hinoko, reiki_kira, kpa_hinoko) at the origin, stores them in the pointer array and parks each with flag word 0xC; returns 1 on success |
| `8016EF10` | `ParticlePool_Update` | per-frame pool update: clears the use counter +4 and, when the pool was not filled yet (+0x10 == 0), emits the missing emitters; called by CoinBill_UpdateAll for the coin_ef pool lbl_803DAACC |
| `8016F0E4` | `ParticlePool_Spawn` | takes the next parked emitter of the pool (emitting one if the pool is not ready) and starts it at the given position; callers coin code fn_80157030, SaEnTelesa_ExecNigeru_S08 ... |
| `8016F2E4` | `ParticlePool_Free` | called by Effect_DestroyAll for each of the four pools: frees the emitter pointer array |
| `8016FAF4` | `SparkLine_Update` | per-node update called by SparkLineMgr_Update for each active line (recomputes its points through fn_8016F854) |
| `8016FC70` | `SparkLine_Draw` | draws one line node with GXSetLineWidth/GXSetTevColor/GXBegin; called for each active node by SparkLineMgr_Draw |
| `8016FDD0` | `SparkLine_FreePoints` | Heap_Free on the node's point buffer (+0) and clears it; called by SparkLineMgr_Destroy for each node |
| `8016FE08` | `SparkLine_Init` | stores the point count at +0x54, Heap_Allocs count*0xC bytes of points at +0 and copies the line parameters from the descriptor; called by fn_80170E7C when SparkEffect_Alloc builds its lines |
| `8016FF0C` | `SparkLineMgr_Init` | Effect_InitAll on the effect block +0x21C (lbl_803DA71C, the line pool SparkEffect_Alloc fills): allocates 16 0x64-byte line nodes (SparkLine_Ctor/SparkLine_Dtor) and sets up the active (+0x68) and free (+0xD8) node lists |
| `8017008C` | `SparkLineMgr_Update` | Effect_UpdateAll on block +0x21C: runs SparkLine_Update on every node of the active list +0x68 |
| `801700E0` | `SparkLineMgr_Draw` | called from the second effect draw fn_80162AE8 with lbl_803DA71C and the camera matrix: sets up GX for untextured coloured primitives and calls SparkLine_Draw for every active node |
| `80170290` | `SparkLineMgr_Destroy` | Effect_DestroyAll on block +0x21C: frees every node's point buffer (SparkLine_FreePoints) in the active and free lists, destroys the node array and resets the three list heads |
| `80170360` | `SparkLine_Ctor` | element constructor of the 0x64-byte line nodes passed by SparkLineMgr_Init: clears +0 and self-links the list node at +0x5C/+0x60 |
| `801704AC` | `SparkEffect_Update` | Effect_UpdateAll on block +0x37C: copies each spark's tracked point to its emitter (+0x214) and, when the countdown +8 reaches 0, releases its lines (SparkLineMgr_Release) and parks the emitters (flag word 0x1C) |
| `801705B8` | `SparkEffect_Free` | Effect_DestroyAll on block +0x37C: Heap_Free of the buffer allocated by SparkEffect_Alloc |
| `80170E7C` | `SparkLineMgr_CreateLine` | appends a node to the free list of the line pool and initialises it with SparkLine_Init; called by SparkEffect_Alloc |
| `80170FBC` | `SparkLineMgr_Release` | unlinks the given node from the active list (+0x68, count +0x70) and appends it to the free list (+0xD8, count +0xE0); returns 1 if found; called by SparkEffect_Update |
| `8017104C` | `SparkLineMgr_Activate` | moves the given node from the free list to the active list and stores its two end points (+0x18, +0x24); called by SparkEffect_Emit |
| `8017110C` | `MdlEffect_Register` | appends r3 to the 64-entry MdlData registry lbl_803DAE0C (count lbl_804D8E40, ignored when full); called by the per-area MdlEffect setup functions |
| `801711C4` | `MdlEffectMgr_Init` | Effect_InitAll on block +0x3B0: news two J3DDrawBuf objects (+0, +4), clears the registry lbl_803DAE0C, runs the per-area setup from the table at lbl_80383FE0 indexed by lbl_804D80C8, builds the MdlDataGeneral list (fn_80173BE0) and registers it, then creates  |
| `80171484` | `MdlEffectMgr_UpdateAll` | Effect_UpdateAll on block +0x3B0: calls slot 3 (Update) of every MdlData in the registry lbl_803DAE0C |
| `801714F0` | `MdlEffectMgr_DrawBuf0` | sets up the J3D GX state and a GX light, then J3DDrawBuf_Draw and J3DDrawBuf_Clear on draw buffer +0; reached from the frame draw fn_8000BB98 through fn_80162AC0 |
| `8017166C` | `MdlEffectMgr_DrawBuf1` | same light setup, then J3DDrawBuf_Draw and J3DDrawBuf_Clear on draw buffer +4; reached through fn_80162AE8 |
| `80171768` | `MdlEffectMgr_StopAll` | called by Effect_StopAll: calls slot 7 (StopAll) of every registered MdlData |
| `801717D4` | `MdlEffectMgr_StartAll` | called by Effect_StartAll: calls slot 8 (StartAll) of every registered MdlData |
| `80171840` | `MdlEffectMgr_Destroy` | Effect_DestroyAll on block +0x3B0: deletes both J3DDrawBufs, destroys the solid heap, frees the MdlDataGeneral list (fn_80173CA8) and runs the per-area teardown from lbl_80384018[lbl_804D80C8] |
| `801718B8` | `MdlEffectMgr_Spawn` | method on the model-effect manager (lbl_803DA8B0 = effect block +0x3B0): finds the registered MdlData whose id word matches r4 in the 64-entry registry lbl_803DAE0C, calls its slot 6 to get an instance, sets scale (instance slot 5, 1.0), copies the matrix r5 i |
| `80171AE4` | `MdlEffectBase_SetPos` | MdlEffectBase vtable slot 4 shared by all Mdl* instances: builds an identity-rotation translation matrix from the vector argument and copies it to the instance model matrix (model +0x1C) |
| `80171B54` | `MdlEffect_Spawn` | same as MdlEffectMgr_Spawn without the manager argument: (id, mtx) -> registry lookup in lbl_803DAE0C, MdlData slot 6, instance slot 5 with 1.0 scale, matrix copy, in-use bit; 12 callers (AGeMinigame1_OpenGate, cobweb spawner ...) |
| `80171C20` | `MdlEffect_SpawnAtPos` | builds an identity-rotation translation matrix from the position r4 and calls MdlEffectMgr_Spawn(lbl_803DA8B0, id r3, mtx); used by PEEventEffectMgr_CreateForTool/Update and EnThought_ShowAttachedNormal |
| `8017259C` | `MdlEffectBase_SetScale` | MdlEffectBase vtable slot 5 shared by all Mdl* instances: copies the vector argument to model +0x10..+0x18; MdlEffect_Spawn calls it with (1.0, 1.0, 1.0) before placing a new instance |
| `8017271C` | `MdlRiver_Reset` | MdlRiver vtable slot 17 (reset slot): flag byte +8 = 6, clears +0xC/+0x10 |
| `80172D20` | `MdlCosmosBridge_Reset` | MdlCosmosBridge vtable slot 17 (the reset slot the GetInstance/acquire slots call): sets the flag byte +8 to 6 and clears +0xC |
| `80172D34` | `MdlCrystal_Reset` | MdlCrystal vtable slot 17 (reset slot called by MdlDataCrystal_GetInstance): flag byte +8 = 6, clears +0xC and +0x10..+0x18 |
| `80172D68` | `MdlKekkai_Reset` | MdlKekkai vtable slot 17 (reset slot called by MdlDataKekkai_GetInstance): flag byte +8 = 6, +0xC = 0.0, +0x14 = 1.0 |
| `80173A40` | `MdlDataGeneral_CreateInstances` | allocates the 0x24-byte MdlGeneral instance array (MdlGeneral_Ctor/Dtor) and its buffers; called by fn_80173BE0 |
| `80173BE0` | `MdlDataGeneral_CreateList` | called by MdlEffectMgr_Init: reads the per-area count from lbl_80384B34, allocates that many 0x28-byte MdlDataGeneral objects (ctor fn_80173EA0, MdlDataGeneral_Dtor) and loads each (MdlDataGeneral_CreateInstances) |
| `80173CA8` | `MdlDataGeneral_DestroyList` | called by MdlEffectMgr_Destroy: frees every MdlDataGeneral's buffers and instance arrays (MdlGeneral_Dtor) and then the list itself (MdlDataGeneral_Dtor) |
| `80173EA0` | `MdlDataGeneral_Ctor` | element constructor passed by MdlDataGeneral_CreateList: stores __vt__17MdlDataEffectBase then __vt__14MdlDataGeneral at +4 |
| `801743D8` | `MdlDataPeObakeP_CreatePool` | allocates the 0x1C-byte MdlPeObakeP instance array (MdlPeObakeP_Ctor/Dtor) through the pool builder; called by the area setups MdlEffectArea_SetupPeObakeP/MdlEffectArea_SetupScene2/MdlEffectArea_SetupScene9 |
| `80174488` | `MdlDataPeObakeP_DestroyPool` | frees the MdlPeObakeP instance array (array destroy with MdlPeObakeP_Dtor); called by the area teardowns |
| `80175220` | `MdlDataCobweb_CreatePool` | allocates the 0x2C-byte MdlCobweb instance array (MdlCobweb_Ctor/Dtor); called by the area setup MdlEffectArea_SetupScene2 |
| `801752D4` | `MdlDataCobweb_DestroyPool` | frees the MdlCobweb instance array (MdlCobweb_Dtor); called by the area teardown MdlEffectArea_TeardownScene2 |
| `80175308` | `MdlCobwebMgr_Init` | called by Effect_InitAll with the MdlCobwebMgr object lbl_803DABE0 (vtable __vt__12MdlCobwebMgr set by StaticInit_MdlEffectData): allocates ten 0x10-byte cobweb records (ctor MdlCobwebRec_Ctor) and links them into its free list |
| `801754DC` | `MdlCobwebMgr_Destroy` | called by Effect_DestroyAll with lbl_803DABE0: frees the cobweb record array built by MdlCobwebMgr_Init (dtor MdlCobwebRec_Dtor) |
| `8017555C` | `MdlCobwebMgr_CreateForTool` | MdlCobwebMgr vtable slot 3 (the CreateForTool slot of PECandleMgr/PEFirepMgr): for tool entries whose "name" is "net" reads pos_x/y/z and dir_x/y/z, builds a matrix (Mtx_MakeRT_S16) and spawns a cobweb via MdlCobweb_SpawnAtMtx |
| `8017581C` | `MdlCobwebMgr_RemoveForTool` | MdlCobwebMgr vtable slot 4 (RemoveForTool slot): for a "net" tool entry finds the matching cobweb record, calls its effect's slot 10 and returns the record to the free list |
| `80175938` | `MdlCobwebMgr_PlayNamed` | MdlCobwebMgr vtable slot 5 (PlayNamed slot of PECandleMgr/PEEventEffectMgr): stub returning 0 |
| `80175940` | `MdlCobweb_SpawnAtMtx` | spawns MdlEffect id 0x2B (MdlEffect_Spawn), dynamic-casts the result to MdlCobweb and copies the given matrix into its model; called by MdlCobwebMgr_CreateForTool |
| `80175A1C` | `MdlCobweb_Reset` | MdlCobweb vtable slot 17 (reset slot): flag byte +8 = 6, clears +0x14, +0x18 = 1.0, +0x1C = 1 |
| `80175AFC` | `MdlDataCrystal_Init` | called by the area setup MdlEffectArea_SetupScene2 on the MdlDataCrystal object at lbl_803DAB40+0x120 (constructed with __vt__14MdlDataCrystal by StaticInit_MdlEffectData): resets the embedded instance (slot 17) and stores id 0xA at +0 |
| `80175B40` | `MdlDataCrystal_GetInstance` | MdlDataCrystal vtable slot 6 (instance-acquire slot used by MdlEffect_Spawn): resets the embedded instance at +8 (slot 17), then emits Effect_EmitById(0x46) and plays sound 0x18C3 at the spawn position |
| `80176980` | `MdlDataKekkai_GetInstance` | MdlDataKekkai vtable slot 6 (instance-acquire slot used by MdlEffect_Spawn): resets the embedded instance at +8 through its slot 17 and returns it |
| `80176A30` | `MdlDataCosmosBridge_GetInstance` | MdlDataCosmosBridge vtable slot 6 (the slot MdlEffect_Spawn calls to obtain an instance; FindFreeInstance in pooled classes): resets the single embedded instance at +8 through its slot 17 and returns it |
| `8017718C` | `MdlDataIcicles_CreatePool` | allocates a 0x1C-byte MdlIcicle instance array (MdlIcicle_Ctor/Dtor) and stores its parameters; called twice by the area setup MdlEffectArea_SetupScene2 for the objects at +0x1C4 and +0x1EC |
| `801776EC` | `MdlDataIcicles_FindFreeInstance` | MdlDataIcicles vtable slot 6: scans the 0x1C-byte instances at +8 (count +0x10) for one with the in-use bit 0 and bit 3 of +8 clear, like MdlDataCobweb_FindFreeInstance |
| `80177B74` | `MdlDataIceBarrier_GetInstance` | MdlDataIceBarrier vtable slot 6 (instance-acquire slot used by MdlEffect_Spawn): resets the embedded instance at +8 through its slot 17 and returns it |
| `8017C528` | `khEnElement_EnterNop_S02` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `8017CE8C` | `khEnElement_EnterNop_S04` | State 0x4 enter handler: returns 1 immediately (does nothing). |
| `8017D2B8` | `khGenElement_ExecNop_S00` | State 0x0 exec handler: returns 1 immediately (does nothing). |
| `8017D2C0` | `khGenElement_EnterNop` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `8017D2C8` | `khGenElement_ExecNop_S01` | State 0x1 exec handler: returns 1 immediately (does nothing). |
| `8017D5F4` | `khEnElFire_ExecUseBase_S00` | State 0x0 exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017D670` | `khEnElFire_ExecUseBase_S04` | State 0x4 exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017D8A8` | `khGenElFire_EnterUseBase` | State 0x0 enter handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017E88C` | `khEnElIce_ExecUseBase_S00` | State 0x0 exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017E904` | `khEnElIce_ExecUseBase_S04` | State 0x4 exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017EB04` | `khGenElIce_EnterUseBase` | State 0x0 enter handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017F2F0` | `khEnElWater_ExecUseBase_S00` | State 0x0 exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017F368` | `khEnElWater_ExecUseBase_S04` | State 0x4 exec handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `8017F510` | `khGenElWater_EnterUseBase` | State 0x0 enter handler: returns 0 immediately so the dispatcher falls back to the base class handler. |
| `80180ED0` | `khGenElDoorBase_ExecNop` | State 0x0 exec handler: returns 1 immediately (does nothing). |
| `80180ED8` | `khGenElDoorBase_EnterNop` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `801814DC` | `khEnStar_ExecGotoSt2` | State 0x0 exec handler: only calls EnemyStrategy_SetNextState(2) on the strategy at +0x64. |
| `801816F0` | `khEnStar_EnterNop_S03` | State 0x3 enter handler: returns 1 immediately (does nothing). |
| `80181EC4` | `khEnStar_EnterNop_S07` | State 0x7 enter handler: returns 1 immediately (does nothing). |
| `80181ECC` | `khEnStar_ExecNop` | State 0x7 exec handler: returns 1 immediately (does nothing). |
| `801823A8` | `khGenStar_ExecSelectStartByEvtFlags` | State 0x0 exec handler: goes to state 4 if EvtScr flag 0x32 is set, else to state 1 if flag 0x31 is set. |
| `8018241C` | `khGenStar_EnterNop_S01` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `8018250C` | `khGenStar_EnterNop_S02` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `80182AD0` | `khGenStar_EnterNop_S04` | State 0x4 enter handler: returns 1 immediately (does nothing). |
| `80182AD8` | `khGenStar_ExecSpawnEffectOnce` | State 0x4 exec handler: if +0x1C is empty spawns MdlEffect 0x22 at a fixed position via MdlEffect_SpawnAtPos, stores it at +0x1C and plays sound 0x18B1 via fn_8018A1E0. |
| `801831D8` | `khEnDemoTelesa_EnterNop_S01` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `8018348C` | `khEnDemoTelesa_EnterNop_S02` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `80183974` | `khGenDemoTelesa_ExecNop_S00` | State 0x0 exec handler: returns 1 immediately (does nothing). |
| `8018397C` | `khGenDemoTelesa_EnterNop_S02` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `80183A14` | `khGenDemoTelesa_EnterNop_S01` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `80183CD0` | `khGenDemoTelesa_EnterNop_S103` | State 0x103 enter handler: returns 1 immediately (does nothing). |
| `80183CD8` | `khGenDemoTelesa_ExecNop_S103` | State 0x103 exec handler: returns 1 immediately (does nothing). |
| `80183D44` | `khGenDemoTelesa_ExecWaitThenGotoSt2` | State 0x104 exec handler: sets next state 2 once the state frame counter reaches 150. |
| `8018424C` | `khEnDemoTelesa2_EnterNop` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `80184994` | `khEnDemoTelesa2_EnterStopMoving` | State 0x6 enter handler: calls Character_SetVelocity with the zero vector lbl_8021DA40 and returns 1. |
| `801849C8` | `khEnDemoTelesa2_ExecWaitThenGotoQueuedSt` | State 0x6 exec handler: after +0x1AE frames sets next state 2/3/4/5 chosen by bits 0x2/0x4/0x8/0x20 of +0x1AF, which the other states fill in before entering state 6. |
| `80184C78` | `khGenDemoTelesa2_ExecNop` | State 0x0 exec handler: returns 1 immediately (does nothing). |
| `80184C80` | `khGenDemoTelesa2_EnterNop_S02` | State 0x2 enter handler: returns 1 immediately (does nothing). |
| `80184CCC` | `khGenDemoTelesa2_EnterNop_S01` | State 0x1 enter handler: returns 1 immediately (does nothing). |
| `801857D8` | `khEnGoldRat_ExecNop` | State 0x8 exec handler: returns 1 immediately (does nothing). |
| `80186A34` | `SaveData_Dtor` | destructor that StaticInit_SaveFile registers (__register_global_object) for each save image: destroys the block at +0xB1C and the 3x0x3B0 SaveSlot array at +0xC (SaveSlot_Dtor), operator delete when the flag is set |
| `80186B40` | `Gallery_Init` | boot-time (fn_8000C078) loader that refers to /Nakamura/gallery.bin, /keyd/oba.key, /posd/gal.pos, /posd/zoom.pos, the /mdld/obaNNge*.mdl portrait models, /misc/up_kabe, up_kupa and kage_0..3 models, and emits the richroom_kira.pcr/star4_i.bti particle kept in |
| `80187010` | `Gallery_Exit` | Empty function called from SceneMainGame_Exit next to the other Gallery teardown calls. |
| `80187014` | `Gallery_UpdateSparkle` | SceneMainGame_Update helper: when the room at the fixed gallery position (lbl_80389A68) is player 0's current room and fn_8001CED0 returns 0xFF it calls virtual +0x18 on the richroom_kira emitter that Gallery_Init stored in lbl_804D8E9C, otherwise virtual +0x1 |
| `8018721C` | `UpModel_Draw` | SceneMainGame_Draw helper: sets a perspective camera and a GX spot light, then draws the close-up model(s) chosen by UpModel_Load (lbl_804D8E8C, lbl_804D8E90/lbl_804D8E88) in Opa and Xlu passes |
| `8018766C` | `Gallery_DrawPortraits` | loops over the 0x17 gallery portrait models (gallery data lbl_803EF360), filters by the room flag (fn_8001CED0 == 0xFF or not, chosen by the argument), builds their matrices and draws them with Mdl_DrawOpa/Mdl_DrawXlu, then the shadow model at +0x1234 |
| `80187BAC` | `ObjArc_ClearAllSlots` | calls ObjArc_ClearSlot for slot indices 0..0x105 (all 262 ObjArc_SlotTable slots); called by SceneMainGame_Exit |
| `80187BE8` | `ObjArc_ClearSlot` | clears one 0x40-byte ObjArc_SlotTable slot: deletes the objects in the +0x18/+0x1C array through their virtual destructor and zeroes the archive pointer (+4), geb (+0xC) and the txp/pth/... pointer arrays; called by CharArc_Unload |
| `801884A0` | `KeyLink_GetTxpIndex` | returns word +0x4 of the 0x18-byte KeyLink_ByChar[char] record for key n; Character_ApplyAction passes the result to ObjArc_GetTxp |
| `801884C4` | `KeyLink_GetPthIndex` | returns word +0x8 of the KeyLink_ByChar[char] record for key n; its caller fn_800F405C passes the result to ObjArc_GetPth |
| `801884E8` | `KeyLink_GetTmbIndex` | returns word +0xC of the KeyLink_ByChar[char] record for key n; Tmb_GetValue/Tmb_GetPeak pass the result to ObjArc_GetTmb |
| `8018850C` | `KeyLink_GetClkIndex` | returns word +0x10 of the KeyLink_ByChar[char] record for key n; Character_ApplyAction passes the result to ObjArc_GetClk |
| `80188530` | `KeyLink_GetBasIndex` | returns word +0x14 of the KeyLink_ByChar[char] record for key n; Character_ApplyAction passes the result to ObjArc_GetBas |
| `80188554` | `StaticInit_JAAMain` | Static initializer that runs base ctor fn_8018E680 on lbl_803F00F8 and then stores __vt__7JAAMain at +8, constructing the global JAAMain object. |

</details>

### Round 4: enemy framework, state handlers, demo player (0x800C0000-0x80140000)

Descriptive names (ours). State tables were read with each dispatcher's own loop bound. State handlers with no action string follow the round-4 rules (Nop, UseBase after checking the dispatcher's fallback to the base class, GotoSt<n>, GotoSt<n>On<Cond>, WaitThenGotoSt<n>); states 0x100-0x107 keep their full id in the _S suffix. EnemyParam getters are named from the parameter-name strings they read. Strategy factory and container helpers, enemy thought timers, the enemy generator, the demo player and ATestData functions come from their fields, calls and callers.

252 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `800C09C0` | `EnThought_UpdateDespawnTimer` | per-frame step of EnThought_Update: when message 4 has armed the despawn flag +0x91C (EnThought_HandleMessageDefault stores the delay in +0x920), counts +0x920 down and calls EnThought_Despawn once it goes negative |
| `800C0A14` | `EnThought_TickMessageTimers` | per-frame step of EnThought_Update: decrements the five positive counters +0x908, +0x90C, +0x910, +0x918, +0x914 that EnThought_HandleMessageDefault sets for messages 2, 1, 0xD, 0xE and 0xF (and that queries 0x15..0x19 test for zero) |
| `800C0A7C` | `EnThought_UpdateStrategy` | per-frame step of EnThought_Update: unless the thought is being removed (+0x904/+0x91C), runs the temporary EnReplace strategy at +0x8EC armed by message 8 until it reaches state 0x100 (then resets the main strategy to state 0), otherwise calls the thought's virtua |
| `800C0C28` | `EnThought_GetScaledSpeed` | clamps f1 to [lbl_804DB698, lbl_804DB69C] and returns clamp * EnemyParam_GetSpeed(owner type) scaled by constants; callers are fly/move handlers (SaEnBat_EnterFly, EnBasicTsuri_Enteriribiri ...) |
| `800C0CAC` | `EnThought_GetEyesightRange` | returns EnemyParam_GetEyesight(owner type) converted to float and scaled by constants (same scaling as in EnThought_FindPlayerInEyesight); callers in AEnDog |
| `800C0D00` | `EnThought_GetMoveSpeed` | returns a float speed for mode r4 from the owner type's Enemy.prm: 0 EnemyParam_GetSpeed, 1 EnemyParam_GetSpeedUnseen, 2 EnemyParam_GetSpeedFight, converted to float and scaled by constants; 19 callers are move/dash state enter handlers |
| `800C0D98` | `EnThought_FindPlayerInEyesight` | EnManager_FindPlayerInRange from the owner Character position with range = constant + scaled EnemyParam_GetEyesight; returns -1 unless fn_800E7174(char pos, char +0xB4) succeeds; 19 callers (chase/find-player states) |
| `800C0E48` | `EnThought_FindPlayerInRange` | EnManager_FindPlayerInRange from the owner Character position with the caller's range, returning -1 unless fn_800E7174(char pos, char +0xB4) succeeds (same check as EnThought_FindPlayerInEyesight) |
| `800C0EBC` | `EnThought_Despawn` | if the thought was spawned by a generator (+0x810) removes it from that generator (EnemyGenerator_RemoveSpawned), then frees its slot with EnManager_ReleaseSlot; called by EnemyGenManager_RemoveGenerator and EnThought_UpdateDespawnTimer |
| `800C15E0` | `EnThought_Activate` | called by EnSlot_Activate: fetches the map attachments (fn_800E7698, fails -> 0), clears Character +0x40 flag bits, creates the default strategy (EnThought_CreateDefaultStrategy), sends message 7 to itself (EnThought_HandleMessageDefault), copies EnemyParam_Ge |
| `800C17EC` | `EnThought_Deactivate` | called by EnSlot_Release when a slot is freed: destroys the current strategy at +0x800, releases the helper/effect objects at +0x81C/+0x820/+0x824 and the +0x828 list, frees attached characters (fn_800C1D10 -> EnManager_ReleaseSlot) and stops the owner's sound |
| `800C19CC` | `EnThought_CreateStrategy` | destroys the current strategy (+0x800), placement-creates factory entry id (StrategyFactory_GetEntry) into the thought's 0x800-byte buffer, stores it at +0x800 and calls the thought's virtual slot 4 (EnZako_ResetStrategyState in EnZako); only caller EnManager_ |
| `800C1A60` | `EnThought_CreateDefaultStrategy` | same create sequence as EnThought_CreateStrategy but takes the factory id from the per-type ObjType_CallbackTable word 0 (fn_800DAC14) and uses the IncludeStrategy buffer helpers fn_800C1B94/fn_800C1B9C; only caller EnThought_Activate |
| `800C1B8C` | `EnThought_GetStrategy` | returns the current strategy pointer at +0x800 (the IncludeStrategy slot); callers EnThought_Ctor, its destructor and EnThought_CreateStrategy |
| `800C1B94` | `IncludeStrategy_GetBufferSize` | returns 0x800, the size of the in-object strategy buffer passed to the factory create function by EnThought_CreateDefaultStrategy |
| `800C1B9C` | `IncludeStrategy_GetBuffer` | empty body that returns this unchanged in r3: the in-object strategy buffer (offset 0) passed to the factory create function by EnThought_CreateDefaultStrategy |
| `800C1BA0` | `IncludeStrategy_ClearStrategy` | stores 0 to the strategy pointer +0x800 after its destructor ran; only caller EnThought_CreateDefaultStrategy |
| `800C1BAC` | `IncludeStrategy_GetStrategy` | returns the strategy pointer at +0x800; used on generators by EnemyGenManager_CreateGenerator and by EnThought_CreateDefaultStrategy |
| `800C2224` | `StrategyFactory_GetEntry` | returns &lbl_80365A60[id]: the strategy factory table whose words are the *_Create placement constructors (0 EnNoMove_Create, 1 EnemyTypicalStrategy_Create, 2 EnChase_Create, 0x7F CondAlwaysTrue_Create ...); callers call word 0 with (buffer, size) |
| `800C23BC` | `EnemyStrategyDecorator_PushSubStrategy` | stores the given strategy as the decorator's sub-strategy at +0x14 and returns 1, or returns 0 if one is already running; EnemyStrategyDecorator_Update runs +0x14 and clears it with the result in +0x18; only caller fn_800C6A28 (EnemyTypicalStrategy vtable slot |
| `800C2500` | `EnemyGenerator_Reset` | clears the generator fields +0x808/+0x80C/+0x810, detaches its ToolData at +0x818, clears +0x85C/+0x870, destroys the current strategy (IncludeStrategy_DestroyStrategy) and clears +0x860; only caller EnemyGenerator_Ctor |
| `800C25F0` | `EnemyGenerator_SpawnOne` | reads "max_enemy"/"max_enemy_once" from the generator entry, checks the room (Room_FindAtPos/fn_80018D78) and type bits, spawns a character through EnManager_SpawnCharacter and records its thought in the spawned list (EnGenSpawnList_Push); used by TestGenerato |
| `800C287C` | `EnemyGenerator_RemoveSpawned` | finds the given thought (dynamic cast) in the generator's spawned list at +0x820 (count +0x85C), erases it (fn_800C3258) and forwards an event {0, thought} to the generator strategy's observer Dispatch (vtable +0x8); only caller EnThought_Despawn |
| `800C2F44` | `EnemyGenManager_Update` | when the manager is enabled (byte +0x8) walks its 20 generator records of 0x874 bytes (+0x4): for each with a strategy, clears +0x860 when fn_800E7174(+0x864, -1) fails, then calls the strategy's Update (vtable +0x10); only caller fn_800BB12C |
| `800C31DC` | `EnemyGenerator_GetStrategy` | returns the IncludeStrategy pointer at +0x800 of a generator; only caller EnemyGenManager_CreateGenerator |
| `800C31F0` | `EnGenSpawnList_Clear` | stores 0 to the list count at +0x3C; called by EnemyGenerator_Ctor |
| `800C323C` | `EnGenSpawnList_Push` | appends a word to the list whose count is at +0x3C (stored at this + 4*count, count++); used by EnemyGenerator_SpawnOne on the generator's spawned-thought list at +0x820 |
| `800C3258` | `EnGenSpawnList_Erase` | removes the element at the given pointer by shifting the later words down and decrementing the count at +0x3C; used by EnemyGenerator_RemoveSpawned |
| `800C3430` | `TestGenerator_EnterNop_S00` | enter handler of state 0x0 in the TestGenerator state table (8035A7C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C3460` | `TestGenerator_EnterNop_S01` | enter handler of state 0x1 in the TestGenerator state table (8035A7C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C3468` | `TestGenerator_ExecNop_S01` | exec handler of state 0x1 in the TestGenerator state table (8035A7C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C3470` | `TestGenerator_EnterNop_S02` | enter handler of state 0x2 in the TestGenerator state table (8035A7C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C3478` | `TestGenerator_ExecNop_S02` | exec handler of state 0x2 in the TestGenerator state table (8035A7C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C3480` | `TestGenerator_EnterNop_S104` | enter handler of state 0x104 in the TestGenerator state table (8035A7C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C3B0C` | `TelesaManager_EnterNop` | enter handler of state 0x1 in the TelesaManager state table (8035A994); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C417C` | `TelesaManager_LoadTelesaEntries` | looks up the "telesa" map tool data and, for every entry, builds a record (fn_800C4454 -> TelesaRecord_Init) and appends it to the list at +0x18 (TelesaRecordList_Push); then a second pass with the flag from fn_800C432C; called from the TelesaManager state-0 e |
| `800C44A8` | `TelesaRecord_Init` | fills a 0xC-byte TelesaManager record: entry index +0x5 and flag +0x4 from the arguments, flag +0x1 from fn_800C45D4, hp +0x6 from "str_hp" (TelesaRecord_GetStrHp) and room byte +0x0 from the entry's "init_room"; skipped when fn_800C4564 is true |
| `800C4658` | `TelesaRecord_GetStrHp` | returns the int "str_hp" of the record's "telesa" map entry (TelesaRecord_GetMapEntry + ToolData_GetInt, default 0); only caller TelesaRecord_Init, which stores it as the record's s16 +0x6 |
| `800C4E3C` | `TelesaRecord_GetMapEntry` | fills an 8-byte tool-data reference with Mission_FindToolData("telesa") and the record's entry index (signed byte +0x5); used by TelesaRecord_GetStrHp and SaEnTelesa_EnterAppear |
| `800C5108` | `TelesaRecordList_Push` | appends a 0xC-byte record (copied as three words) to the array whose count is at +0x5A0; only caller TelesaManager_LoadTelesaEntries (on manager+0x18) |
| `800C5254` | `EnPet_EnterNop_S00` | enter handler of state 0x0 in the EnPet state table (8035ABB8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C5610` | `EnPet_EnterNop_S01` | enter handler of state 0x1 in the EnPet state table (8035ABB8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C5804` | `EnPet_EnterNop_S02` | enter handler of state 0x2 in the EnPet state table (8035ABB8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C5E60` | `EnHeyMask_EnterGotoSt1` | enter handler of state 0x0 in the EnHeyMask state table (8035AD38); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800C5E88` | `EnHeyMask_ExecNop` | exec handler of state 0x0 in the EnHeyMask state table (8035AD38); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C6170` | `EnHeyMask_EnterNop` | enter handler of state 0x5 in the EnHeyMask state table (8035AD38); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800C8690` | `EnGhostA_ExecGotoStBOnSubResult102` | exec handler of state 0x7 in the EnGhostA state table (8035B3D0); only switches to state 0xB (EnemyStrategy_SetNextState) when the decorator's finished-sub-strategy result at +0x18 (written by EnemyStrategyDecorator_Update) is 0x102 |
| `800C89A0` | `EnGhostA_EnterGotoStA` | enter handler of state 0xB in the EnGhostA state table (8035B3D0); only calls EnemyStrategy_SetNextState(this, 0xA) and returns 0 |
| `800C89C8` | `EnGhostA_ExecNop` | exec handler of state 0xB in the EnGhostA state table (8035B3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800CA410` | `EnHeypo_ExecUseBase` | exec handler of state 0x0 in the EnHeypo state table (8035BD38); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_ExecState |
| `800CA418` | `EnHeypo_EnterUseBase_S04` | enter handler of state 0x4 in the EnHeypo state table (8035BD38); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_EnterState |
| `800CA444` | `EnHeypo_EnterUseBase_S0A` | enter handler of state 0xA in the EnHeypo state table (8035BD38); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_EnterState |
| `800CBFC0` | `EnPianist_ExecGotoSt4OnSubResult102` | exec handler of state 0x6 in the EnPianist state table (8035C4D8); only switches to state 0x4 when the finished-sub-strategy result +0x18 (EnemyStrategyDecorator_Update) is 0x102 |
| `800CBFF8` | `EnPianist_EnterStartReplace` | enter handler of state 0x7 in the EnPianist state table; copies the owner thought/character (+0x4/+0x8) into the EnReplace member at +0x1C8 (vtable __vt__9EnReplace stored there by EnPianist_Ctor) and sets that member's next state to 0 |
| `800CC188` | `EnPianist_EnterNop_S104` | enter handler of state 0x104 in the EnPianist state table (8035C4D8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800CC1EC` | `EnPianist_EnterNop_S103` | enter handler of state 0x103 in the EnPianist state table (8035C4D8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800CC1F4` | `EnPianist_ExecNop` | exec handler of state 0x103 in the EnPianist state table (8035C4D8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800CCDB0` | `EnPianist_StartPlayThunk` | This-adjusting thunk (subi r3,r3,0x1C then b EnPianist_StartPlay) installed in __vt__9EnPianist slot 24. |
| `800CCFD8` | `EnThrowUp_EnterNop_S01` | enter handler of state 0x1 in the EnThrowUp state table (8035C9C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800CD1EC` | `EnThrowUp_EnterNop_S02` | enter handler of state 0x2 in the EnThrowUp state table (8035C9C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800CD75C` | `EnHirahira_EnterNop` | enter handler of state 0x0 in the EnHirahira state table (8035CA4C); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800CEEE4` | `EnKarakuri_ExecGotoSt4OnAction1` | exec handler of state 0x3 in the EnKarakuri state table (8035D048); switches to state 0x4 once the owner Character's current action index (+0xC4, written by Character_SetAction) is 1 |
| `800CF0F0` | `EnKarakuri_ExecGotoSt6OnSubResult102` | exec handler of state 0x5 in the EnKarakuri state table; only switches to state 0x6 when the finished-sub-strategy result +0x18 (EnemyStrategyDecorator_Update) is 0x102 |
| `800CF1CC` | `EnKarakuri_EnterStartReplace` | enter handler of state 0x7 in the EnKarakuri state table; copies the owner thought/character into the EnReplace member at +0x260 (constructed by EnKarakuri_Ctor) and sets its next state to 0 |
| `800CFECC` | `EnItem_ExecRunSub8CThenGotoSt3` | exec handler of state 0x2 in the EnItem state table (8035D420); calls Update (vtable +0x10) of the sub-strategy pointer +0x8C and switches to state 0x3 once that sub-strategy's state (+0xE) is 0x100 (finished) |
| `800D2FA0` | `Color_SetRGBA` | stores four bytes r4..r7 at +0..+3 of the destination; used by EnemyParam_Ctor and the param static initialisers to fill colour defaults (mBrightColor/mAmbColor) |
| `800D2FB4` | `EnKey_SendDoorNoToPlayerThunk` | This-adjusting thunk (subi r3,r3,0x14 then b EnKey_SendDoorNoToPlayer) installed in __vt__5EnKey slot 14. |
| `800D2FBC` | `EnKey_DtorThunk` | This-adjusting thunk (subi r3,r3,0x148 then b EnKey_Dtor) installed in __vt__5EnKey slot 39. |
| `800D2FC4` | `EnMarioItem_DtorThunk` | This-adjusting thunk (subi r3,r3,0x148 then b EnMarioItem_Dtor) installed in __vt__11EnMarioItem slot 39. |
| `800D2FCC` | `EnNegativeItem_DtorThunk` | This-adjusting thunk (subi r3,r3,0x148 then b EnNegativeItem_Dtor) installed in __vt__14EnNegativeItem slot 39. |
| `800D2FEC` | `EnPearl_DtorThunk` | This-adjusting thunk (subi r3,r3,0x148 then b EnPearl_Dtor) installed in __vt__7EnPearl slot 39. |
| `800D2FF4` | `EnGold_DtorThunk` | This-adjusting thunk (subi r3,r3,0x148 then b EnGold_Dtor) installed in __vt__6EnGold slot 39. |
| `800D301C` | `EnCrown_DtorThunk` | This-adjusting thunk (subi r3,r3,0x148 then b EnCrown_Dtor) installed in __vt__7EnCrown slot 39. |
| `800D3428` | `EnRandomMove_EnterNop_S00` | enter handler of state 0x0 in the EnRandomMove state table (8035E458); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D3474` | `EnRandomMove_EnterNop_S01` | enter handler of state 0x1 in the EnRandomMove state table (8035E458); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D3590` | `EnRandomMove_EnterNop_S02` | enter handler of state 0x2 in the EnRandomMove state table (8035E458); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D3EE8` | `EnTopoo2_ExecUseBase_S08` | exec handler of state 0x8 in the EnTopoo2 state table (8035E5C0); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_ExecState |
| `800D3F0C` | `EnTopoo2_ExecUseBase_S09` | exec handler of state 0x9 in the EnTopoo2 state table (8035E5C0); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_ExecState |
| `800D4184` | `EnTopoo3_ExecUseBase_S08` | exec handler of state 0x8 in the EnTopoo3 state table (8035E65C); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_ExecState |
| `800D41A8` | `EnTopoo3_ExecUseBase_S09` | exec handler of state 0x9 in the EnTopoo3 state table (8035E65C); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_ExecState |
| `800D455C` | `EnFrightenBase_EnterNop` | enter handler of state 0x0 in the EnFrightenBase state table (8035EC80); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D4FA0` | `EnReplace_EnterNop_S01` | enter handler of state 0x1 in the EnReplace state table (8035EFD0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D5000` | `EnReplace_EnterNop_S100` | enter handler of state 0x100 in the EnReplace state table (8035EFD0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D5008` | `EnReplace_ExecNop` | exec handler of state 0x100 in the EnReplace state table (8035EFD0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D8128` | `EnAtkEscape_EnterNop_S02` | enter handler of state 0x2 in the EnAtkEscape state table (803601A8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D8358` | `EnAtkEscape_EnterNop_S03` | enter handler of state 0x3 in the EnAtkEscape state table (803601A8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D9190` | `EnAppear_EnterNop` | enter handler of state 0x0 in the EnAppear state table (80360718); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D94D8` | `EnAppearAlpha_EnterNop` | enter handler of state 0x1 in the EnAppearAlpha state table (80360790); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D94E0` | `EnAppearAlpha_ExecWaitOpaqueThenFinish` | exec handler of state 0x1 in the EnAppearAlpha state table (80360790); switches to state 0x100 (finished) once the owner Character's alpha byte +0xE3 reaches 0xFF |
| `800D96CC` | `EnAppearInPair_EnterNop_S00` | enter handler of state 0x0 in the EnAppearInPair state table (803607F8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800D96FC` | `EnAppearInPair_EnterNop_S02` | enter handler of state 0x2 in the EnAppearInPair state table (803607F8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800DAD90` | `EnemyParam_GetLife` | returns the s32 value of the Enemy.prm parameter "mLife" (offset 0x1C) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyParam_Cto |
| `800DADA8` | `EnemyParam_GetHitDamage` | returns the s32 value of the Enemy.prm parameter "mHitDamage" (offset 0x30) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyPara |
| `800DADC0` | `EnemyParam_GetSpeed` | returns the s32 value of the Enemy.prm parameter "mSpeed" (offset 0x44) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyParam_Ct |
| `800DADD8` | `EnemyParam_GetSpeedUnseen` | returns the s32 value of the Enemy.prm parameter "mSpeedUnseen" (offset 0x58) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyPa |
| `800DADF0` | `EnemyParam_GetSpeedFight` | returns the s32 value of the Enemy.prm parameter "mSpeedFight" (offset 0x6C) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyPar |
| `800DAE08` | `EnemyParam_GetEyesight` | returns the s32 value of the Enemy.prm parameter "mEyesight" (offset 0x80) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyParam |
| `800DAE20` | `EnemyParam_GetLightBindFrame` | returns the s32 value of the Enemy.prm parameter "mLightBindFrame" (offset 0x94) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in Enem |
| `800DAE38` | `EnemyParam_GetMinLightBindRange` | returns the f32 value of the Enemy.prm parameter "mMinLightBindRange" (offset 0xA8) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in E |
| `800DAE50` | `EnemyParam_GetMaxLightBindRange` | returns the f32 value of the Enemy.prm parameter "mMaxLightBindRange" (offset 0xBC) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in E |
| `800DAE68` | `EnemyParam_GetPointerRange` | returns the f32 value of the Enemy.prm parameter "mPointerRange" (offset 0x1E8) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in Enemy |
| `800DAE80` | `EnemyParam_GetNumAtkKarakai` | returns the s32 value of the Enemy.prm parameter "mNumAtkKarakai" (offset 0xD0) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in Enemy |
| `800DAE98` | `EnemyParam_GetNumAtkOrooro` | returns the s32 value of the Enemy.prm parameter "mNumAtkOrooro" (offset 0xE4) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyP |
| `800DAEB0` | `EnemyParam_GetHikiPower` | returns the f32 value of the Enemy.prm parameter "mHikiPower" (offset 0xF8) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyPara |
| `800DAEC8` | `EnemyParam_GetEffectiveDeg` | returns the f32 value of the Enemy.prm parameter "mEffectiveDeg" (offset 0x10C) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in Enemy |
| `800DAEE0` | `EnemyParam_GetTsuriHeight` | returns the f32 value of the Enemy.prm parameter "mTsuriHeight" (offset 0x120) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyP |
| `800DAEF8` | `EnemyParam_GetActAfterAttackSu` | returns the s32 value of the Enemy.prm parameter "mActAfterAttackSu" (offset 0x15C) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in E |
| `800DAF10` | `EnemyParam_GetActAfterAttackFa` | returns the s32 value of the Enemy.prm parameter "mActAfterAttackFa" (offset 0x170) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in E |
| `800DAF28` | `EnemyParam_GetNormalItemTblId` | returns the s32 value of the Enemy.prm parameter "mNormalItemTblId" (offset 0x1C0) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in En |
| `800DAF40` | `EnemyParam_GetTsuriItemTblId` | returns the s32 value of the Enemy.prm parameter "mTsuriItemTblId" (offset 0x1D4) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in Ene |
| `800DAF58` | `EnemyParam_GetDisappearFrame` | returns the s32 value of the Enemy.prm parameter "mDisappearFrame" (offset 0x134) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in Ene |
| `800DAF70` | `EnemyParam_GetBrightColor` | returns the s32 value of the Enemy.prm parameter "mBrightColor" (offset 0x1FC) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyP |
| `800DAF98` | `EnemyParam_GetAmbColor` | returns the s32 value of the Enemy.prm parameter "mAmbColor" (offset 0x210) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyPara |
| `800DAFC0` | `EnemyParam_GetAttackPattern1` | returns the s32 value of the Enemy.prm parameter "mAttackPattern1" (offset 0x148) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in Ene |
| `800DAFD8` | `EnemyParam_GetTsuriType` | returns the s32 value of the Enemy.prm parameter "mTsuriType" (offset 0x184) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyPar |
| `800DAFF0` | `EnemyParam_GetElement` | returns the s32 value of the Enemy.prm parameter "mElement" (offset 0x198) from the 0x218-byte EnemyParam record of the given object type (EnTypesManager at 0x804D8C80, array at +4); the field offset matches the TParamT registered under that name in EnemyParam |
| `800DB008` | `EnemyParam_TestCheckBoxBit0` | returns bit 0 of the u16 "mCheckBox" value (record offset 0x1AC) of the per-type EnemyParam record (index*0x218 into the EnTypesManager array at 0x804D8C80+4; offsets from the TBaseParam_Init calls in EnemyParam_Ctor); only caller fn_800C005C |
| `800DB900` | `EnChase_EnterStartCircleMove` | enter handler of state 0x2 in the EnChase state table (80361134); copies the owner thought/character into the EnCircleMove member at +0x14 (vtable stored by EnChase_Ctor) and sets its next state to 0 |
| `800DBB04` | `EnLight_EnterNop` | enter handler of state 0x0 in the EnLight state table (803612D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800DDA5C` | `EnKansi_EnterNop` | enter handler of state 0x0 in the EnKansi state table (80361CC0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800DDB6C` | `EnKansi_ExecRunSub18ThenGotoSt2` | exec handler of state 0x1 in the EnKansi state table (80361CC0); calls Update (vtable +0x10) of the sub-strategy pointer +0x18 and switches to state 0x2 once its state is 0x100 (finished) |
| `800DEC68` | `EnAtkChakasuBase_EnterNop` | enter handler of state 0x0 in the EnAtkChakasuBase state table (80362388); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800DF29C` | `EnAtkActionBase_EnterNop` | enter handler of state 0x0 in the EnAtkActionBase state table (803624C0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800E0B44` | `EnBanana_DtorThunk` | This-adjusting thunk (subi r3,r3,0x54 then b EnBanana_Dtor) installed in __vt__8EnBanana slot 32. |
| `800E1BB4` | `EnAtkSpear_ExecUseBase` | exec handler of state 0x0 in the EnAtkSpear state table (80362FD4); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnAtkSpear_ExecState base table 80362EA8 |
| `800E1E18` | `EnAtkSpear2_ExecUseBase` | exec handler of state 0x0 in the EnAtkSpear2 state table (803630BC); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnAtkSpear2_ExecState base table 80362EA8 |
| `800E2DA4` | `EnAtkKarakuri_ExecUseBase` | exec handler of state 0x0 in the EnAtkKarakuri state table (803633E0); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnAtkKarakuri_ExecState base table 80362EA8 |
| `800E40B8` | `EnStrategyContainer_DestroyCurrent` | calls the virtual destructor (slot 2, arg -1) of the strategy at +0x180 and clears +0x180; only caller __dt__19EnStrategyContainerFv |
| `800E410C` | `EnStrategyContainer_Create` | destroys the strategy held at +0x180 (virtual dtor with -1), asks the container's own vtable (+0x184, slot 3) for a factory id for the key, placement-creates that strategy into the 0x180-byte buffer at +0 via StrategyFactory_GetEntry and stores/returns it at + |
| `800E41A0` | `EnTsuriStrategies_GetStrategyId` | EnTsuriStrategies vtable slot 3 (the id query used by EnStrategyContainer_Create): maps EnemyParam_GetTsuriType(type) 1..5 to factory ids 0x45/0x46/0x47/0x48/0xD (KtEnTsuriYoko/Kaiten/Koe/Tako_Create, EnBasicTsuri_Create), default 0x44 (KtEnTsuriKihon_Create) |
| `800E421C` | `EnAttackStrategies_GetStrategyId` | EnAttackStrategies vtable slot 3 (id query used by EnStrategyContainer_Create): maps EnemyParam_GetAttackPattern1(type) 0..15 through jumptable_803639D0 to strategy factory ids (default 6 = EnAtkPunch_Create) |
| `800E4334` | `EnCondStrategies_DestroyCurrent` | calls the virtual destructor of the condition strategy at +0x40 and clears it; only caller __dt__16EnCondStrategiesFv |
| `800E4388` | `EnCondStrategies_Create` | destroys the condition strategy at +0x40, maps the condition index with EnCondStrategies_GetStrategyId and placement-creates that factory entry into the 0x40-byte buffer at +0, storing/returning it at +0x40 |
| `800E4410` | `EnCondStrategies_GetStrategyId` | switch on a condition index 0..0x13 (jumptable_80363A10) returning strategy factory ids 0x7B.. (EnFindPlayerOnRail/Far/Near, CondAlwaysTrue_Create = 0x7F default, ..., CondEventFlagOff_Create = 0xB4); only caller EnCondStrategies_Create |
| `800E9B44` | `EnSlot_Update` | per-slot update: when the slot state +0x4 is 2 (active, set by EnSlot_Attach/EnSlot_Activate) calls EnThought_Update on the slot's EnThought (+0x0), which runs the thought's per-frame sub-steps |
| `800F5C34` | `AEnZakoBase_ExecNop` | exec handler of state 0x0 in the AEnZakoBase state table (803663C0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800F64B8` | `AEnKaguBase_ExecGotoSt1` | exec handler of state 0x0 in the AEnKaguBase state table (80366628); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800F6DE4` | `AEnBeamBase_ExecUseBase` | exec handler of state 0x1 in the AEnBeamBase state table (80366848); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnZakoBase_ExecState |
| `800F7780` | `AEnKiBase_EnterNop` | enter handler of state 0x4 in the AEnKiBase state table (80366B10); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800F7EEC` | `AEnKiSentak_EnterNop` | enter handler of state 0x3 in the AEnKiSentak state table (80366CC0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800F97D4` | `AEnBeam2_ExecUseBase_S02` | exec handler of state 0x2 in the AEnBeam2 state table (80367590); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnBeamBase_ExecState |
| `800F9828` | `AEnBeam2_ExecGotoSt2` | exec handler of state 0x3 in the AEnBeam2 state table (80367590); only calls EnemyStrategy_SetNextState(this+0x64 (its EnemyStrategy part), 0x2) and returns 0 |
| `800F98A0` | `AEnBeam2_ExecUseBase_S04` | exec handler of state 0x4 in the AEnBeam2 state table (80367590); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnBeamBase_ExecState |
| `800FA744` | `AEnNoMove1_ExecUseBase` | exec handler of state 0x0 in the AEnNoMove1 state table (80367970); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnKaguBase_ExecState |
| `800FA94C` | `AEnNoMove2_EnterUseBase` | enter handler of state 0x0 in the AEnNoMove2 state table (80367B68); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnKaguBase_EnterState |
| `800FAA24` | `AEnNoMove2_ExecUseBase` | exec handler of state 0x2 in the AEnNoMove2 state table (80367B68); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnKaguBase_ExecState |
| `800FD050` | `AEnAtUpper_EnterNop_S01` | enter handler of state 0x1 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FD694` | `AEnAtUpper_EnterNop_S05` | enter handler of state 0x5 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FD7D4` | `AEnAtUpper_EnterNop_S102` | enter handler of state 0x102 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FD7DC` | `AEnAtUpper_ExecNop_S102` | exec handler of state 0x102 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FD7E4` | `AEnAtUpper_EnterNop_S100` | enter handler of state 0x100 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FD7EC` | `AEnAtUpper_ExecNop_S100` | exec handler of state 0x100 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FD7F4` | `AEnAtUpper_EnterNop_S101` | enter handler of state 0x101 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FD7FC` | `AEnAtUpper_ExecNop_S101` | exec handler of state 0x101 in the AEnAtUpper state table (80368420); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FE010` | `AEnAtThrow_ExecGotoSt1` | exec handler of state 0x0 in the AEnAtThrow state table (80368838); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `800FE898` | `AEnAtThrow_EnterNop_S102` | enter handler of state 0x102 in the AEnAtThrow state table (80368838); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FE8A0` | `AEnAtThrow_ExecNop_S102` | exec handler of state 0x102 in the AEnAtThrow state table (80368838); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FE8A8` | `AEnAtThrow_EnterNop_S100` | enter handler of state 0x100 in the AEnAtThrow state table (80368838); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FE8B0` | `AEnAtThrow_ExecNop_S100` | exec handler of state 0x100 in the AEnAtThrow state table (80368838); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FE8B8` | `AEnAtThrow_EnterNop_S101` | enter handler of state 0x101 in the AEnAtThrow state table (80368838); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FE8C0` | `AEnAtThrow_ExecNop_S101` | exec handler of state 0x101 in the AEnAtThrow state table (80368838); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FF48C` | `AEnAtSkull_EnterNop_S102` | enter handler of state 0x102 in the AEnAtSkull state table (80368BD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FF494` | `AEnAtSkull_ExecNop_S102` | exec handler of state 0x102 in the AEnAtSkull state table (80368BD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FF49C` | `AEnAtSkull_EnterNop_S100` | enter handler of state 0x100 in the AEnAtSkull state table (80368BD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FF4A4` | `AEnAtSkull_ExecNop_S100` | exec handler of state 0x100 in the AEnAtSkull state table (80368BD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FF4AC` | `AEnAtSkull_EnterNop_S101` | enter handler of state 0x101 in the AEnAtSkull state table (80368BD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FF4B4` | `AEnAtSkull_ExecNop_S101` | exec handler of state 0x101 in the AEnAtSkull state table (80368BD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FFE58` | `AEnAtCar_EnterNop_S102` | enter handler of state 0x102 in the AEnAtCar state table (80368F58); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FFE60` | `AEnAtCar_ExecNop_S102` | exec handler of state 0x102 in the AEnAtCar state table (80368F58); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FFE68` | `AEnAtCar_EnterNop_S100` | enter handler of state 0x100 in the AEnAtCar state table (80368F58); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FFE70` | `AEnAtCar_ExecNop_S100` | exec handler of state 0x100 in the AEnAtCar state table (80368F58); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FFE78` | `AEnAtCar_EnterNop_S101` | enter handler of state 0x101 in the AEnAtCar state table (80368F58); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `800FFE80` | `AEnAtCar_ExecNop_S101` | exec handler of state 0x101 in the AEnAtCar state table (80368F58); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80100D90` | `AEnAtPlane_EnterNop_S102` | enter handler of state 0x102 in the AEnAtPlane state table (80369358); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80100D98` | `AEnAtPlane_ExecNop_S102` | exec handler of state 0x102 in the AEnAtPlane state table (80369358); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80100DA0` | `AEnAtPlane_EnterNop_S100` | enter handler of state 0x100 in the AEnAtPlane state table (80369358); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80100DA8` | `AEnAtPlane_ExecNop_S100` | exec handler of state 0x100 in the AEnAtPlane state table (80369358); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80100DB0` | `AEnAtPlane_EnterNop_S101` | enter handler of state 0x101 in the AEnAtPlane state table (80369358); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80100DB8` | `AEnAtPlane_ExecNop_S101` | exec handler of state 0x101 in the AEnAtPlane state table (80369358); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801015C0` | `AEnHustler_EnterNop_S01` | enter handler of state 0x1 in the AEnHustler state table (803697F0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80101950` | `AEnHustler_EnterNop_S03` | enter handler of state 0x3 in the AEnHustler state table (803697F0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801027F8` | `AEnHustler_EnterNop_S0B` | enter handler of state 0xB in the AEnHustler state table (803697F0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80102800` | `AEnHustler_ExecGotoSt9OnSubDone` | exec handler of state 0xB in the AEnHustler state table (803697F0); when the finished-sub-strategy result +0x18 is 0x100..0x102 clears +0x1C0/+0x1C4 and switches to state 0x9 |
| `80103620` | `AEnFamily_EnterNop_S01` | enter handler of state 0x1 in the AEnFamily state table (80369D54); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80103FA0` | `AEnFamily_EnterNop_S08` | enter handler of state 0x8 in the AEnFamily state table (80369D54); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80103FA8` | `AEnFamily_ExecRunSub128ThenGotoSt6` | exec handler of state 0x8 in the AEnFamily state table (80369D54); calls Update of the sub-strategy pointer +0x128 and, once its state is 0x100..0x102, clears +0x1D8 and switches to state 0x6 |
| `801064CC` | `AEnBarbell_ExecNop` | exec handler of state 0x0 in the AEnBarbell state table (8036A3C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801064D4` | `AEnBarbell_EnterNop` | enter handler of state 0x1 in the AEnBarbell state table (8036A3C8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80106E88` | `AEnDog_EnterNop_S01` | enter handler of state 0x1 in the AEnDog state table (8036A6F0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8010828C` | `AEnDog_EnterNop_S0E` | enter handler of state 0xE in the AEnDog state table (8036A6F0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80108294` | `AEnDog_ExecGotoStCOnSubDone` | exec handler of state 0xE in the AEnDog state table (8036A6F0); when the finished-sub-strategy result +0x18 is 0x100..0x102 clears +0x1C0 and switches to state 0xC |
| `80109A88` | `AEnSkull_EnterUseBase` | enter handler of state 0x0 in the AEnSkull state table (8036AD48); body is only li r3,0; blr, and on 0 the dispatcher falls back to EnGhostA_EnterState |
| `8010A144` | `AEnESkull_EnterUseBase_S00` | enter handler of state 0x0 in the AEnESkull state table (8036B0C0); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnSkull_EnterState |
| `8010A25C` | `AEnESkull_EnterUseBase_S0A` | enter handler of state 0xA in the AEnESkull state table (8036B0C0); body is only li r3,0; blr, and on 0 the dispatcher falls back to AEnSkull_EnterState |
| `8010A74C` | `AEnEBone_ExecGotoSt1` | exec handler of state 0x0 in the AEnEBone state table (8036B568); only calls EnemyStrategy_SetNextState(this, 0x1) and returns 1 |
| `8010ADD0` | `AEnTwins_ExecNop` | exec handler of state 0x0 in the AEnTwins state table (8036B830); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8010BBD8` | `AEnTwins_EnterNop` | enter handler of state 0xA in the AEnTwins state table (8036B830); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8010BBE0` | `AEnTwins_ExecGotoSt4OnSubDone` | exec handler of state 0xA in the AEnTwins state table (8036B830); when the finished-sub-strategy result +0x18 is 0x100..0x102 clears +0x2E4 and switches to state 0x4 |
| `8010CD98` | `AEnBuilder_EnterNop_S01` | enter handler of state 0x1 in the AEnBuilder state table (8036C020); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8010D4F8` | `AEnBuilder_EnterNop_S07` | enter handler of state 0x7 in the AEnBuilder state table (8036C020); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8010D500` | `AEnBuilder_ExecGotoSt5OnSubDone` | exec handler of state 0x7 in the AEnBuilder state table (8036C020); when the finished-sub-strategy result +0x18 is 0x100..0x102 clears +0x1C0 and switches to state 0x5 |
| `8010F4A0` | `AEnPoltergeist_EnterNop_S01` | enter handler of state 0x1 in the AEnPoltergeist state table (8036C4B0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8010F620` | `AEnPoltergeist_EnterNop_S02` | enter handler of state 0x2 in the AEnPoltergeist state table (8036C4B0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8010F68C` | `AEnPoltergeist_EnterNop_S03` | enter handler of state 0x3 in the AEnPoltergeist state table (8036C4B0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111044` | `AGeSimple1_ExecNop` | exec handler of state 0x0 in the AGeSimple1 state table (8036CEC8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8011104C` | `AGeSimple1_EnterNop` | enter handler of state 0x106 in the AGeSimple1 state table (8036CEC8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111758` | `AGeSimple2_EnterGotoSt103` | enter handler of state 0x0 in the AGeSimple2 state table (8036D1A0); only calls EnemyStrategy_SetNextState(this, 0x103) and returns 1 |
| `80111780` | `AGeSimple2_ExecNop_S00` | exec handler of state 0x0 in the AGeSimple2 state table (8036D1A0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111788` | `AGeSimple2_EnterGotoSt106` | enter handler of state 0x104 in the AGeSimple2 state table (8036D1A0); only calls EnemyStrategy_SetNextState(this, 0x106) and returns 1 |
| `801117B0` | `AGeSimple2_ExecNop_S104` | exec handler of state 0x104 in the AGeSimple2 state table (8036D1A0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801117B8` | `AGeSimple2_EnterNop_S103` | enter handler of state 0x103 in the AGeSimple2 state table (8036D1A0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801117C0` | `AGeSimple2_ExecNop_S103` | exec handler of state 0x103 in the AGeSimple2 state table (8036D1A0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801117C8` | `AGeSimple2_EnterNop_S106` | enter handler of state 0x106 in the AGeSimple2 state table (8036D1A0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801117D0` | `AGeSimple2_ExecWaitThenGotoSt107` | exec handler of state 0x106 in the AGeSimple2 state table (8036D1A0); switches to state 0x107 once the state frame counter +0x10 (incremented by EnemyStrategy_Update, cleared by ApplyNextState) exceeds the sdata constant lbl_804D2E78 |
| `80111ED8` | `AGeMinigame1_EnterNop_S00` | enter handler of state 0x0 in the AGeMinigame1 state table (8036D3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111EE0` | `AGeMinigame1_ExecNop_S00` | exec handler of state 0x0 in the AGeMinigame1 state table (8036D3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111FC0` | `AGeMinigame1_ExecNop_S104` | exec handler of state 0x104 in the AGeMinigame1 state table (8036D3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111FC8` | `AGeMinigame1_EnterNop_S103` | enter handler of state 0x103 in the AGeMinigame1 state table (8036D3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111FD0` | `AGeMinigame1_ExecNop_S103` | exec handler of state 0x103 in the AGeMinigame1 state table (8036D3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80111FD8` | `AGeMinigame1_EnterNop_S106` | enter handler of state 0x106 in the AGeMinigame1 state table (8036D3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80112138` | `AGeMinigame1_EnterNop_S107` | enter handler of state 0x107 in the AGeMinigame1 state table (8036D3D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801129B0` | `AGeHideSeek_ExecNop_S00` | exec handler of state 0x0 in the AGeHideSeek state table (8036D618); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801129B8` | `AGeHideSeek_EnterNop_S01` | enter handler of state 0x1 in the AGeHideSeek state table (8036D618); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80112FF8` | `AGeHideSeek_EnterNop_S04` | enter handler of state 0x4 in the AGeHideSeek state table (8036D618); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801133E0` | `AGeHideSeek_EnterNop_S06` | enter handler of state 0x6 in the AGeHideSeek state table (8036D618); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801133E8` | `AGeHideSeek_ExecNop_S06` | exec handler of state 0x6 in the AGeHideSeek state table (8036D618); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80113680` | `DemoObj_Destroy` | deleting destructor of the 0x2C-byte demo object made by Demo_QueueArchiveLoad: frees the scene data (+0x24, fn_801155F8), the morph/actor objects at +0x20 and +0x1C (fn_800F2560/fn_800F249C, JKRHeap_Free), the buffers +0x10/+0x14 (Heap_Free) and the object it |
| `801137FC` | `Demo_OnArchiveLoaded` | DVD completion callback registered by Demo_QueueArchiveLoad: when the demo state lbl_804D8D18 is 1 sets it to 2 (and copies the pending mode, fn_80114BF4), then stores DvdLoad_GetBuffer into lbl_804D8CD8 |
| `80113848` | `Demo_QueueArchiveLoad` | news the 0x2C-byte demo object for a demo-table entry (entry pointer kept at +0x28), clears the loaded-buffer global lbl_804D8CD8 and queues a DvdLoad_ReadQueued of the entry's archive path (+0x8) with the completion callback Demo_OnArchiveLoaded; called by De |
| `801138E0` | `Demo_MountLoadedArchive` | takes the loaded archive buffer (lbl_804D8CD8), Yay0-decompresses it (Yay0_GetDecompSize/Heap_Alloc/Yay0_Decompress), mounts it with JKRMemArchive_Mount and loads the demo actors (DemoActor_LoadMorph, fn_800F2AD8); called by the demo load/update steps |
| `80114E18` | `Demo_Draw` | Called from SceneMainGame_Draw and SceneOpening_Draw; returns 0 unless demo state lbl_804D8D18==4, then copies Camera_Main, calls Camera_SetPerspective/Camera_UpdateView, sets GX ambient colour and fog. |
| `801151DC` | `Demo_Release` | destroys both demo objects (DemoObj_Destroy on lbl_804D8CE0 and lbl_804D8CE4), resets the demo globals like Demo_ResetGlobals and, outside the opening, calls fn_801893F0(0); called by SceneMainGame_Draw and SceneOpening_Exit |
| `80115264` | `Demo_ResetGlobals` | clears the demo object pointers lbl_804D8CE0/lbl_804D8CE4, the active flag lbl_804D8D18 and lbl_804D8CF1 and sets lbl_804CFFA0 to 1; called by ATestData_Create and SceneOpening_Init |
| `80124918` | `ATestData_Dtor` | Deleting destructor called only by ATestData_Destroy: frees the +4 object (fn_80117D4C), the +8 object and lbl_804D8D48, then __dl__FPv when r4>0. |
| `80124B34` | `ATestData_Destroy` | Called from SceneMainGame_Exit; if global lbl_804D8D60 is set calls its deleting dtor fn_80124918 with r4=1 and then clears the global. |
| `80124B88` | `ATestData_GetWaterManager` | Returns field +8 of the ATestData global lbl_804D8D60 (0 if none); ATestData_Init fills +8 from fn_8011E204 just before the "cannot new memory (mWaterManager)" panic, and ~19 water functions call this getter. |
| `80124BA4` | `ATestData_Update` | Wrapper called only from SceneMainGame_Update that calls fn_80118698 (which reads the ATestData +4 object through fn_80124B6C). |
| `80124BC4` | `ATestData_Draw` | Wrapper called only from MainGame_DrawView that calls fn_80118D10 (which reads the ATestData +4 object through fn_80124B6C). |
| `80125634` | `SaEnDust_EnterNop` | enter handler of state 0x1 in the SaEnDust state table (803742F8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80125C30` | `SaEnCandle_ExecNop` | exec handler of state 0x0 in the SaEnCandle state table (80374558); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80126C24` | `SaEnKoopaTelesa_ExecNop` | exec handler of state 0x4 in the SaEnKoopaTelesa state table (80374818); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8012DE3C` | `SaEnDancer2_ExecNop` | exec handler of state 0x0 in the SaEnDancer2 state table (80377548); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80136910` | `SaEnRat3_ExecNop` | exec handler of state 0x7 in the SaEnRat3 state table (803788A0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801377B4` | `SaEnBossTelesa_ExecNop_S00` | exec handler of state 0x0 in the SaEnBossTelesa state table (80378CD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `80137B28` | `SaEnBossTelesa_ExecWaitThenGotoStA` | exec handler of state 0xD in the SaEnBossTelesa state table (80378CD8); switches to state 0xA once the state frame counter +0x10 exceeds the byte constant lbl_804D5D88 |
| `80137BA0` | `SaEnBossTelesa_ExecWaitThenGotoSt7` | exec handler of state 0xB in the SaEnBossTelesa state table; switches to state 0x7 once the state frame counter +0x10 exceeds 90 (0x5A) |
| `80137C68` | `SaEnBossTelesa_ExecNop_S104` | exec handler of state 0x104 in the SaEnBossTelesa state table (80378CD8); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `801384C0` | `SaEnBossTelesa_ExecWaitThenGotoSt3` | exec handler of state 0x8 in the SaEnBossTelesa state table; switches to state 0x3 once the state frame counter +0x10 exceeds the halfword constant lbl_804D5D70 |
| `8013ABAC` | `SaEnBossMiniTelesa_ExecGotoSt8` | exec handler of state 0x0 in the SaEnBossMiniTelesa state table (803792D0); only calls EnemyStrategy_SetNextState(this+0x64 (its EnemyStrategy part), 0x8) and returns 1 |
| `8013BE38` | `SaEnBossMiniTelesa_EnterNop` | enter handler of state 0x6 in the SaEnBossMiniTelesa state table (803792D0); body is only li r3,1; blr (does nothing, reports the state as handled) |
| `8013BE40` | `SaEnBossMiniTelesa_ExecWaitThenGotoSt1` | exec handler of state 0x6 in the SaEnBossMiniTelesa state table (803792D0); switches its EnemyStrategy part (this+0x64) to state 0x1 once that part's frame counter (this+0x74 = +0x64+0x10) reaches the halfword constant lbl_804D5E72 |
| `8013C154` | `SaEnBossMiniTelesa_ExecNop` | exec handler of state 0x8 in the SaEnBossMiniTelesa state table (803792D0); body is only li r3,1; blr (does nothing, reports the state as handled) |

</details>

### Round 4: character core, attachments, player, rumble (0x80060000-0x800C0000)

Descriptive names (ours). Character vtable slots +0xC (set rotation), +0x10 (apply gravity) and +0x14 (update control) were read in each implementation and in Character_Update, which calls +0x14 then +0x10. Other names: character attachment slots (parent at +0x5C4, seven 0x40-byte slots from +0x5C8), event-flag save/restore helpers, player status and state sub-steps, the rumble subsystem (pattern strings at 0x803520BC, one character per frame: '*' on, '-' off, '/' hard stop), the MainGameMgr spark-line pool and fade light, math helpers, and the KtHimo rope classes. Also renamed DebugDraw_Line to Gfx_DrawLine: besides the rail debug overlay, the spark-line particles use it in normal play.

116 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `80060200` | `EvtModelTex_Init` | initialiser of the 0x30-byte object the event start hooks (EventMgr_StartHooks events 5/6) new: format word +0 = 2, model +0x24 = 0, Heap_Alloc(0x8000) texture buffer at +0x28, alpha byte +0x2C = 0xFF |
| `80060254` | `EvtModelTex_Dtor` | destructor shape for the same object: Heap_Free of the +0x28 buffer, clears model +0x24, __dl__ when the flag argument is positive; called by the event teardown hooks |
| `800602B0` | `EvtModelTex_GetTexObj` | returns 0 when no model (+0x24) is set, else GXInitTexObj/GXInitTexObjLOD a 128x128 texture over the +0x28 buffer in format +0 and returns the GXTexObj at +4 |
| `8006033C` | `EvtModelTex_Render` | MainGame_DrawNormal calls it for lbl_804D86C8/lbl_804D86CC: sets a 128x128 viewport/scissor, draws the +0x24 model (Mdl_DrawOpa/Mdl_DrawXlu) and GXCopyTex-es the frame into the +0x28 buffer |
| `800604EC` | `EvtModelTex_SpawnShower` | CharArc_LoadForType(0x5F "shower"), Mission_SpawnCharacter(0x5F), keeps the slot in lbl_804D86D0 and stores the character's model into the event model texture's +0x24; only caller the event start hook fn_8002CC8C |
| `80060534` | `EvtModelTex_RemoveShower` | Character_Remove of the slot saved by EvtModelTex_SpawnShower, then destroys the model texture object (EvtModelTex_Dtor); only caller the matching teardown hook |
| `80060A9C` | `EvtModelTex_DrawOverlays` | gets the GXTexObj of both event model textures (EvtModelTex_GetTexObj) and draws them through fn_8005FDD4 with alpha lbl_804D0808 and 255-lbl_804D0808 (a cross-fade) |
| `80060C88` | `Character_CalcViewAll` | for every Character_List entry not hidden (flag 0x4000) and visible in the room, concatenates Camera_Main's view matrix (+0x18C) with the character matrix (+8) and passes it to fn_80059710 for the model |
| `80060D44` | `Character_DrawSilhouetteAll` | recalculates the view matrices of all visible characters like Character_CalcViewAll, then calls Mdl_DrawSilhouette for every visible character without flag 0x400 |
| `80060E70` | `Character_DrawAll` | MainGame_DrawNormal calls it with masks 0x10000 and 0x10100: for every Character_List entry visible in the current room (fn_8001CE1C or flag 0x200) applies Txp_Play/Txp_Apply and draws Mdl_DrawOpa/Mdl_DrawXlu |
| `80061278` | `MainGame_FreeCharacters` | only caller SceneMainGame_Exit: clears lbl_804D8088, Character_DeleteAll, CharArc_UnloadAll and two more teardown calls |
| `800612AC` | `Character_UpdateAll` | unless lbl_804D8708 is set: Character_Update for every Character_List entry, resets +0x9C/+0xA0 to -1 on all, Character_Move on all, then several global updates |
| `80061974` | `Player_GetProgressStage` | returns 4/3/2/1/0 from the first set bit among player-data(+0x64)->+4 bytes +0x1B bit 0x20, +0x1B bit 0x10, +0x1A bit 0x20, +0x08 bit 1; SaveScreen_Init picks save mode 2 when it is 4 |
| `8006227C` | `CharArc_InitAll` | called once from boot (fn_8000BFF0): clears all 262 (0x106) 0x34-byte CharArc_Table entries, then for types whose character archive exists builds the ".arc" name and mounts it from GameArc_Get with JKRMemArchive_Ctor / CharArc_Load(Async) |
| `80066084` | `EvtScr_ClearFlags55toA4` | clears script flag bits 0x55..0xA4 of the EvtScr_Context+0x659 bit array (same layout EvtScr_SetFlag writes) |
| `8006628C` | `EvtScr_ClearFlagsAAtoF9` | clears script flag bits 0xAA..0xF9 of the EvtScr_Context+0x659 bit array |
| `800664AC` | `EvtScr_RestoreSavedFlags` | only caller SaveSlot_RestoreGame (which passes slot+2): clears flags 0..0x54 then sets each bit that is set in the slot's saved bit array |
| `80066730` | `EvtScr_StoreSavedFlags` | only caller SaveSlot_StoreGame: copies script flags 0..0x54 from EvtScr_Context+0x659 into the slot's bit array (inverse of EvtScr_RestoreSavedFlags) |
| `80066B9C` | `EvtScr_ClearAllFlags` | only caller SceneSelect_Init: clears all 0x20*8 = 256 script flag bits at EvtScr_Context+0x659 |
| `800685DC` | `Character_AttachChild` | (parent, child, joint, mtx, flag): fails if the parent is itself attached (+0x5C4); else takes the first free of 7 0x40-byte attachment slots at +0x5C8, marks the child with Character_SetParent, and stores child/joint/flags (+0x5C8/+0x5CC/+0x5D0/+0x604) and an |
| `80068710` | `Character_DetachChild` | (parent, child): finds the child among the 7 attachment slots, clears its parent, computes its world matrix (Character_CalcAttachMtx), converts it to Euler angles and position and applies them through the child's SetRotation slot (+0xC) before freeing the slot |
| `800688A0` | `Character_SetAttachParams` | (parent, child, joint, mtx, flag): finds the child's existing attachment slot and overwrites its joint index, flag and offset matrix |
| `800689BC` | `Character_UpdateAttachments` | per-frame pass called from the animation update fn_800613C8: for each used attachment slot computes the attach matrix (Character_CalcAttachMtx) and moves the attached MoveObj (dynamic cast with __RTTI__7MoveObj) to it |
| `80068CD8` | `Character_SetParent` | (child, parent): only when the child has no parent (+0x5C4) and none of its own 7 attachment slots is used, stores the parent at +0x5C4 and returns 1 |
| `80068D88` | `Character_ClearParent` | clears the parent pointer +0x5C4 and returns 1 if one was set; Character_DetachChild calls it on the child |
| `80068DAC` | `MoveObj_SetRotation` | vtable slot 3 (+0xC) of MoveObj and Character: stores the three angle arguments into both the current and target halfwords (+0x84/+0x86, +0x88/+0x8A, +0x8C/+0x8E); KtEnKihon_EnterNormal calls the slot with EnThought_GetMapDirXYZ's x/y/z |
| `80068DC8` | `Character_CalcAttachMtx` | (parent, out, slot): world matrix of attachment slot n: parent joint matrix (+4 model joint array +0x14, 0x30 stride, joint +0x5CC) concatenated with the slot's offset matrix or with the parent matrix +8 |
| `800692E8` | `Character_StepAngle` | moves the halfword angle at r4 toward the target r5 by at most 0x800 per call; Character_Update calls it for the +0x84/+0x88/+0x8C rotation pairs |
| `80069628` | `Character_ApplyGravity` | Character vtable slot 4 (+0x10), called by Character_Update unless flags 0x90 are set: when the action has flag 0x20 and actor flag 0x10000 is clear, subtracts 1.0 from velocity Y (+0x70) |
| `8006967C` | `Character_UpdateControl` | Character vtable slot 5 (+0x14), called by Character_Update only when the NOCONTROL flag 0x10 (Character_NoControlAll) is clear: runs the EnManager slot of the character (+0x38) through fn_800BF7C0 |
| `80069A70` | `Character_Update` | per-character frame step called for every Character_List entry by Character_UpdateAll: selects the model key, runs vtable slot 5 (control) or the key path (+0xF4), steps the three rotation axes toward their targets, then vtable slot 4 (gravity) |
| `8006A084` | `Character_FollowKeyPath` | Character_Update uses it instead of the control slot while +0xF4 is set: evaluates the XYZ KeyEval_F32 tracks and S16 tracks of that key data at frame +0xF0 relative to frame 0 to move the character |
| `8006AC14` | `StaticInit_AIGirlStateTable` | .ctors entry (0x8020BB44) whose simulated stores fill the AIGirl state table at 0x8034B348 (the table AIGirl_ExecState/EnterState index) from the PTMF templates at lbl_8034B2B0 |
| `8006BB94` | `StaticInit_AIShowerStateTable` | .ctors entry (0x8020BB48) filling the AIShower state table 0x8034B658 (AIShower_StateTable) from the templates at lbl_8034B560 |
| `8006C054` | `StaticInit_AITuboneStateTable` | .ctors entry (0x8020BB4C) filling the AITubone state table 0x8034B960 from the templates at lbl_8034B8F8 |
| `8006DBE4` | `StaticInit_AIFireStateTable` | .ctors entry (0x8020BB50) filling AIFire_StateTable (0x8034BC58) from the templates at lbl_8034BB48 |
| `8006F0A4` | `StaticInit_AIShadowStateTable` | .ctors entry (0x8020BB54) filling AIShadow_StateTable (0x8034C038) from the templates at lbl_8034BF10 |
| `8006F958` | `StaticInit_AITuraraStateTable` | .ctors entry (0x8020BB58) filling the AITurara state table 0x8034C37C from the templates at lbl_8034C308 |
| `80072194` | `MainGameMgr_SpawnPlayersGlobal` | called from boot (fn_8000C078): MainGameMgr_SpawnPlayers(lbl_804D8BF0) |
| `80072554` | `MainGameMgr_SpawnPlayers` | for each player n (count lbl_804D80B0): Mission_SpawnCharacter of types 6 vhead, 5 vbody and 10 gameboy, PlayerStatus_Get(n), then builds the player's setup record and creates the player |
| `80072B54` | `PlayerStatus_Ctor` | constructor wrapper: PlayerStatus_Init(this) and returns this; used by SaveSlot_Ctor and the array element constructor |
| `80072B84` | `PlayerStatus_Init` | initialises a 0x16C-byte status record: +0x2 = 100 copied to +0x0, clears the halfword tables from +0x32, builds its KtHata/KtKagi flag members (KtKagi_Ctor); called by SaveSlot_Init, PlayerStatus_Ctor and SceneSelect_Init |
| `800735CC` | `PlayerStatus_ArrayCtor` | element constructor (calls PlayerStatus_Ctor, returns this) that StaticInit_PlayerStatus passes to the array builder Runtime_ConstructArray |
| `800735FC` | `PlayerStatus_Reset` | only caller SceneSelect_Init: tail of PlayerStatus_Init on the record passed in |
| `80073910` | `PlayerStatus_GetProgressStage` | wraps the bit array at status+0x104 in a temporary KtHata and returns 4/3/2/1/0 from bits 0xDD, 0xDC, 0xD5 and 0x40 (bytes +0x1B, +0x1A, +0x08), the same test as Player_GetProgressStage |
| `800739A4` | `PlayerStatus_Get` | returns &lbl_803D5CD0[n*0x16C] for 0 <= n <= player count (lbl_804D80B0) and n < 4, else NULL; SaveSlot_StoreGame/RestoreGame copy record 0, and MainGameMgr_SpawnPlayers passes record n to each player |
| `800739DC` | `StaticInit_PlayerStatus` | .ctors entry: builds the 4-element, 0x16C-stride array at lbl_803D5CD0 with PlayerStatus_ArrayCtor |
| `80073A18` | `PlayerState_Ctor` | Player_Ctor news 0x364 bytes, calls this with the per-type parameter block (PlayerParams_ForType) and stores it at Player+0x7E4: clears the 0x50-byte header (fn_80076BC8) and runs PlayerState_Init |
| `80073A60` | `PlayerState_Dtor` | destructor shape for the Player+0x7E4 object (null check, fn_80075070, __dl__FPv when the flag is positive); only caller Player_Dtor |
| `80073AB4` | `PlayerState_Reset` | re-runs fn_80075070 and PlayerState_Init(this, params) on an existing Player+0x7E4 object; called from fn_800B8FB0 |
| `80073AF8` | `PlayerState_Update` | per-frame step of the Player+0x7E4 object (called from fn_800B5324): branches on state +0x310/+0x314 and runs the sub-updates fn_80075468, fn_8007528C, fn_80075B74 and fn_80076CBC |
| `80073D40` | `PlayerState_Request` | (state obj, request code, arg): switch on the request (jump tables 0x80351AA8/0x80351AF4) that, depending on the current state +0x310/+0x314/+0x31C, changes those fields and returns whether it was accepted; 23 callers (door opening passes 0x15/0x16) |
| `80074E00` | `PlayerState_Init` | fills the Player+0x7E4 object from the parameter block: state +0x310, sub-state +0x314, +0x318, +0x31C, +0x34C and the other defaults |
| `80076D3C` | `PlayerParams_ForType` | returns the parameter block for an object type: lbl_803527D4 for types 0/1 (luige, waluige), lbl_803527E0 for 0x27, lbl_80352B9C for 0xB3 (KtOyadama), else lbl_80352398; Player_Ctor passes it to PlayerState_Ctor |
| `8007B278` | `Player_UpdateItemGet` | handles the item-get sequence: PlayerState_Request(0xE), attaches the item to Luigi (Character_AttachChild), sets action "ITEMGET", emits per-item effects, plays the key/item jingle, sends the item message and finally detaches it (Character_DetachChild) and ma |
| `800865F4` | `Rumble_Ctor` | MainGameMgr_Ctor's sub-object constructor: Rumble_Init(this, pad) and returns this |
| `80086624` | `Rumble_Dtor` | destructor shape (null check, Rumble_StopAndReset, __dl__FPv when the flag is positive); called from MainGameMgr_Dtor |
| `80086678` | `Rumble_Init` | stores the gamepad pointer at +0, clears the motor flags +4/+5, the continuous-rumble records (+0x8, +0x18...) and the 0x1C-byte pattern slots from +0x68 |
| `80086730` | `Rumble_PlayPattern` | (rumble, id): looks up pattern string id in the 21-entry table lbl_803520BC ("***/", "****/------***/", "0*---/1", ...) and starts it with Rumble_StartPattern |
| `80086940` | `Rumble_StopAndReset` | if a motor command was issued (+5) calls JUTGamePadRumble_StopMotorHard on the pad's port (+0x74) and clears +4/+5, then Rumble_Init with the same pad |
| `800869A0` | `Rumble_StopHard` | MainGameMgr_UpdatePaused calls it: when a motor command is active (+5) stops the pad motor with JUTGamePadRumble_StopMotorHard and clears +4/+5 |
| `800869F4` | `Rumble_Update` | MainGameMgr_Update step: merges the continuous and pattern rumble commands (Rumble_MergeCommands) and drives the pad: '*' JUTGamePadRumble_StartMotor, '-' StopMotor, '/' StopMotorHard |
| `80086B10` | `Rumble_GetPatternPos` | (rumble, id): position of table pattern id in its active slot (Rumble_FindPatternPos), -1 if not playing; used by Player_UpdateFootSounds |
| `80086B44` | `Rumble_StartPattern` | (rumble, pattern string): validates the string (RumblePattern_IsValid), restarts an identical active loop or takes a free slot of the four at +0x68 (0x1C stride), noting loop markers '0'/'1' and strlen |
| `80086E18` | `Rumble_UpdateIntensity` | decays the four 0x18-byte continuous-rumble records at +8 (frame counters, float strength), takes the max strength and dithers it into '*' (on) or '-' (off) via a random threshold, '/' when nothing is active |
| `80086F9C` | `Rumble_StepPatterns` | advances the active pattern strings in the four 0x1C-byte slots at +0x68 by one character (handling '0'/'1' loop markers) and returns the current command character for Rumble_Update |
| `80087114` | `Rumble_FindPatternPos` | (rumble, pattern string): returns the +0x18 position of the active slot playing that string, else -1 |
| `800871E4` | `RumblePattern_IsValid` | accepts a pattern string only if it has at most one '0' and one '1' loop marker and either both or neither |
| `80087284` | `RumblePattern_HasLoop` | returns 1 when the pattern string contains both the '0' loop-start and the '1' loop-end marker |
| `800872E4` | `RumblePattern_FindLoopStart` | index of the '0' loop-start marker in a pattern string (0 if absent) |
| `8008731C` | `RumblePattern_FindLoopEnd` | index of the '1' loop-end marker in a pattern string (0 if absent) |
| `80087354` | `Rumble_MergeCommands` | (a, b) combines two rumble command characters: returns a unless a is '/' or '-' (or a char >= '0'), in which case b wins except '-' is kept over '/' |
| `80087BC4` | `Vec_ScaleToLength` | (out, v, len): zeroes out when \|v\|^2 is below an epsilon, else stores v * len * Math_InvSqrt(\|v\|^2) |
| `80087C74` | `Math_InvSqrt` | returns 1/sqrt(x) by frsqrte plus three Newton-Raphson steps (0.5*y*(3-x*y*y)), with fixed constants for x<=0; used by vector-length helpers and many enemy routines |
| `80088EB0` | `LineSparkPool_Ctor` | MainGameMgr_Ctor sub-object: allocates count*0x1C bytes and array-constructs 0x1C-byte particles (LineSpark_Ctor/LineSpark_Dtor), storing begin +0, last +4, count +8 |
| `80088F30` | `LineSparkPool_Dtor` | called from MainGameMgr_Dtor: array-destructs the particle buffer with LineSpark_Dtor and frees the pool when the delete flag is positive |
| `80088F8C` | `LineSparkPool_Update` | MainGameMgr_Update step: runs LineSpark_Update on every particle from begin (+0) to last (+4) with the pool's damping/gravity constants |
| `80088FF4` | `LineSparkPool_Draw` | MainGameMgr_Draw step: calls LineSpark_Draw for every particle with 1/maxLife |
| `8008907C` | `LineSparkPool_Emit` | (pool, pos, dir, count, speed): walks the 0x1C-byte particles and calls LineSpark_Spawn on each until count particles were started; used by enemies, items and MainGameMgr effects |
| `80089100` | `LineSpark_Ctor` | array element constructor passed by LineSparkPool_Ctor: zeroes position +0, velocity +0xC and life +0x18 |
| `80089124` | `LineSpark_Dtor` | array element destructor passed by LineSparkPool_Ctor/Dtor (null check, __dl__FPv when flag positive) |
| `80089164` | `LineSpark_Update` | for a live particle (life +0x18 > 0): damps velocity +0xC, adds gravity to its Y, tests the move against collision (fn_800BCEF8/fn_800BCF38) and reflects velocity off the hit normal, else advances position +0 |
| `80089308` | `LineSpark_Spawn` | if the particle is dead (life <= 0) sets its position, a random direction from the Sin/Cos tables scaled by speed plus an optional base vector, and a random life; returns 1 when started |
| `800894D4` | `LineSpark_Draw` | for a live particle draws Gfx_DrawLine from position +0 to position minus velocity, colour faded by remaining life |
| `800895A8` | `FadeLight_Ctor` | MainGameMgr_Ctor sub-object: zeroes position +0, RGBA colour +0xC, ranges +0x10/+0x12 and timers +0x14/+0x18 |
| `800895E0` | `FadeLight_Dtor` | MainGameMgr_Dtor sub-object destructor (null check, __dl__FPv when flag positive) for the FadeLight_Ctor object |
| `80089620` | `FadeLight_Update` | MainGameMgr_Update step: while timer +0x14 > 0 adds a point light with Light_Add at +0 with colour +0xC and range +0x10 scaled by timer/duration, then decrements the timer |
| `800896C8` | `FadeLight_Start` | (light, pos, colour, range, range2, frames): copies position and colour, stores the halfword ranges and sets both timer +0x14 and duration +0x18 to frames; used by explosions/items |
| `8008BA48` | `KtHimo_ResetBetweenEnds` | vtable +0xC shared by KtHimo/KtKuda/KtKiryuu: blends parameters (slots +0x1C/+0x20) and places node i at start + (end-start)*i/(count-1) from the anchor pair (+0 start, +4 end) in its argument |
| `8008BCC0` | `KtHimo_CopyNodes` | vtable +0x10 shared by KtHimo/KtKuda/KtKiryuu: when the other rope has the same node count (+0xC) copies each node's position and velocity, clears its flag and returns 1, else 0 |
| `8008BED4` | `KtHimo_DrawDebugLines` | vtable +0x18 shared by KtHimo/KtKuda/KtKiryuu: draws Gfx_DrawLine between each pair of consecutive 0x1C-byte rope nodes (+4 array, +0xC count) in a default or given colour |
| `8008BF64` | `KtHimo_LerpParams` | vtable +0x20 shared by KtHimo/KtKuda/KtKiryuu: (out, a, b, t) copies the 0x3C-byte parameter block a to out and linearly interpolates its floats from +0x20 on toward b by t; returns 0 if b is null or t <= 0 |
| `8008C08C` | `KtHimo_DampVelocity` | vtable +0x24 shared by KtHimo/KtKuda/KtKiryuu: scales every node's velocity (+0xC) by the parameter block's damping float +0x24 |
| `8008C114` | `KtHimo_ApplyGravity` | vtable +0x28 shared by KtHimo/KtKuda/KtKiryuu: adds a vertical vector built from the parameter block's +0x18 gravity value to every node's velocity |
| `8008C800` | `KtHimoParams_Init` | fills a 0x3C-byte rope parameter block with defaults (zero words +0..+0x10, 1 at +0x14, float constants at +0x18..+0x38); KtHimo slot +0xC builds one on the stack before calling KtHimo_LerpParams |
| `80093C5C` | `DebugDraw_SetupColor` | (colour*, depth flag): sets the GX state for flat-coloured debug geometry (1 channel, no texgens, one TEV stage, alpha blending from the colour's alpha, Z mode from the flag) and loads the colour with GXSetTevColor; used by Gfx_DrawLine and the other debug sha |
| `80095634` | `Mtx_FromAxes` | (out, x, y, z): writes the three vectors, each normalised (zero if shorter than an epsilon), as the matrix columns and clears the translation; used by RailInfo_CalcPosAtDistance/CalcFrameAtDistance |
| `80096020` | `Mtx_NormalizeAxes` | (out, in): Vec_Normalize on each of the three columns of the matrix (removes scale); Character_DetachChild uses it with Mtx_GetScale before Mtx_ToEulerS16 |
| `80096488` | `Quat_FromRollStep` | (out quat, move vector, radius): rotation axis = normalize(cross((0,1,0), move)) and angle proportional to \|move\| / radius, built with Quat_FromAxisAngle; returns 0 for a zero axis (rolling objects such as Babyball and Koopa's head) |
| `80096560` | `Mtx_GetScale` | (sx, sy, sz, mtx): stores PSVECMag of each of the three matrix columns |
| `8009672C` | `Mtx_InvertRigid` | (out, in): transposes the 3x3 rotation of in and sets the translation to -(R^T * t), the inverse of a rotation+translation matrix |
| `80096800` | `Mtx_Interpolate` | (out, a, b, t): converts both matrices to quaternions (Quat_FromMtx), blends the rotation and linearly interpolates the translation (PSVECSubtract/Scale/Add); used by RailInfo_CalcFrameAtDistance |
| `800969FC` | `Plane_FromPoints` | (normal out, d out, p0, p1, p2, flip): normal = Vec_Normalize(cross(p1-p0, p2-p0)) (operand order swapped by flip) and d = -dot(normal, p0) |
| `80096E54` | `Math_AxisCharToIndex` | maps an axis letter to an index: 'X'/'x' -> 0, 'Y'/'y' -> 1, 'Z'/'z' -> 2 (else 0) |
| `80097B04` | `Character_GetJointMtx` | (character, joint): returns &model(+4)->joint matrices(+0x14)[joint] (0x30 stride), or NULL when the character has no model |
| `80097B24` | `Character_GetJointWorldMtx` | (out, character, joint): PSMTXConcat of the character matrix (+8) with the joint matrix; falls back to copying the character matrix and returns 0 when there is no joint matrix; 17 callers |
| `80097B9C` | `Character_GetJointWorldPos` | (out, character, joint): takes the translation column of joint matrix n (model +4 -> +0x14, 0x30 stride) and transforms it by the character matrix (+8) with PSMTXMultVec; zero vector without a model (N3a left it as Model_GetJointWorldPos; the +4 model / +8 mat |
| `800982A0` | `Character_CheckTmbTiming` | (character, key): for the character's current motion (MotionTbl_GetKeyIndex of +0x3C/+0xC4) and frames +0xD4..+0xD0 reads the named Tmb curve (Tmb_GetValue) and its peak over the frame step (Tmb_GetPeak); used with keys such as "death_timing", "Lfoot_timing" a |
| `800AE62C` | `Player_Update` | body of Player's vtable slot 5 (Player_UpdateControl): Character_UpdateControl, then about 30 fixed per-frame player sub-steps in order (vtable slot 9 among them) |
| `800B1B3C` | `Player_SetRotation` | Player/KtOyadama override of vtable slot 3 (+0xC): calls MoveObj_SetRotation and then rebuilds the player's facing from Quat_FromEulerS16/Quat_GetZAxis |
| `800B783C` | `Player_UpdateDamageTiming` | last Player_Update sub-step: when a pending damage value (+0x112C) is set and Player_CheckTmbTiming("Ldam_timing") passes the threshold, sends it through fn_800B9124 and clears it; also stops/starts all characters (Character_StopAll/StartAll) around player sta |
| `800B79B8` | `Player_UpdateFootSounds` | called from fn_800AE9DC: checks "Lfoot_timing"/"vhead_timing" curves and the LAND_ON_REAR/HIP_SLIP motions and plays the matching sounds through fn_80189F78 (Sound_StartId wrapper), with ladder (MapCol_IsHashigoTopNear) special cases |
| `800B7D78` | `Player_UpdateBreath` | reads the "Lbreath_timing" curve and the "Lbreath_lv" Tmb value of the current motion, transforms an offset by joint 0x33's matrix and emits the breath effect when the room flag allows it |
| `800B9468` | `Player_CheckTmbTiming` | thin wrapper that forwards (player, key) to Character_CheckTmbTiming; callers pass "Lfoot_timing", "Lhand_timing", "Ldam_timing", "Lbreath_timing" |
| `800B9C1C` | `Player_UpdateControl` | Player/KtOyadama override of Character vtable slot 5 (+0x14): calls the large player per-frame routine fn_800AE62C |
| `800BF81C` | `EnThought_Update` | per-frame thought step reached from Character_UpdateControl via the EnManager slot (fn_800E9B44 when the slot state is 2): runs ~13 fixed EnThought sub-steps in order |

</details>

### Round 5: SDK internals and C runtime (0x801D9F7C-0x8020675C)

40 names are real API names: each is declared in the public, MIT-licensed aurora SDK headers (https://github.com/encounter/aurora/tree/main/include/dolphin) or defined by the ISO C standard, and its behaviour in this binary matches the declaration. The MTX names use the C_ prefix because the code is scalar (no paired-single instructions). The other 212 are descriptive names (ours) for static helpers and functions with no public declaration; they are marked [descriptive] in the evidence and use prefixes no public API uses (CARDInternal_, DVDInternal_, GXInternal_, OSInternal_, MSLInternal_, Runtime_, ...). The stream-audio decoder at 0x801FA5EC-0x801FFAEC sits in this region but is not SDK code; it is left unnamed here.

252 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `801DA6E4` | `__OSGetDIConfig` | os.h `u32 __OSGetDIConfig(void)`: body reads DI register 0xCC006024 (DI config) and returns its low byte; its only caller is EXISync (OSExi), as an OS-level helper. |
| `801DDAB8` | `OSInternal_GetCachedDTVStatus` | [descriptive; not in headers] Caches VI DTV-status bit 1 (0xCC00206E) in a u16 unless *(0x800000CC) (TV mode) is nonzero; returns the cached value; callers are the CARD ID check (801EE7B4) and the CARD format worker (801F000C). |
| `801DDC00` | `OSInternal_SetInterruptMaskRegs` | [descriptive; static in OSInterrupt] (mask) programs the MI/DSP/AI/EXI/PI interrupt-mask registers (0xCC00xxxx) for the groups selected by the leading-zero count; only callers are __OSMaskInterrupts/__OSUnmaskInterrupts. |
| `801DE728` | `OSInternal_UnlockAllMutexes` | [descriptive; not in headers] (thread) walks thread->mutex queue (+0x2F4/+0x2F8), clears each mutex owner (+0x8) and count (+0xC) and OSWakeupThread()s its waiters; called by OSExitThread and OSCancelThread. |
| `801DE798` | `OSInternal_RebootJump` | [descriptive; static in OSReboot] (entry) OSDisableInterrupts, ICFlashInvalidate, sync/isync, mtlr entry and blr: jumps to the loaded apploader; only caller __OSReboot. |
| `801DE7D8` | `OSInternal_RebootPrepareDone` | [descriptive; static in OSReboot] Sets a flag (lbl_804D95C8)=1; __OSReboot passes its address to the DVD reset-prepare routine 801E6854 as the completion callback. |
| `801DEA88` | `OSInternal_HotReset` | [descriptive; static in OSReset] (code) OSDisableInterrupts, writes 0 to VI 0xCC002002, ICFlashInvalidate, then Reset(code<<3); called three times from __OSReboot on failure. |
| `801DEF70` | `OSInternal_SramWriteCallback` | [descriptive; static in OSRtc] EXI-unlock callback: writes Scb+offset..0x40 through 801DEFD0 and, on success, sets offset=0x40. |
| `801DEFD0` | `OSInternal_WriteSram` | [descriptive; static in OSRtc] (buf, offset, size) EXILock chan 0 dev 1, EXISelect, EXIImm the write command then EXIImmEx the data, EXIDeselect, EXIUnlock. |
| `801DF2D4` | `OSInternal_UnlockSram` | [descriptive; static in OSRtc] (commit, offset) recomputes the SRAM checksums and writes the block back through 801DEFD0 when committing; wrapped by __OSUnlockSram (offset 0) and __OSUnlockSramEx (offset 0x14) and used by OSGet/SetSoundMode, OSGet/SetProgressi |
| `801DF87C` | `SIInternal_IsBusy` | [descriptive; not in aurora si.h] Returns 1 when the SI packet channel field (lbl_80395198) is not -1; called by the PAD reset callback. |
| `801DF89C` | `SIInternal_CompleteTransfer` | [descriptive; static] Reads the SI status and copies the response words from the SI I/O buffer 0xCC006480 for the active packet; only caller SIIntrruptHandler. |
| `801DFC6C` | `SIInternal_StartTransfer` | [descriptive; static] (chan, out, outBytes, in, inBytes, callback) under interrupts-off copies the output into the SI buffer and programs the SI COMCSR (0xCC006434); called by SIIntrruptHandler, the SI alarm handler and 801E00C0. |
| `801DFE74` | `SIInternal_GetStatusReg` | [descriptive; not in aurora si.h] Returns SI status register 0xCC006438; called by PADRead. |
| `801DFE84` | `SIInternal_SetCommandReg` | [descriptive; not in aurora si.h] (chan, cmd) writes cmd to 0xCC006400 + chan*0xC (the channel output buffer); called by PAD code. |
| `801DFE98` | `SIInternal_TransferCommands` | [descriptive; not in aurora si.h] Writes 0x80000000 to the SI status register 0xCC006438 (write-buffer transfer bit); called by PADControlMotor. |
| `801DFEA8` | `SIInternal_SetPollXY` | [descriptive; not in aurora si.h] (x, y) replaces the X/Y fields of the cached SI poll word with (x<<16)\|(y<<8) and returns it; only caller PADSetSamplingRate. |
| `801DFF08` | `SIInternal_EnablePolling` | [descriptive; not in aurora si.h] (poll) ORs channel-enable bits into the cached poll word, writes 0x80000000 to SISR and the word to SI POLL 0xCC006430; returns current word when poll==0. |
| `801DFFA4` | `SIInternal_DisablePolling` | [descriptive; not in aurora si.h] (poll) clears the given enable bits in the cached poll word and writes it to 0xCC006430. |
| `801E0010` | `SIInternal_GetResponseRegs` | [descriptive; not in aurora si.h] (chan, u32 out[2]) copies 0xCC006404/0xCC006408 + chan*0xC (channel input buffer high/low) into out. |
| `801E0034` | `SIInternal_RetryAlarmHandler` | [descriptive; static] Alarm callback: finds the per-channel packet from the alarm address (/0x28), and if pending, re-issues it via 801DFC6C, marking it done on success. |
| `801E00C0` | `SIInternal_Transfer` | [descriptive; not in aurora si.h] (chan, out, outBytes, in, inBytes, callback, OSTime delay) queues a packet and either starts it now (801DFC6C) or arms an absolute alarm (OSSetAbsAlarm + OSGetTime); 9 PAD callers. |
| `801E0478` | `OSInternal_RemoveFromRunQueue` | [descriptive; static in OSThread] (thread) unlinks thread from its run queue (+0x2E0/+0x2E4 links, +0x2DC queue), clears the RunQueueBits bit for its priority when the queue empties. |
| `801E04E0` | `OSInternal_GetEffectivePriority` | [descriptive; static in OSThread] (thread) returns min(base priority +0x2D4, priority of the first waiter on each mutex the thread holds). |
| `801E051C` | `OSInternal_SetEffectivePriority` | [descriptive; static in OSThread] (thread, prio) by thread state: READY -> re-queue in RunQueue[prio] and set RunQueueBits/RunQueueHint; WAITING -> reorder in its wait queue and return the mutex owner for promotion. |
| `801E06DC` | `OSInternal_PromoteThread` | [descriptive; static in OSThread] (thread, prio) loops 801E051C up the mutex-owner chain while the thread is not suspended and its priority is lower; only caller OSLockMutex. |
| `801E1430` | `OSInternal_DaysToDate` | [descriptive; static in OSTime] (days, OSCalendarTime*) computes week day ((days+6)%7), year (with leap-year handling), year day, month and month day; only caller OSTicksToCalendarTime. |
| `801E17D0` | `OSInternal_ConsoleUartInit` | [descriptive; not in headers] Calls OSGetConsoleType; if the dev-board bit (0x10000000) is clear returns 2, else stores the magic 0xA5FF005A and returns 0; called by the stdio console read/write procs. |
| `801E1818` | `OSInternal_ConsoleUartReadStub` | [descriptive; not in headers] Returns the constant 4; called by the console read proc 80205B10. |
| `801E1820` | `OSInternal_ConsoleUartWrite` | [descriptive; not in headers] Writes console text over EXI chan 0 (EXILock/EXISelect/EXIImm, with 0x0A newline handling) when the UART magic is set; called by the console write proc 80205A78. |
| `801E1ADC` | `__DBExceptionDestinationAux` | db/DBInterface.h `void __DBExceptionDestinationAux(void)`: sole caller is __DBExceptionDestination; prints "DBExceptionDestination\n" via OSReport, OSDumpContext, then PPCHalt. |
| `801E1E20` | `C_MTXRotRad` | mtx.h `void C_MTXRotRad(Mtx m, char axis, f32 rad)` (MTXRotRad macro): (m, axis, f1) computes sin/cos of rad and tail-calls the RotTrig routine at 801E1E90 with the same m/axis; scalar (non-paired-single) code, so the C_ variant rather than PSMTXRotRad. |
| `801E1E90` | `C_MTXRotTrig` | mtx.h `void C_MTXRotTrig(Mtx m, char axis, f32 sinA, f32 cosA)`: switch on the axis character (x/X, y/Y, z/Z) writing all 12 Mtx floats with plain stfs; scalar code. |
| `801E1F94` | `C_MTXRotAxisRad` | mtx.h `void C_MTXRotAxisRad(Mtx m, const Vec* axis, f32 rad)`: sin/cos of rad, PSVECNormalize(axis), then builds the axis-angle rotation matrix with scalar fmuls. |
| `801E20AC` | `C_MTXTrans` | mtx.h `void C_MTXTrans(Mtx m, f32 xT, f32 yT, f32 zT)`: writes identity plus f1/f2/f3 into m[0][3]/m[1][3]/m[2][3] (offsets 0xC/0x1C/0x2C), 12 stfs. |
| `801E20E8` | `C_MTXScale` | mtx.h `void C_MTXScale(Mtx m, f32 xS, f32 yS, f32 zS)`: writes f1/f2/f3 on the diagonal and zero elsewhere (12 stfs). |
| `801E2120` | `C_MTXLookAt` | mtx.h `void C_MTXLookAt(Mtx m, const Point3d* camPos, const Vec* camUp, const Point3d* target)`: look = camPos-target normalised, two PSVECCrossProduct + PSVECNormalize for right/up, translation column = -dot(axis, camPos). |
| `801E22AC` | `C_MTXLightPerspective` | mtx.h `void C_MTXLightPerspective(Mtx m, f32 fovY, f32 aspect, f32 scaleS, f32 scaleT, f32 transS, f32 transT)`: uses exactly f1..f6, tanf(0.5*fovY in radians) via 80206204, writes a 3x4 projected-texture matrix. |
| `801E2378` | `C_MTXLightOrtho` | mtx.h `void C_MTXLightOrtho(Mtx m, f32 t, f32 b, f32 l, f32 r, f32 scaleS, f32 scaleT, f32 transS, f32 transT)`: uses f1..f8, 1/(r-l) and 1/(t-b) scaled terms into a 3x4 matrix (12 words). |
| `801E2400` | `C_MTXFrustum` | mtx.h `void C_MTXFrustum(Mtx44 m, f32 t, f32 b, f32 l, f32 r, f32 n, f32 f)`: writes 16 words (Mtx44), 2n/(r-l), 2n/(t-b), -1 in row 3. |
| `801E249C` | `C_MTXPerspective` | mtx.h `void C_MTXPerspective(Mtx44 m, f32 fovY, f32 aspect, f32 n, f32 f)`: tanf(0.5*fovY in radians) via 80206204, cot/aspect terms, -1 in row 3 of a Mtx44. |
| `801E256C` | `C_MTXOrtho` | mtx.h `void C_MTXOrtho(Mtx44 m, f32 t, f32 b, f32 l, f32 r, f32 n, f32 f)`: 2/(r-l), 2/(t-b), -1/(f-n), [3][3]=1, 16 words written. |
| `801E27B4` | `C_VECReflect` | mtx.h `void C_VECReflect(const Vec* src, const Vec* normal, Vec* dst)`: negates src, PSVECNormalize both, dot product, dst = 2*dot*n - (-src), PSVECNormalize(dst); sits among the PSVEC functions. |
| `801E298C` | `C_MTXMultVecSR` | mtx.h `void C_MTXMultVecSR(const Mtx m, const Vec* src, Vec* dst)`: scalar 3x3 multiply (no translation column added), right after PSMTXMultVec. |
| `801E2D30` | `DVDLowInternal_RunQueuedCommandAlarm` | [descriptive; static in dvdlow] Alarm handler: takes CommandList[NextCommandNumber]; type 1 -> issues the DI read 801E2E24, type 2 -> DVDLowSeek; increments NextCommandNumber. |
| `801E2DB4` | `DVDLowInternal_TimeoutAlarmHandler` | [descriptive; static in dvdlow] Masks the DI interrupt (0x400), switches to a temporary OSContext and calls the saved DVD low callback with 0x10 (timeout), then restores the context. |
| `801E2E24` | `DVDLowInternal_IssueRead` | [descriptive; static in dvdlow] (addr, length, offset, callback) programs DI 0xCC006000 registers with command 0xA8000000, starts the transfer (DICR=3) and arms the timeout alarm (801E2DB4). |
| `801E2F2C` | `DVDLowInternal_QueueSeekThenRead` | [descriptive; static in dvdlow] Fills CommandList with a seek (type 2, offset rounded to 32 KiB plus WorkAroundSeekLocation) followed by a read (type 1), resets NextCommandNumber and issues DVDLowSeek; only caller DVDLowRead. |
| `801E378C` | `DVDLowInternal_BreakPollAlarm` | [descriptive; static in dvdlow] Alarm handler: if DI length remaining (0xCC006018) dropped below the saved value sets DI break bits (DISR \|= 0x41) and a flag, else re-arms itself via 801E3800. |
| `801E3800` | `DVDLowInternal_SetBreakPollAlarm` | [descriptive; static in dvdlow] (OSTime ticks) OSCreateAlarm + OSSetAlarm with handler 801E378C. |
| `801E3D6C` | `DVDInternal_EntryToPath` | [descriptive; static in dvdfs] (entry, path, maxlen) recursive: builds the path of an FST entry by walking parents and joining names with '/'; only caller DVDGetCurrentDir. |
| `801E4050` | `DVDInternal_ReadAsyncCallback` | [descriptive; static in dvdfs] (result, block) calls fileInfo->callback (+0x38) with the result; used by DVDReadAsyncPrio. |
| `801E4198` | `DVDInternal_ReadSyncCallback` | [descriptive; static in dvdfs] OSWakeupThread(&__DVDThreadQueue); used by DVDReadPrio. |
| `801E4354` | `DVDInternal_PrepareStreamAsyncCallback` | [descriptive; static in dvdfs] Calls fileInfo->callback (+0x38); used by DVDPrepareStreamAsync. |
| `801E4480` | `DVDInternal_StateReadFST` | [descriptive; static in dvd] Records itself as the retry state (lbl_804D96C4) and DVDLowRead()s the FST (bootInfo->FSTLocation, 32-byte rounded length) with callback 801E44D4. |
| `801E44D4` | `DVDInternal_ReadFSTCallback` | [descriptive; static in dvd] intType 0x10 -> fatal state 801E45FC; transfer complete -> completes the executing block, returns to stateReady; else requests error status (801E4698). |
| `801E45FC` | `DVDInternal_StateFatalError` | [descriptive; static in dvd] __DVDStoreErrorCode(0x01234568), DVDReset, sets FatalErrorFlag, calls the executing block's callback with -1 and a pending cancel callback, then stateReady. |
| `801E4698` | `DVDInternal_StateRequestError` | [descriptive; static in dvd] DVDLowRequestError(801E4774). |
| `801E46C0` | `DVDInternal_ClassifyError` | [descriptive; static in dvd] (error) maps a DI error code to an action 0..3 (ignore/retry/stop-motor/fatal) using the previous error and a repeat counter. |
| `801E4774` | `DVDInternal_RequestErrorCallback` | [descriptive; static in dvd] Handles the drive error status: classifies it with 801E46C0, stores the error code, and branches to stop-motor, retry (seek), cover-closed or stateReady. |
| `801E4A08` | `DVDInternal_UnrecoveredErrorCallback` | [descriptive; static in dvd] After the recovery seek: timeout -> fatal; success -> stop motor for retry (801E4B08); else requests error status with 801E4A70. |
| `801E4A70` | `DVDInternal_UnrecoveredErrorRetryCallback` | [descriptive; static in dvd] Reads the DI error register after a failed recovery, stores the error and stops the motor (cbForStateError). |
| `801E4B08` | `DVDInternal_StateStopMotorForRetry` | [descriptive; static in dvd] DVDLowStopMotor(801E4B30). |
| `801E4B30` | `DVDInternal_StopMotorForRetryCallback` | [descriptive; static in dvd] After the motor stops: sets ResetRequired, resets the error counter, then waits for cover close (801E523C) or returns to stateReady. |
| `801E4C88` | `DVDInternal_StateCheckDiskID` | [descriptive; static in dvd] Compares the drive's disk ID buffer with the current disk ID (memcmp 802030C8); stops the motor on mismatch, otherwise sets the retry state and continues with 801E4DA0 or 801E4D6C. |
| `801E4D6C` | `DVDInternal_StateConfigAudioBuffer` | [descriptive; static in dvd] DVDLowAudioBufferConfig(...) with callback 801E4F90. |
| `801E4DA0` | `DVDInternal_StateReadBootInfo` | [descriptive; static in dvd] DVDLowRead() into tmpBuffer with callback 801E4EEC. |
| `801E4DD8` | `DVDInternal_CheckIDStopMotorCallback` | [descriptive; static in dvd] Motor stopped after a disk-ID mismatch: stores errors/timeouts, otherwise waits for cover close (801E523C) or stateReady. |
| `801E4EEC` | `DVDInternal_ReadBootInfoCallback` | [descriptive; static in dvd] On success re-reads the FST (state 801E4480, callback 801E44D4); timeout -> fatal; error -> request error status. |
| `801E4F90` | `DVDInternal_AudioBufferConfigCallback` | [descriptive; static in dvd] After audio buffer config: on success resumes the executing command (stateBusy) or stateReady; else requests error status. |
| `801E50D0` | `DVDInternal_StateCoverClosed` | [descriptive; static in dvd] Clears the waiting queue/executing block as needed, DVDReset, then arms an alarm (AlarmHandler) to read the disk ID after the cover closes. |
| `801E519C` | `DVDInternal_StateReadDiskID` | [descriptive; static in dvd] DVDLowReadDiskID(tmpBuffer, 801E51CC); called from AlarmHandler. |
| `801E51CC` | `DVDInternal_ReadDiskIDCallback` | [descriptive; static in dvd] timeout -> fatal; success -> resets the error counter and checks the ID (801E4C88); else requests error status. |
| `801E523C` | `DVDInternal_StateMotorStopped` | [descriptive; static in dvd] DVDLowWaitCoverClose(cbForStateMotorStopped). |
| `801E5850` | `DVDInternal_BusyCallback` | [descriptive; static in dvd] Completion callback for the executing command (read/seek/stream/inquiry...): updates transferred size, issues the next chunk or completes the block, and routes errors/cover events. |
| `801E5E24` | `DVDInternal_IssueCommand` | [descriptive; static in dvd] (prio, block) invalidates the destination cache for read commands when auto-invalidation is on, marks the block waiting (state 2), __DVDPushWaitingQueue, and calls stateReady when idle and not paused. |
| `801E62C4` | `DVDInternal_CancelStreamSyncCallback` | [descriptive; static in dvd] Stores the result in block+0x20 and wakes __DVDThreadQueue; used by DVDCancelStream. |
| `801E6744` | `DVDInternal_CancelSyncCallback` | [descriptive; static in dvd] Wakes __DVDThreadQueue; used by DVDCancel. |
| `801E6854` | `DVDInternal_PrepareResetAsync` | [descriptive; not in headers] (callback) clears the waiting queue, cancels the executing and queued blocks (DVDCancelAsync) and calls stateReady; only caller __OSReboot (with 801DE7D8). |
| `801E6B08` | `DVDInternal_DequeueWaitingQueue` | [descriptive; not in headers] (block) unlinks a queued block (next/prev at +0/+4) under interrupts-off; returns FALSE if it is not linked; only caller DVDCancelAsync. |
| `801E6EE8` | `VIInternal_RetraceInterruptHandler` | [descriptive; static in vi] Installed by VIInit (address taken at 801E7780): acknowledges VI display interrupts, switches to a temporary OSContext, updates field/retrace count, writes pending shadow registers, calls pre/post-retrace callbacks and wakes the ret |
| `801E713C` | `VIInternal_GetTimingTable` | [descriptive; static in vi] (tvmode 0..9) jump table returning VI_TimingTable + n*0x26, NULL otherwise; used by VIInit, VIConfigure, VIGetNextField. |
| `801E71A4` | `VIInternal_InitTimingRegs` | [descriptive; static in vi] (mode) programs VI timing registers from the timing table; only caller VIInit. |
| `801E7814` | `VIInternal_CalcFrameBufferRegs` | [descriptive; static in vi] Computes top/bottom field base address registers from the frame buffer pointer, panning and field mode; called by VIConfigure and VISetNextFrameBuffer. |
| `801E7AE8` | `VIInternal_CalcVerticalRegs` | [descriptive; static in vi] Computes vertical timing (pre/post blanking, active lines, black) registers; called by VIConfigure and VISetBlack. |
| `801E852C` | `VIInternal_GetCurrentField` | [descriptive; static in vi] Reads the VI vertical counter (0xCC00206C) and uses the timing table to return the current field (even/odd); called by the retrace handler. |
| `801E8724` | `PADInternal_ClampStick` | [descriptive; static in Pad] (x*, y*, max, xy, min) dead-zone and octagon clamp of one analog stick; only caller PADClamp. |
| `801E895C` | `PADInternal_ResetNextChannel` | [descriptive; static in Pad] Picks the next channel from the reset mask (cntlzw), clears its origin, and SI-transfers the 1-byte type/status command with callback 801E914C; called by PADInit and the reset callback. |
| `801E8A30` | `PADInternal_StatusCommandCallback` | [descriptive; static in Pad] Callback of a 3-out/8-in SI command: reads the response (SIInternal_GetResponseRegs), sets the channel command/poll, then resets the next channel. |
| `801E8C0C` | `PADInternal_UpdateOrigin` | [descriptive; static in Pad] (chan) copies/adjusts the origin bytes in the origin table (lbl_804CC170) by analog mode. |
| `801E8DA0` | `PADInternal_OriginCallback` | [descriptive; static in Pad] Callback of the 1-out/10-in origin command: updates origin (801E8C0C), sets command/polling, resets the next channel. |
| `801E8EBC` | `PADInternal_OriginUpdateCallback` | [descriptive; static in Pad] On success calls 801E8C0C for the channel; used by PADRead/801E9D00 when re-reading origin. |
| `801E8EF8` | `PADInternal_WirelessFixIDCallback` | [descriptive; static in Pad] Compares the WaveBird ID in the response with the one saved in SRAM (__OSLockSramEx, wirelessPadID) and issues the origin or status command accordingly. |
| `801E914C` | `PADInternal_TypeAndStatusCallback` | [descriptive; static in Pad] Callback of the type/status command: decodes controller type bits (wireless/standard), handles WaveBird ID fixing via SRAM, then issues origin/status commands or resets the next channel. |
| `801E9D00` | `PADInternal_TypeRecheckCallback` | [descriptive; static in Pad] (chan, type) used by PADRead: re-checks controller type and re-reads origin (callback 801E8EBC) when it changed; updates SRAM wireless ID. |
| `801EA360` | `PADInternal_MakeStatusSpec0` | [descriptive; static in Pad] Status decoder installed by PADSetSpec(0) (address stored at 801EA32C). |
| `801EA4D4` | `PADInternal_MakeStatusSpec1` | [descriptive; static in Pad] Status decoder installed by PADSetSpec(1). |
| `801EA648` | `PADInternal_MakeStatusSpec2` | [descriptive; static in Pad] Status decoder installed by PADSetSpec(2..5); also the default in data. |
| `801EAAB8` | `PADInternal_OnReset` | [descriptive; static in Pad] Reset function (address in data): disables polling, waits for SI idle (SIInternal_IsBusy), restarts the reset sequence (801E895C, PADInternal_ResetNextChannel), returns TRUE when done. |
| `801EAEF4` | `AIInternal_SetStreamSampleRate` | [descriptive; static in ai] Saves stream volume/state, toggles the AI control rate bit (0xCC006C00) with 801EB2F8 under interrupts-off, restores state; called by AISetStreamSampleRate and AIInit. |
| `801EB194` | `AIInternal_StreamInterruptHandler` | [descriptive; static in ai] Installed by AIInit: acks the AI stream interrupt in 0xCC006C00 and calls the stream callback under a temporary OSContext. |
| `801EB210` | `AIInternal_DMAInterruptHandler` | [descriptive; static in ai] Installed by AIInit: acks the AI DMA bit in the DSP control register 0xCC00500A and calls the DMA callback via 801EB2A0 under a temporary OSContext. |
| `801EB2A0` | `AIInternal_CallbackOnOwnStack` | [descriptive; static in ai] Swaps r1 to a private stack (lbl_804D9750), calls the AI DMA callback, restores r1. |
| `801EB2F8` | `AIInternal_CalibrateSampleRateSwitch` | [descriptive; static in ai] Times AI control register toggles with OSGetTime to resynchronise the sample counter when the DSP sample rate changes; called by AISetStreamPlayState, AISetDSPSampleRate, 801EAEF4. |
| `801EB77C` | `ARInternal_InterruptHandler` | [descriptive; static in ar] Installed by ARInit: acks the ARAM DMA bit in 0xCC00500A and calls the AR DMA callback under a temporary OSContext. |
| `801EB7F4` | `ARInternal_ProbeSize` | [descriptive; static in ar] Writes/reads test patterns (0xDEADBEEF family) through ARAM DMA to detect the installed ARAM size; only caller ARInit. |
| `801EC6C0` | `ARQInternal_ServiceQueue` | [descriptive; static in arq] Pops the next pending request (high, then low priority chunked) and starts its ARStartDMA; called by ARQPostRequest and the DMA callback. |
| `801EC7C0` | `ARQInternal_DefaultCallback` | [descriptive; static in arq] Empty function used by ARQPostRequest (801EC944) when the caller passes no callback. |
| `801EC7C4` | `ARQInternal_DMACallback` | [descriptive; static in arq] AR DMA completion: calls the finished request's callback, advances chunked low-priority requests, then services the queue (801EC6C0). |
| `801ECAA0` | `CARDInternal_DefaultCallback` | [descriptive; static in CARD] Empty function (blr) whose address CARDMountAsync (801EFC64) and the format worker (801F05DC) use when no callback is given; first function of the CARD library. |
| `801ECAA4` | `CARDInternal_SyncCallback` | [descriptive; static in CARD] (chan) OSWakeupThread(&card[chan].threadQueue) (control block +0x8C); passed by the synchronous wrappers (e.g. CARDFormat) to their async versions. |
| `801ECAD8` | `CARDInternal_ExtHandler` | [descriptive; static in CARD] EXI external (card removed) handler set by CARDMountAsync: marks the card detached (-3, NOCARD), clears the EXI callback, cancels the alarm and calls pending callbacks with -3. |
| `801ECBA4` | `CARDInternal_ExiHandler` | [descriptive; static in CARD] EXI interrupt handler: cancels the timeout alarm, EXILock, reads and clears the card status (801ECFB4/801ED0A4), retries (801ED1F4) or completes with an error (-5 IOERROR) and calls the transfer callback. |
| `801ECCBC` | `CARDInternal_TxHandler` | [descriptive; static in CARD] EXI DMA-complete callback used by read/write/retry: EXIDeselect, EXIUnlock, then calls the transfer callback with 0 or -3 when the card is gone (EXIProbe). |
| `801ECD64` | `CARDInternal_UnlockedHandler` | [descriptive; static in CARD] EXI-unlock callback: if the card is still present (EXIProbe) restarts the pending command, else completes with -3. |
| `801ECDE8` | `CARDInternal_ReadCardID` | [descriptive; static in CARD] (chan, u32* id) EXISelect, sends the 2-byte 0x0000 ID command, reads 4 bytes, EXIDeselect; returns -3 on EXI failure or -2 for an invalid ID; used by mount. |
| `801ECEF4` | `CARDInternal_EnableInterrupt` | [descriptive; static in CARD] (chan, enable) sends card command 0x81010000 (enable) or 0x81000000 (disable) over EXI. |
| `801ECFB4` | `CARDInternal_ReadStatus` | [descriptive; static in CARD] (chan, u8* status) sends command 0x83 and reads the status byte over EXI. |
| `801ED0A4` | `CARDInternal_ClearStatus` | [descriptive; static in CARD] (chan) sends command 0x89 (clear status) over EXI. |
| `801ED150` | `CARDInternal_TimeoutHandler` | [descriptive; static in CARD] Alarm handler armed by 801ED1F4/801ED530: clears the EXI callback and completes the operation with -5 (IOERROR). |
| `801ED1F4` | `CARDInternal_Retry` | [descriptive; static in CARD] Re-issues the current card command: EXISelect, arms the timeout alarm (801ED150) for erase/write, sends the command (EXIImmEx) and, for data commands, starts EXIDma with 801ECCBC. |
| `801ED420` | `CARDInternal_UnlockedRetryCallback` | [descriptive; static in CARD] EXI-unlock callback that EXILocks again and calls 801ED1F4. |
| `801ED530` | `CARDInternal_StartCommand` | [descriptive; static in CARD] (chan, callback, ...) EXILock (registering 801ED420/801ECD64 if busy), EXISelect, arms the timeout alarm for erase/write; common start of read/write/erase. |
| `801ED6D0` | `CARDInternal_ReadSegment` | [descriptive; static in CARD] (chan, callback) builds card command 0x52 (read) with the sector address, starts it (801ED530), sends it and DMAs 0x200 bytes with 801ECCBC. |
| `801ED808` | `CARDInternal_WritePage` | [descriptive; static in CARD] (chan, callback) builds card command 0xF2 (page program), starts it and DMAs 0x80 bytes with 801ECCBC. |
| `801ED928` | `CARDInternal_EraseSector` | [descriptive; static in CARD] (chan, addr, callback) builds card command 0xF1 (sector erase) and sends it; used by write, format, FAT/dir update. |
| `801EDA94` | `CARDInternal_SetDiskIDPointer` | [descriptive; not the header CARDSetDiskID(chan, id), which takes two arguments] (id) stores id, or a default ID block when NULL, in a global; CARDInit calls it with 0x80000000. |
| `801EDAB0` | `CARDInternal_GetControlBlock` | [descriptive; static in CARD] (chan, CARDControl** out) validates chan (0..1, else -128), checks attached (-3) and busy (-1), marks the block busy (result=-1) and returns it. |
| `801EDB60` | `CARDInternal_PutControlBlock` | [descriptive; static in CARD] (card, result) stores result into the control block when attached and returns result; 23 callers. |
| `801EDCD0` | `CARDInternal_Sync` | [descriptive; static in CARD] (chan) OSSleepThread on the control block queue until result != -1 (busy), returns it; used by every synchronous CARD API. |
| `801EDD68` | `CARDInternal_OnReset` | [descriptive; static in CARD] Reset function (address in data): CARDUnmount(0) and CARDUnmount(1), returning FALSE while either is busy. |
| `801EDDB8` | `CARDInternal_ReadCallback` | [descriptive; static in CARD] Continues a multi-segment read (+0xD0/+0xD4 counters) via 801ED6D0 or finishes and calls the user callback. |
| `801EDE94` | `CARDInternal_Read` | [descriptive; static in CARD] (chan, addr, length, dst, callback) sets up the transfer and calls 801ED6D0 with 801EDDB8. |
| `801EDEF8` | `CARDInternal_WriteCallback` | [descriptive; static in CARD] Continues a multi-page write via 801ED808 or finishes and calls the user callback. |
| `801EDFD4` | `CARDInternal_Write` | [descriptive; static in CARD] (chan, addr, length, src, callback) sets up the transfer and calls 801ED808 with 801EDEF8. |
| `801EE038` | `CARDInternal_GetFatBlock` | [descriptive; static in CARD] Returns card->currentFat (+0x88). |
| `801EE040` | `CARDInternal_WriteFatCallback` | [descriptive; static in CARD] After the FAT block is written swaps the current/backup FAT copies (memcpy 0x2000) and calls the pending callback. |
| `801EE114` | `CARDInternal_EraseFatCallback` | [descriptive; static in CARD] After erasing the FAT sector writes the 0x2000-byte FAT via CARDInternal_Write (callback 801EE040). |
| `801EE1DC` | `CARDInternal_AllocBlocks` | [descriptive; static in CARD] (chan, count, callback) walks the FAT free chain, links count blocks (0xFFFF terminator), updates the free count and commits with 801EE2F4; returns -9 INSSPACE/-6 BROKEN. |
| `801EE2F4` | `CARDInternal_UpdateFat` | [descriptive; static in CARD] (chan, fat, callback) increments the check code, recomputes the checksum (801EE604), DCStoreRange and erases the FAT sector (801ED928 with 801EE114). |
| `801EE3A0` | `CARDInternal_GetDirBlock` | [descriptive; static in CARD] Returns card->currentDir (+0x84). |
| `801EE3A8` | `CARDInternal_WriteDirCallback` | [descriptive; static in CARD] After the directory block is written swaps current/backup directory copies (memcpy 0x2000) and calls the pending callback. |
| `801EE478` | `CARDInternal_EraseDirCallback` | [descriptive; static in CARD] After erasing the directory sector writes the 0x2000-byte directory (callback 801EE3A8). |
| `801EE540` | `CARDInternal_UpdateDir` | [descriptive; static in CARD] (chan, callback) increments the directory check code, checksums (801EE604), DCStoreRange and erases the directory sector (callback 801EE478). |
| `801EE604` | `CARDInternal_CheckSum` | [descriptive; static in CARD] (ptr, length, u16* sum, u16* inv) sums 16-bit words and their complements (unrolled by 8). |
| `801EE7B4` | `CARDInternal_VerifyID` | [descriptive; static in CARD] Checks the card ID block against SRAM flash ID (__OSLockSramEx), DTV status (801DDAB8) and checksums; called by mount verification and CARDCheckExAsync. |
| `801EEA38` | `CARDInternal_VerifyDir` | [descriptive; static in CARD] Checksums both directory copies, picks the valid/newer one (memcpy to repair). |
| `801EEC78` | `CARDInternal_VerifyFat` | [descriptive; static in CARD] Checksums both FAT copies, picks the valid/newer one and recounts free blocks. |
| `801EEEFC` | `CARDInternal_VerifyAll` | [descriptive; static in CARD] Calls 801EE7B4, 801EEA38, 801EEC78 and combines the results; called from the mount callback. |
| `801EF6F0` | `CARDInternal_DoMount` | [descriptive; static in CARD] Mount state machine step: EXIProbe/attach, read card ID (801ECDE8), SRAM flash ID check, unlock via DspCardUnlock_Start, enable interrupt (801ECEF4), then reads system blocks (801EDE94). |
| `801EFAA8` | `CARDInternal_MountCallback` | [descriptive; static in CARD] Advances the mount step (+0xD0): verifies (801EEEFC) after loading, re-enters 801EF6F0, or detaches on error (801EFD80); called from DspCardUnlock_DspDone. |
| `801EFD80` | `CARDInternal_DoUnmount` | [descriptive; static in CARD] (chan, result) under interrupts-off clears the EXI callback, EXIDetach, cancels the alarm and marks the card unattached. |
| `801EFEC8` | `CARDInternal_FormatCallback` | [descriptive; static in CARD] Format sequence: erase each of the 5 system sectors and write the 0x2000-byte header/dir/FAT images, then copies them to the working buffers and completes. |
| `801F000C` | `CARDInternal_FormatAsync` | [descriptive; aurora card.h declares only CARDFormat] (chan, callback) builds the ID block (SRAM, OSGetTime-based serial, DTV status), empty dirs and FATs, then starts the erase chain (801EFEC8); only caller CARDFormat. |
| `801F06AC` | `CARDInternal_CompareFileName` | [descriptive; static in CARD] (dirent, name) compares dirent+0x8 with name for up to 32 chars; TRUE on match. |
| `801F0714` | `CARDInternal_CheckFileAccess` | [descriptive; static in CARD] (card, dirent) memcmp of game code and company against the disk ID; returns 0 or -10 (NOPERM). |
| `801F07A0` | `CARDInternal_CheckPublicFile` | [descriptive; static in CARD] (dirent) returns -4 (NOFILE) for an empty entry (0xFF), 0 when the public permission bit (0x34 & 0x4) is set, else -10. |
| `801F0998` | `CARDInternal_CreateCallback` | [descriptive; static in CARD] After block allocation fills the new directory entry (name, game/company, OSGetTime seconds via 64-bit divide) and updates the directory (801EE540). |
| `801F0D28` | `CARDInternal_Seek` | [descriptive; static in CARD] (fileInfo, length, offset, CARDControl** out) validates the file, walks the FAT to the block containing offset; used by CARDReadAsync/CARDWriteAsync. |
| `801F0EE0` | `CARDInternal_ReadFileCallback` | [descriptive; static in CARD] Continues a file read across FAT-linked blocks with 801EDE94. |
| `801F119C` | `CARDInternal_WriteFileCallback` | [descriptive; static in CARD] After each block write advances to the next block (erase 801ED928 with 801F130C) or updates the entry time and directory (801EE540). |
| `801F130C` | `CARDInternal_EraseFileBlockCallback` | [descriptive; static in CARD] After erasing a block writes the next chunk with CARDInternal_Write (callback 801F119C). |
| `801F1514` | `CARDInternal_UpdateIconOffsets` | [descriptive; static in CARD] (dirent, CARDStat*) computes banner and per-icon image/TLUT offsets from the format fields; called by CARDGetStatus and CARDSetStatusAsync. |
| `801F29CC` | `GXInternal_CPUFifoInterruptHandler` | [descriptive; static in GXFifo] Installed by __GXFifoInit (801F2F78): on CP high-watermark suspends the current thread and switches interrupt enables (801F3048/801F3094); on low-watermark resumes it. |
| `801F2B74` | `GXInitFifoPtrs` | GXFifo.h `void GXInitFifoPtrs(GXFifoObj* fifo, void* readPtr, void* writePtr)`: under interrupts-off stores read at fifo+0x14, write at +0x18 and count=write-read (wrapped by size at +0x8) at +0x1C; GXInitFifoBase calls it with (fifo, base, base). |
| `801F2BE4` | `GXInitFifoLimits` | GXFifo.h `void GXInitFifoLimits(GXFifoObj* fifo, u32 hiWaterMark, u32 loWaterMark)`: stores r4 at fifo+0xC and r5 at +0x10; GXInitFifoBase calls it with (size-0x4000, (size/2)&~31). |
| `801F2E78` | `GXSaveCPUFifo` | GXFifo.h `void GXSaveCPUFifo(GXFifoObj* fifo)`: one-argument wrapper that calls the internal save routine 801F2E98 (GXFlush then reads the CPU FIFO pointers back into the object); GXBeginDisplayList calls it before redirecting the CPU FIFO. |
| `801F2E98` | `GXInternal_SaveCPUFifoState` | [descriptive; static in GXFifo] (fifo) under interrupts-off GXFlush()es and reads the PI FIFO base/end/write pointers back into the fifo object (+0x0/+0x4/+0x18/+0x14/+0x1C); called by GXSaveCPUFifo and GXEndDisplayList. |
| `801F2FB8` | `GXInternal_EnableFifoRead` | [descriptive; static in GXFifo] Sets bit 0 (GP read enable) in the cached CP control word (gx+0x8) and writes it to the CP control register (__cpReg+2); called by GXSetGPFifo. |
| `801F2FE0` | `GXInternal_DisableFifoRead` | [descriptive; static in GXFifo] Clears bit 0 of the cached CP control word and writes it to __cpReg+2; called by GXSetGPFifo. |
| `801F3004` | `GXInternal_SetFifoLink` | [descriptive; static in GXFifo] (u8 enable) sets/clears bit 4 (CPU/GP FIFO link) of the CP control word and writes it; called by GXSetCPUFifo/GXSetGPFifo. |
| `801F3048` | `GXInternal_SetFifoIntEnable` | [descriptive; static in GXFifo] (u8 hi, u8 lo) sets bits 2/3 (overflow/underflow interrupt enable) of the CP control word and writes __cpReg+2. |
| `801F3094` | `GXInternal_ClearFifoInt` | [descriptive; static in GXFifo] (u8 hi, u8 lo) sets bits 0/1 of the cached CP clear word (gx+0x10) and writes __cpReg+4. |
| `801F30E0` | `GXGetCPUFifo` | GXFifo.h `GXFifoObj* GXGetCPUFifo(void)`: returns the global that GXSetCPUFifo stores its fifo argument in (lbl_804D97F8); called by GXBeginDisplayList. |
| `801F30E8` | `GXInternal_ComputeVertexSize` | [descriptive; static in GXAttr] Derives the per-attribute byte sizes from the cached vertex descriptor words (gx+0x14/0x18) for the vertex-limit calculation; only caller 801F38D4. |
| `801F38D4` | `GXInternal_FlushVtxDesc` | [descriptive; static in GXAttr] Writes the cached vertex descriptor to CP registers 0x50 and 0x60 (VCD lo/hi) and the vertex-count limit; called by the dirty-state flush and GXBegin. |
| `801F4384` | `GXInternal_FlushVtxAttrFmt` | [descriptive; static in GXAttr] For each of the 8 vertex formats whose dirty bit is set, writes the cached VAT words to CP registers 0x70/0x80/0x90; called by the dirty-state flush and GXBegin. |
| `801F4BD0` | `GXPixModeSync` | GXManage.h `void GXPixModeSync(void)`: no arguments, re-sends the cached PE control BP register (gx+0x1DC, the value GXSetZCompLoc/GXSetPixelFmt build) through FIFO command 0x61 and sets the BP-sent flag; called from game draw code before EFB tricks. |
| `801F4D34` | `GXInternal_PETokenInterruptHandler` | [descriptive; static in GXMisc] Installed by __GXPEInit: reads the PE token (0xE), acks the token interrupt and calls the draw-sync callback under a temporary OSContext. |
| `801F4DBC` | `GXInternal_PEFinishInterruptHandler` | [descriptive; static in GXMisc] Installed by __GXPEInit: acks the PE finish interrupt, sets the draw-done flag, calls the draw-done callback and wakes the waiting thread queue. |
| `801F4EC0` | `GXInternal_FlushDirtyState` | [descriptive; static in GXGeometry] Checks the dirty mask at gx+0x4F0 and calls the per-group flushers (801F72AC, 801F79F8, 801F5254, 801F38D4, 801F4384), then clears it; called by GXFlush, GXBegin and the display-list functions. |
| `801F5028` | `GXInternal_SendFlushPrimitive` | [descriptive; static in GXGeometry] Writes a dummy primitive (0x98 with the current vertex limit/size from gx) to the FIFO so the CP flushes; called by GXBegin and GXCallDisplayList. |
| `801F5254` | `GXInternal_SendGenMode` | [descriptive; static in GXGeometry] Writes the cached GEN_MODE BP register (gx+0x204) via FIFO command 0x61 and sets the BP-sent flag. |
| `801F6828` | `GXInternal_GetTexCopyFormatParams` | [descriptive; static in GXFrameBuf] Maps a texture-copy format to its block width/height, Z/colour and intensity flags; only caller GXSetTexCopyDst. |
| `801F6D28` | `GXInternal_LoadTexObjToRegion` | [descriptive; static in GXTexture] (obj, region, id) writes the texture mode/image/TLUT BP registers for map id from the object and region, updating the cached texmap sizes; only caller GXLoadTexObj. |
| `801F71E0` | `GXInternal_SetTexCoordScaleRegs` | [descriptive; static in GXTexture] (coord, texmap) writes the BP SU scale registers for one texture coordinate from the cached texmap width/height (gx+0xB8/0xD8). |
| `801F72AC` | `GXInternal_FlushTexCoordScale` | [descriptive; static in GXTexture] For each texture coordinate referenced by TEV/indirect stages calls 801F71E0; called by the dirty-state flush and GXBegin. |
| `801F79F8` | `GXInternal_FlushIndirectTexMask` | [descriptive; static in GXBump] Builds the indirect texture-map mask from the indirect orders (gx+0x120) and writes the resulting BP mask register through FIFO command 0x61; called by the dirty-state flush and GXBegin. |
| `801F8698` | `GXInternal_BuildFogRangeAdjTable` | [descriptive; public SDK utility but not declared in the aurora headers] (GXFogAdjTable* table, u16 width, const f32 projmtx[4][4]) reads projmtx[2][2], [2][3], [3][3] (offsets 0x28/0x2C/0x3C) and computes 10 u16 range-adjust factors, converting with the doubl |
| `801F8DF8` | `GXInternal_SubdivideSphereTriangle` | [descriptive; static in GXDraw] (v0, v1, v2, u8 depth) recursive: emits a normalised triangle (GXBegin 0x90 TRIANGLES) at depth 0, else splits into 4 and recurses; only caller GXDrawSphere1. |
| `801F91AC` | `GXDrawCylinder` | GXDraw.h `void GXDrawCylinder(u8 numEdges)`: saves/restores vertex descriptors, sets POS+NRM direct, one GXBegin(0x98 TRIANGLESTRIP) for the side then two GXBegin(0xA0 TRIANGLEFAN) caps; debug-draw callers pass 0x20. |
| `801F9878` | `GXInternal_EmitCubeFace` | [descriptive; static in GXDraw] Writes four position+normal vertices of one cube face straight to the FIFO (0xCC008000); called six times by GXDrawCube. |
| `801F9A90` | `GXDrawCube` | GXDraw.h `void GXDrawCube(void)`: no arguments, saves vertex state (incl. NBT/TEX0 descriptors), GXBegin(0x80 QUADS) then six calls to the face emitter 801F9878. |
| `801F9CE0` | `GXDrawSphere1` | GXDraw.h `void GXDrawSphere1(u8 depth)`: u8 argument kept in r28, saves vertex state, sets POS/NRM, then calls the recursive triangle subdivider 801F8DF8 (GXBegin 0x90 TRIANGLES) with depth; debug-draw caller passes a u8. |
| `801F9DF4` | `GXInternal_EmptyViewportHook` | [descriptive; static] Empty function (blr) called by GXSetViewportJitter. |
| `801FA0D8` | `GXInternal_WriteMtx3x4` | [descriptive; static in GXTransform] (src, fifo) paired-single copy of 12 floats to the FIFO; used by GXLoadPosMtxImm and GXLoadTexMtxImm. |
| `801FA10C` | `GXInternal_WriteNrmMtx3x3From3x4` | [descriptive; static in GXTransform] Copies the upper-left 3x3 of a 3x4 matrix (9 floats) to the FIFO; used by GXLoadNrmMtxImm. |
| `801FA140` | `GXInternal_WriteMtx3x3` | [descriptive; static in GXTransform] Copies 9 contiguous floats (a 3x3 matrix) to the FIFO; used by 801FA20C. |
| `801FA16C` | `GXInternal_WriteMtx2x4` | [descriptive; static in GXTransform] Copies 8 floats (2x4 texture matrix) to the FIFO; used by GXLoadTexMtxImm. |
| `801FA20C` | `GXInternal_LoadNrmMtxImm3x3` | [descriptive; public-looking SDK function but not declared in the aurora headers] (const f32 mtx[3][3], u32 id) same XF write header as GXLoadNrmMtxImm (0x10, 0x80000\|(0x400+id*3)) but sends a packed 3x3 matrix via 801FA140; called by J3DSys_LoadNrmMtx33. |
| `801FA568` | `GXInternal_SendMatrixIndex` | [descriptive; static in GXTransform] Writes the cached matrix-index words to CP (0x30/0x40) and XF (0x1018/0x1019); called by GXSetTexCoordGen2 and GXSetCurrentMtx. |
| `80200260` | `Runtime_DestroyNewArray` | [descriptive; C++ runtime helper, no header] (block, dtor) reads element size (block-8) and count (block-4), calls dtor(elem, -1) from last to first, then frees block-8 (JKRHeap_Free); 30 callers in game delete[] paths. |
| `802002DC` | `Runtime_DestroyArray` | [descriptive; C++ runtime helper] (ptr, dtor, size, count) calls dtor(elem, -1) for count elements from the end; called by game destructors for member arrays. |
| `80200354` | `Runtime_ConstructArray` | [descriptive; C++ runtime helper] (ptr, ctor, dtor, size, count) calls ctor(elem, 1) for each element with a cleanup record for partial construction; 31 static-init callers. |
| `8020050C` | `Runtime_ConstructNewArray` | [descriptive; C++ runtime helper] (block, ctor, dtor, size, count) stores size and count in the 8-byte header, then constructs each element; returns block+8; 40 callers (new[] paths). |
| `80200840` | `Runtime_CallUnexpectedHandler` | [descriptive; C++ runtime helper] Calls the handler pointer at lbl_804D7F84 (initialised to 80200890). |
| `80200868` | `Runtime_CallTerminateHandler` | [descriptive; C++ runtime helper] Calls the handler pointer at lbl_804D7F80 (initialised to 802008B8). |
| `80200890` | `Runtime_DefaultUnexpectedHandler` | [descriptive; C++ runtime helper] Default value of lbl_804D7F84: calls the terminate handler (lbl_804D7F80). |
| `802008B8` | `Runtime_DefaultTerminateHandler` | [descriptive; C++ runtime helper] Default value of lbl_804D7F80: calls abort (80202864). |
| `802008D8` | `Runtime_CallMemberFunctionPtr` | [descriptive; C++ runtime helper] Pointer-to-member-function call thunk: r12 -> {this delta, vtable offset, func/vtable index}; adjusts r3, resolves virtual calls through the vtable, then bctr; 298 callers. |
| `80200900` | `Runtime_DynamicCast` | [descriptive; C++ runtime helper] Walks the RTTI/class-hierarchy records of the object and target type; on failure for reference casts throws std::bad_cast (strings "!std::exception!!std::bad_cast!!", __vt__Q23std8bad_cast, via 80200CE8); 71 callers. |
| `80200CE8` | `Runtime_Throw` | [descriptive; C++ runtime helper] Saves r13-r31, f14-f31, CR and the caller frame into a throw context and calls the throw handler 80200DE0; used by the dynamic cast and unexpected-exception paths. |
| `80200DE0` | `Runtime_ThrowHandler` | [descriptive; C++ runtime helper] Unwinds frames using the exception tables (helpers 80200614, 8020147C, 80201BE0, 80201DFC) looking for a matching catch; calls terminate (80200868) when none is found. |
| `80201230` | `Runtime_HandleUnexpectedException` | [descriptive; C++ runtime helper] Calls the unexpected handler (80200840) and rethrows; if that fails throws std::bad_exception ("!std::exception!!std::bad_exception!!" strings, __vt__Q23std13bad_exception), finally calls terminate. |
| `802020E4` | `Runtime_DoubleToU32` | [descriptive; compiler runtime helper] Converts f1 to unsigned 32-bit: 0 below 0, 0xFFFFFFFF at/above 2^32, fctiwz with a 2^31 bias for values >= 2^31; 36 callers. |
| `802022C4` | `Runtime_Div64Signed` | [descriptive; compiler runtime helper] Signed 64-bit divide (r3:r4 / r5:r6): negates negative operands, shift-subtract loop, fixes the sign; sits between __div2u and __mod2u; callers include InsertAlarm and OSTicksToCalendarTime. |
| `802024E0` | `Runtime_Mod64Signed` | [descriptive; compiler runtime helper] Signed 64-bit remainder (sign of the dividend), placed after __mod2u; caller OSTicksToCalendarTime. |
| `802025EC` | `Runtime_Shl64` | [descriptive; compiler runtime helper] 64-bit left shift of r3:r4 by r5 (slw/srw combination); callers include VIFlush and the VI retrace handler. |
| `80202610` | `Runtime_ShrU64` | [descriptive; compiler runtime helper] 64-bit logical right shift of r3:r4 by r5. |
| `80202634` | `Runtime_ShrS64` | [descriptive; compiler runtime helper] 64-bit arithmetic right shift of r3:r4 by r5 (sraw); callers PADInit, CARD ID verify and format. |
| `802026D8` | `MSLInternal_ExitAfterAbort` | [descriptive; not ISO C] (status) runs the atexit table, __kill_critical_regions, the console-exit hook, then _ExitProcess; skips global destructors and stdio flushing (unlike exit); only caller abort. |
| `80202864` | `abort` | ISO C 7.20.4.1 abort(): calls raise(1) (8020507C, the SIGABRT slot of the 6-entry signal table), sets the __aborting flag that exit() checks, then calls the atexit-only exit path 802026D8(1); reached from the default terminate handler 802008B8. |
| `80202898` | `MSLInternal_DoubleToDecimal` | [descriptive; static in the printf float code] Converts a double to a decimal digit record (uses frexp 80205C70); only caller float2str. |
| `80202C4C` | `abs` | ISO C 7.20.6.1 abs(int): `if (x < 0) x = -x; return x` (cmpwi/bgelr/neg); called from game code. |
| `80202D60` | `toupper` | ISO C 7.4.2.2 toupper(int c): returns -1 (EOF) for -1, else indexes CType_ToUpperTable with (u8)c; called by the strtol/strtoul scanner 80205728 when reading hex digits. |
| `80202D88` | `tolower` | ISO C 7.4.2.1 tolower(int c): EOF passthrough, else CType_ToLowerTable[(u8)c]; called by DVDConvertPathToEntrynum and the JKRArchive name hashers (case-insensitive paths). |
| `802030C8` | `memcmp` | ISO C 7.21.4.1 memcmp(s1, s2, n): byte loop over n, returns -1/1 on the first unsigned mismatch, 0 at the end; used by CARDOpen/CARDCreateAsync (gamecode/company compare) and the DVD disk-ID check. |
| `80203214` | `MSLInternal_CopyLongsRevUnaligned` | [descriptive; static memmove helper] Backward copy for differently aligned buffers (byte head, then shifted word merges with slw/srw, pre-decrementing pointers); called by memmove. |
| `802032C4` | `MSLInternal_CopyLongsUnaligned` | [descriptive; static memmove helper] Forward copy for differently aligned buffers (shifted word merges, pre-incrementing pointers). |
| `80203388` | `MSLInternal_CopyLongsRevAligned` | [descriptive; static memmove helper] Backward word copy (8 words per loop) for co-aligned buffers. |
| `80203434` | `MSLInternal_CopyLongsAligned` | [descriptive; static memmove helper] Forward word copy (8 words per loop) for co-aligned buffers. |
| `802034F4` | `sprintf` | ISO C 7.19.6.6 sprintf(char* s, const char* fmt, ...): varargs prologue with 2 fixed GPR args (va gpr=2), calls __pformatter with the string-write callback 80203784 and an unbounded limit (-1), then NUL-terminates. |
| `802035C8` | `snprintf` | ISO C 7.19.6.5 snprintf(char* s, size_t n, const char* fmt, ...): 3 fixed GPR args (va gpr=3), __pformatter with limit n, terminator at min(count, n-1). |
| `80203698` | `vsnprintf` | ISO C 7.19.6.12 vsnprintf(char* s, size_t n, const char* fmt, va_list ap): passes the caller's va_list (r6) straight to __pformatter with the string-write callback and limit n, terminator at min(count, n-1); callers are J2DPrint/JUTDirectPrint printf-style wra |
| `80203784` | `MSLInternal_StringWriteCallback` | [descriptive; static] Output callback that sprintf/snprintf/vsnprintf pass to __pformatter: memcpy()s the chunk into the destination buffer within the remaining limit. |
| `802044B0` | `MSLInternal_RoundDecimal` | [descriptive; static in the printf float code] Rounds a decimal digit record to n digits (carry propagation over ASCII '0'..'9'); only caller float2str. |
| `80204FEC` | `MSLInternal_StringScanCallback` | [descriptive; static] Character source for the string-to-number scanner: action 0 = get next char (EOF at NUL), 1 = unget, 2 = query EOF; passed by strtol/strtoul/atoi to 80205728. |
| `8020507C` | `raise` | ISO C 7.14.2.1 raise(int sig): rejects sig outside 1..6 with -1, reads handler table[sig-1], resets the slot to SIG_DFL (0) unless it is SIG_IGN (1), returns 0 for SIG_IGN, calls exit(0) for SIG_DFL, otherwise calls the handler with sig and returns 0. |
| `8020558C` | `strtol` | ISO C 7.20.1.4 strtol(const char* nptr, char** endptr, int base): calls the shared scanner 80205728 with max 0x7FFFFFFF, stores nptr+consumed into *endptr when non-NULL, clamps to LONG_MAX/LONG_MIN and sets errno (lbl_804D9848) to 34 (ERANGE) on overflow, nega |
| `8020567C` | `strtoul` | ISO C 7.20.1.4 strtoul(const char* nptr, char** endptr, int base): same scanner and endptr handling as strtol, but on overflow sets errno=34 and returns ULONG_MAX (-1); negates the result when '-' was read (the ISO behaviour for unsigned). |
| `80205728` | `MSLInternal_StrToULongScan` | [descriptive; static] Core scanner for strtol/strtoul: skips white space, reads the sign and 0/0x prefixes, accumulates digits in the given base (toupper for hex) with overflow detection, reports chars consumed/negative/overflow. |
| `80205A70` | `MSLInternal_ConsoleClose` | [descriptive; static] Console close procedure in the stdio file table (third pointer of each std stream entry): returns 0. |
| `80205A78` | `MSLInternal_ConsoleWrite` | [descriptive; static] Console write procedure (second pointer in the stdio file table): initialises the console UART (801E17D0) and writes via 801E1820. |
| `80205B10` | `MSLInternal_ConsoleRead` | [descriptive; static] Console read procedure (first pointer in the stdio file table): initialises the UART and calls the read stub 801E1818. |
| `80205C70` | `frexp` | ISO C 7.12.6.4 frexp(double value, int* exp): returns 0/inf/nan unchanged with *exp=0, scales subnormals by 2^54 (exp -54), stores (biased exponent - 0x3FE) to *exp and returns the value with its exponent field set to 0x3FE (mantissa in [0.5,1)); used by the f |
| `80205F28` | `MSLInternal_InvSqrtf` | [descriptive; static in the math library] Returns 1/sqrt(x) for x > 0 by frsqrte plus three Newton steps (0.5*y*(3-x*y*y)); returns the NaN/inf constants for x <= 0; only caller the acos routine 80205F98. |
| `802060B4` | `floorf` | ISO C 7.12.9.2 floorf(float x): single-precision code (stfs/lfs), truncates via fctiwz when \|x\| < 2^24 (0x4B800000), subtracts 1 when x is negative and had a fraction. |
| `8020615C` | `ceilf` | ISO C 7.12.9.1 ceilf(float x): identical to floorf at 802060B4 except it adds 1 when x is positive and had a fraction. |
| `80206204` | `tanf` | ISO C 7.12.4.7 tanf(float x): returns sinf(x)/cosf(x) (calls 80206268 and 80206248, single fdivs); called by C_MTXPerspective/C_MTXLightPerspective on 0.5*fovY. |
| `80206248` | `cosf` | ISO C 7.12.4.5 cosf(float x): thin wrapper whose only work is `bl cos`; called by tanf. |
| `80206268` | `sinf` | ISO C 7.12.4.6 sinf(float x): thin wrapper whose only work is `bl sin`; called by tanf. |
| `802065C0` | `MSLInternal_InitMathConstants` | [descriptive; static initialiser] Listed in the constructor table: copies four float constants (0.25, 0.02324, 1.7e-7, 1.9e-11) from 80217C28 into lbl_80396778. |

</details>

### Round 5: particle emitters, effect classes, kh* ghosts, audio update (0x80160000-0x801ADEE4)

Descriptive names (ours). Effect vtable slots are named from the emitter flag word at +0xBE as ParticleMgr_Update and ParticleMgr_Draw read it (0x2 emit, 0x4 update, 0x8 draw, 0x10 free when empty, 0x20 free now, 0x100 stopped): +0xC SetMtx, +0x10 SetPos, +0x14 SetScale, +0x18 Show, +0x1C Hide, +0x20 Pause, +0x24 Resume, +0x28 Release, +0x2C Kill, +0x30 IsFree, +0x34 IsEmpty, applied the same way across LPSDynamics and the PE*/Elem*/Mdl* effect classes. Callback overrides: LPSCallBack1 slot +8 runs once per emitter per frame (*_OnEmitterUpdate), LPSCallBack2 slot +8 once per particle (*_OnParticleUpdate). kh* state handlers are named from what their bodies do.

205 names.

<details><summary>Table</summary>

| Address | Name | Evidence |
|---|---|---|
| `80160064` | `ParticleMgr_ReloadEmitter` | re-initialises an already active emitter from a new 'KH_E' pcr resource and texture(s) (same field set-up and fn_8015EE98 call as ParticleMgr_Emit, without taking a new emitter); caller PECandleMgr_PlayNamed after it builds "<arg>.pcr". |
| `80160884` | `DataSelect_SetupCamera` | only caller DataSelect_Draw: copies eye/target/up vectors from lbl_8020D0D8 into Camera_Main (+0, +0x48, +0xC), calls Camera_UpdateView, stores four perspective constants at +0x90..+0x9C and calls Camera_SetPerspective. |
| `80160AF4` | `LPSChild_Dtor` | element destructor paired with fn_80160B34 for the 0x2C-byte nodes in ParticleMgr_Init (operator delete when the flag is set). |
| `80160B34` | `LPSChild_Ctor` | element constructor of the 0x2C-byte nodes ParticleMgr_Init links into the free list +0xB5C (count +0xB64); fn_8015F450 moves them into an emitter (count +0xB0) and ParticleMgr_Update prints 0x400 - free count as "Chldn". |
| `80160C34` | `LPSParticle_ClearFields` | zeroes the position/velocity floats, counters and colour bytes of a 0x64-byte particle node (sets +0x48 to a constant); used on the list-head particle embedded at emitter +8 by LPSDynamics_Ctor and StaticInit_ParticleMgr. |
| `80160EC4` | `LPSDynamics_SetMtx` | EffectBase slot 3 (+0xC, the matrix-placement slot: MdlEffectBase's copies the given 3x4 matrix into its model, PEBurstVacuum's places its children from it); empty for LPSDynamics. |
| `80160EC8` | `LPSDynamics_SetPos` | EffectBase slot 4 (+0x10, the MdlEffectBase_SetPos slot): copies the first vector to the emitter position +0x214 (the field ParticlePool_Spawn writes) and the second to +0x220. |
| `80160EFC` | `LPSDynamics_Show` | EffectBase slot 6 (+0x18): sets bit 0x8 of the emitter flags +0xBE, the bit ParticleMgr_Draw requires before drawing an emitter. |
| `80160F0C` | `LPSDynamics_Hide` | EffectBase slot 7 (+0x1C): clears bit 0x8 of +0xBE, so ParticleMgr_Draw skips the emitter. |
| `80160F1C` | `LPSDynamics_Pause` | EffectBase slot 8 (+0x20): clears bits 0x2 and 0x4 of +0xBE, the bits that make ParticleMgr_Update run the emit step (fn_8015D1C0) and the particle step (fn_8015E958). |
| `80160F2C` | `LPSDynamics_Resume` | EffectBase slot 9 (+0x24): sets bits 0x2 and 0x4 of +0xBE again (undoes LPSDynamics_Pause). |
| `80160F3C` | `LPSDynamics_Kill` | EffectBase slot 11 (+0x2C): sets bit 0x20 and clears the emit bit 0x2; ParticleMgr_Update frees an emitter with bit 0x20 at once (slot 10 sets 0x10 instead, which frees it only once its particles are gone). |
| `80160F58` | `LPSDynamics_IsFree` | EffectBase slot 12 (+0x30, MdlEffectBase_IsFree's slot): returns 1 when the flag halfword +0xBE is 0, which ParticleMgr_Update writes when it returns the emitter to the free list. |
| `801610D0` | `EffectBase_Kill` | EffectBase default for slot 11 (+0x2C, LPSDynamics_Kill's slot), shared by PEDouble/PETriple/PEQuadruple/PEBurstVacuum/MdlEffectBase: just calls slot 10 (+0x28, release). |
| `801610FC` | `EffectBase_IsEmpty` | EffectBase default for slot 13 (+0x34, LPSDynamics_IsEmpty's slot), shared by the PE* and Mdl* effects: returns the result of slot 12 (+0x30, IsFree). |
| `80161128` | `ParticleMgr_Dtor` | destructor registered with __register_global_object by StaticInit_ParticleMgr: destroys the four embedded LPSDynamics at +0x808, +0x55C, +0x2B0, +0x4 and frees the object when the flag is set. |
| `801611CC` | `LPSDraw_DrawChildren` | called by ParticleMgr_Draw (with the emitter's drawer +0x238 and the view matrix) when emitter flag bit 0x2000 of +0xCC is set: walks the child-node list (drawer +0x14, links +0x24) and draws each child as a textured quad with its colour bytes. |
| `80161618` | `LPSDrawBbm_SetResource` | LPSDrawBbm slot 3 (+0xC): stores the resource (+0x1C) and texture (+0x20) passed by ParticleMgr_Emit/ParticleMgr_ReloadEmitter and caches header bytes and table pointers from the resource. |
| `8016169C` | `LPSDrawBbm_Draw` | LPSDrawBbm slot 4 (+0x10): called per emitter by ParticleMgr_Draw with the view matrix; sets GX vertex/texture/TEV state and draws the particles. |
| `80161ECC` | `LPSDrawOrm_SetResource` | LPSDrawOrm slot 3 (+0xC, same role as LPSDrawBbm_SetResource): stores resource and texture, reads two floats and four bytes from the resource header and caches table pointers. |
| `80161F8C` | `LPSDrawOrm_SendQuad` | one of two vertex-send helpers LPSDrawOrm_Draw picks: GXBegin(GX_QUADS, 4 vertices) with indexed position/texcoord bytes for one quad. |
| `80161FFC` | `LPSDrawOrm_SendCrossQuads` | the other vertex-send helper LPSDrawOrm_Draw picks: GXBegin(GX_QUADS, 8 vertices), two indexed quads. |
| `801620AC` | `LPSDrawOrm_Draw` | LPSDrawOrm slot 4 (+0x10): called per emitter by ParticleMgr_Draw; builds per-particle matrices, sets GX/TEV state and calls LPSDrawOrm_SendQuad or LPSDrawOrm_SendCrossQuads. |
| `80163184` | `StaticDtor_MdlImpulseWaveArray` | destructor registered by StaticInit_EffectManagers for the 3-element MdlImpulseWave array at effect block +0x3EC (array destroy with MdlImpulseWave_Dtor, element size 0x18). |
| `801632F8` | `MdlEffectMgr_Dtor` | destructor registered by StaticInit_EffectManagers for effect block +0x3B0, the object MdlEffectMgr_Init/Destroy work on. |
| `80163338` | `SparkEffect_Dtor` | destructor registered by StaticInit_EffectManagers for effect block +0x37C, the object SparkEffect_Update/Free work on. |
| `80163378` | `SparkLineMgr_Dtor` | destructor registered by StaticInit_EffectManagers for effect block +0x21C (the SparkLineMgr_Init object, members at +4/+0x74/+0xE4). |
| `80163754` | `PEBase_Dtor` | destructor in the PEBase vtable (lbl_80381974): restores the PEBase vtables and frees the object when the flag is set. |
| `801637A8` | `PEBase_Ctor` | stores the vtables of the PEBase class (RTTI "PEBase", bases "LPSCallBack1<LPSDynamics *>" and "LPSCallBack2<LPSDynamics *, LPSPtclMdl *>") at +0 and +4; StaticInit_EffectManagers runs it before storing __vt__8PECandle. |
| `801637D8` | `PECandle_UpdateBurning` | state-1 handler of PECandle_OnEmitterUpdate (state byte +0x10); state 1 is the one entered when the emitter flags are set to 0xE (emitting); goes to state 4 with flags 0xC (emission off), or to states 2/3. |
| `80164140` | `PECandle_OnEmitterUpdate` | PECandle vtable slot 2 (+8): the LPSCallBack1 hook ParticleMgr_Update calls every frame with the emitter (+0xC4 callback); runs the candle state machine (+0x10) and adds/removes its light through fn_801799AC/fn_80179A0C on lbl_804D8E58. |
| `80164360` | `PECandle_OnParticleUpdate` | PECandle's LPSCallBack2 hook (second vtable slot 2, via thunk fn_80164EBC), called by fn_8015E958 for each particle with (emitter, particle); returns 0. |
| `80164EBC` | `PECandle_OnParticleUpdateThunk` | this-adjusting thunk (r3 -= 4) to PECandle_OnParticleUpdate in the PECandle second vtable. |
| `80164F50` | `PEDouble_SetMtx` | PEDouble vtable slot 3 (+0xC, the SetMtx slot): empty. |
| `80164F54` | `PETriple_SetMtx` | PETriple vtable slot 3 (+0xC, the SetMtx slot): empty. |
| `80164F58` | `PEQuadruple_SetMtx` | PEQuadruple vtable slot 3 (+0xC, the SetMtx slot): empty. |
| `80169B84` | `StaticInit_PECallbacks` | .ctors entry (0x8020BD58): constructs the PEVacuum, PEFoodResponse, PEWashing, PEGetCoin and PETraceKoopaFire callback objects in lbl_803DA938 and registers their destructors. |
| `80169D08` | `PEQuadruple_SetPos` | PEQuadruple slot 4 (+0x10, SetPos): forwards both vector arguments to slot 4 of its four child effects (+4..+0x10). |
| `80169DB0` | `PEQuadruple_Show` | PEQuadruple slot 6 (+0x18, LPSDynamics_Show's slot): calls slot 6 on its four children. |
| `80169E28` | `PEQuadruple_Hide` | PEQuadruple slot 7 (+0x1C, LPSDynamics_Hide's slot): calls slot 7 on its four children. |
| `80169EA0` | `PEQuadruple_Pause` | PEQuadruple slot 8 (+0x20, LPSDynamics_Pause's slot): calls slot 8 on its four children. |
| `80169F18` | `PEQuadruple_Resume` | PEQuadruple slot 9 (+0x24, LPSDynamics_Resume's slot): calls slot 9 on its four children. |
| `80169F90` | `PEQuadruple_Release` | PEQuadruple slot 10 (+0x28, the release slot: LPSDynamics sets the free-when-empty bit 0x10 there): calls slot 10 on its four children and clears the four child pointers. |
| `8016A01C` | `PEQuadruple_IsFree` | PEQuadruple slot 12 (+0x30, IsFree): returns 1 only when slot 12 returns non-zero for all four children. |
| `8016A1E8` | `PETriple_SetPos` | PETriple slot 4 (+0x10, SetPos): forwards both vectors to slot 4 of its three children. |
| `8016A274` | `PETriple_Show` | PETriple slot 6 (+0x18, Show): calls slot 6 on its three children. |
| `8016A2D8` | `PETriple_Hide` | PETriple slot 7 (+0x1C, Hide): calls slot 7 on its three children. |
| `8016A33C` | `PETriple_Pause` | PETriple slot 8 (+0x20, Pause): calls slot 8 on its three children. |
| `8016A3A0` | `PETriple_Resume` | PETriple slot 9 (+0x24, Resume): calls slot 9 on its three children. |
| `8016A404` | `PETriple_Release` | PETriple slot 10 (+0x28, release): calls slot 10 on its three children and clears the child pointers +4/+8/+0xC. |
| `8016A478` | `PETriple_IsFree` | PETriple slot 12 (+0x30, IsFree): returns 1 only when all three children report free. |
| `8016A5E8` | `PEDouble_SetPos` | PEDouble slot 4 (+0x10, SetPos): forwards both vectors to slot 4 of its two children. |
| `8016A658` | `PEDouble_Show` | PEDouble slot 6 (+0x18, Show): calls slot 6 on both children. |
| `8016A6A8` | `PEDouble_Hide` | PEDouble slot 7 (+0x1C, Hide): calls slot 7 on both children. |
| `8016A6F8` | `PEDouble_Pause` | PEDouble slot 8 (+0x20, Pause): calls slot 8 on both children. |
| `8016A748` | `PEDouble_Resume` | PEDouble slot 9 (+0x24, Resume): calls slot 9 on both children. |
| `8016A798` | `PEDouble_Release` | PEDouble slot 10 (+0x28, release): calls slot 10 on both children and clears the child pointers +4/+8. |
| `8016A7F4` | `PEDouble_IsFree` | PEDouble slot 12 (+0x30, IsFree): returns 1 only when both children report free. |
| `8016D2E0` | `PEFirepMgr_UpdateFires` | only callee of PEFirepMgr_Update besides Effect_EmitDanroFire: per-fire vector checks against the player (PSVECSubtract/Mag/Scale/DotProduct). |
| `8016DAA4` | `PEFirepSlot_StopEmit` | clears the emit bit 0x2 in the flags (+0xBE) of both emitters of a fire slot (+0x2C, +0x30), the emitters PEFirepMgr_SpawnFire stores there. |
| `8016DAC8` | `PEFirepSlot_StartEmit` | sets the emit bit 0x2 in the flags of both emitters of a fire slot (+0x2C, +0x30). |
| `8016E2D0` | `PEFirepMgr_SpawnFire` | takes a 0x48-byte fire slot from the manager free list (+0xA4, count +0xAC), stores the position, emits two particles with ParticleMgr_Emit into +0x2C/+0x30 and links the slot into the active list; returns the slot or 0. |
| `8016E790` | `PEBurstVacuum_SetMtx` | PEBurstVacuum slot 3 (+0xC, SetMtx): transforms three offset pairs from lbl_80383998 by the given matrix (fn_801E298C), adds its translation and calls SetPos (+0x10) on each of its three children. |
| `8016E918` | `PEBurstVacuum_Release` | PEBurstVacuum slot 10 (+0x28, release): calls slot 10 on its three children. |
| `8016E994` | `PEBurstVacuum_IsFree` | PEBurstVacuum slot 12 (+0x30, IsFree): returns the sum of slot 12 of its three children (non-zero when any child is free). |
| `8016EA18` | `Effect_EmitBurstVacuum` | emits particle ids 0x7A/0x7B/0x7C (Effect_EmitById) at matrix-transformed offsets from lbl_80383998 into the global PEBurstVacuum (lbl_803DAAA0+0xC); returns it when all three exist, else releases them (slot 10) and returns 0; caller fn_800B47B0. |
| `8016EC2C` | `StaticInit_PEBurstVacuum` | .ctors entry (0x8020BD5C): stores __vt__10EffectBase then __vt__13PEBurstVacuum in lbl_803DAAA0+0xC and registers PEBurstVacuum_Dtor. |
| `8016ECE4` | `PEBurstVacuum_SetPos` | PEBurstVacuum slot 4 (+0x10, the SetPos slot): empty; this effect is placed through PEBurstVacuum_SetMtx instead. |
| `8016ECEC` | `PEBurstVacuum_Show` | PEBurstVacuum slot 6 (+0x18, the Show slot): empty. |
| `8016ECF0` | `PEBurstVacuum_Hide` | PEBurstVacuum slot 7 (+0x1C, the Hide slot): empty. |
| `8016ECF4` | `PEBurstVacuum_Pause` | PEBurstVacuum slot 8 (+0x20, the Pause slot): empty. |
| `8016ECF8` | `PEBurstVacuum_Resume` | PEBurstVacuum slot 9 (+0x24, the Resume slot): empty. |
| `8016F310` | `StaticInit_ParticlePools` | .ctors entry (0x8020BD60): clears and registers (destructor fn_8016F3A8) the four ParticlePool objects at lbl_803DAAC0+0xC/+0x2C/+0x4C/+0x6C (the pools ParticlePool_Init/Free use). |
| `8016F3A8` | `ParticlePool_Dtor` | destructor that StaticInit_ParticlePools registers for each ParticlePool object (operator delete when the flag is set). |
| `8016F3E8` | `PEVacuum_OnParticleUpdate` | PEVacuum vtable slot 2 (+8); RTTI gives PEVacuum the single base LPSCallBack2<LPSDynamics *, LPSPtclMdl *>, whose slot fn_8015E958 calls per particle; uses the particle (r5: +0xC/+0x18/+0x24, byte +0x58) with PSVECAdd and fn_8014569C. |
| `8016F4F4` | `PEFoodResponse_OnEmitterUpdate` | PEFoodResponse vtable slot 2 (+8, LPSCallBack1 hook): tests the emitter position against player 0's object +0xA8 (its slot +0x3C) and sets emitter +0xF4 from +4 of the callback or a default. |
| `8016F5A8` | `PEWashing_OnEmitterUpdate` | PEWashing vtable slot 2 (+8): the LPSCallBack1 hook ParticleMgr_Update calls with the emitter each frame. |
| `8016F6D4` | `PEGetCoin_OnEmitterUpdate` | PEGetCoin vtable slot 2 (+8, LPSCallBack1 hook): once the emitter frame counter +0xBC passes 1, sets its flags to 0x1C (stop emitting, free when empty). |
| `8016F6F0` | `PETraceKoopaFire_OnEmitterUpdate` | PETraceKoopaFire vtable slot 2 (+8, LPSCallBack1 hook): stores player 0's x/z position (y from a constant) in the callback object +8..+0x10 and clears +0x14. |
| `8016F748` | `PETraceKoopaFire_OnParticleUpdate` | PETraceKoopaFire's LPSCallBack2 hook (called per particle by fn_8015E958): measures the particle's distance to the stored player position and sends a PlayerMessage (Player_SendMessage) when close. |
| `8016F84C` | `PETraceKoopaFire_OnParticleUpdateThunk` | this-adjusting thunk (r3 -= 4) to PETraceKoopaFire_OnParticleUpdate in the second vtable. |
| `801708E0` | `StaticInit_SparkEffectTable` | .ctors entry (0x8020BD64): copies vector and float constants from lbl_8020D4E8 and .sdata2 into the 0x308-byte spark parameter table lbl_80383CC0 that SparkEffect_Alloc and SparkEffect_Emit read. |
| `8017113C` | `MdlEffectBase_IsRoomVisible` | same room test as LPSDynamics_CheckRoomVisible (room at the model translation, flag bit 0 set and bit 1 clear) for an Mdl* instance; called by every MdlData CalcModels/Update and the MapEffect functions. |
| `801713CC` | `MdlEffectMgr_CreateHeap` | only caller MdlEffectMgr_Init: creates and sizes the JKRSolidHeap that MdlEffectMgr_Destroy later destroys (JKRSolidHeap_Create, JKRHeap_SetCurrentHeap, JKRSolidHeap_AdjustSize). |
| `80171984` | `MdlEffectMgr_SpawnAtPos` | method form of MdlEffect_SpawnAtPos: builds a translation matrix from the position, finds the MdlData with the id in the registry lbl_803DAE0C, gets an instance (slot 6), scales it (slot 5), copies the matrix and sets the in-use bit; caller fn_801744BC. |
| `80171AA4` | `MdlEffectBase_SetMtx` | MdlEffectBase slot 3 (+0xC): copies the given matrix into the model matrix (model +0x1C) with J3D_PSMtx34Copy when flag bit 0x2 of +8 is set and the stop bit 0x10 (MdlEffectBase_Stop) is clear. |
| `80171C98` | `StaticInit_MdlEffectData` | .ctors entry (0x8020BD68): constructs the MdlData objects in lbl_803DAB40 (MdlDataKekkai x2, MdlDataPeObakeP, MdlCobwebMgr/MdlDataCobweb, MdlDataCrystal, MdlDataCosmosBridge, MdlDataFreezing, MdlDataIcicles x2, MdlDataIceBarrier, MdlDataCascade, MdlDataRiver)  |
| `80172034` | `MdlEffectArea_SetupNone` | empty entry of lbl_80383FE0 used by scenes 1, 4, 6, 7, 8, 10, 12 and 13. |
| `80172038` | `MdlEffectArea_SetupPeObakeP` | entry of the per-scene setup table lbl_80383FE0 (indexed by lbl_804D80C8) for scenes 0, 3, 5 and 11: creates the MdlDataPeObakeP pool and registers it. |
| `80172074` | `MdlEffectArea_SetupScene2` | entry 2 of lbl_80383FE0: creates/initialises all MdlData objects of lbl_803DAB40 (PeObakeP, cobweb, kekkai x2, crystal, cosmos bridge, freezing, icicles x2, ice barrier, cascade, river) and registers them. |
| `80172188` | `MdlEffectArea_SetupScene9` | entry 9 of lbl_80383FE0: creates the MdlDataPeObakeP pool, initialises MdlDataFreezing and registers both. |
| `801721D4` | `MdlEffectArea_TeardownPeObakeP` | entry of the per-scene teardown table lbl_80384018 for scenes 0, 3, 5 and 11: MdlDataPeObakeP_DestroyPool. |
| `801721FC` | `MdlEffectArea_TeardownScene2` | entry 2 of lbl_80384018: destroys the PeObakeP and cobweb pools and the two icicle instance arrays. |
| `80172278` | `MdlEffectArea_TeardownScene9` | entry 9 of lbl_80384018: MdlDataPeObakeP_DestroyPool. |
| `80172578` | `MdlIceBarrier_SetParam` | MdlIceBarrier vtable slot 14 (+0x38, empty in MdlEffectBase): stores the float argument at +0xC. |
| `80172580` | `MdlIceBarrier_Reset` | MdlIceBarrier slot 17 (+0x44, the reset slot of MdlRiver_Reset etc.): flag byte +8 = 6, +0xC = constant, clears +0x10. |
| `80172618` | `MdlEffectBase_Pause` | MdlEffectBase slot 8 (+0x20, LPSDynamics_Pause's slot), shared by all Mdl* instances: clears bit 0x2 of the flag byte +8, the bit the MdlData Update functions test before animating an instance. |
| `80172628` | `MdlEffectBase_Resume` | MdlEffectBase slot 9 (+0x24): sets bit 0x2 of +8 again. |
| `80172638` | `MdlEffectBase_Show` | MdlEffectBase slot 6 (+0x18): sets bit 0x4 of +8, the bit the MdlData CalcModels functions require before drawing an instance. |
| `80172648` | `MdlEffectBase_Hide` | MdlEffectBase slot 7 (+0x1C): clears bit 0x4 of +8. |
| `80172658` | `MdlEffectBase_Release` | MdlEffectBase slot 10 (+0x28, the release slot): calls the reset slot 17 (+0x44) and sets bit 0x8 of +8, which MapEffect_StepFrames and the MdlData updates test to free the instance. |
| `80172944` | `MdlCascade_Reset` | MdlCascade slot 17 (reset): flag byte +8 = 6, clears +0xC and releases (slot 10) and clears its two emitters +0x10/+0x14. |
| `80172D58` | `MdlCrystal_Release` | MdlCrystal override of the release slot 10 (+0x28): sets bit 0x40 of the flag byte +8 instead of resetting. |
| `80172E78` | `MdlCobwebRec_Dtor` | element destructor paired with MdlCobwebRec_Ctor in MdlCobwebMgr_Init and MdlCobwebMgr_Destroy. |
| `80172F74` | `MdlGeneral_Reset` | MdlGeneral slot 17 (reset): clears the three per-instance pointer arrays (+0x10/+0x14/+0x18, lengths from the MdlData at +0x1C), +0x20 and +0xC, and sets the flag byte +8 to 6. |
| `80173EBC` | `MdlPeObakeP_SetPos` | MdlPeObakeP override of slot 4 (MdlEffectBase_SetPos's slot): builds a translation matrix from the vector and copies it into the model. |
| `801744BC` | `MdlDataPeObakeP_SpawnForEnemy` | spawns MdlEffect 0x2D (MdlEffectMgr_SpawnAtPos) at a position, casts it to MdlPeObakeP, scales it by EnemyParam_GetPointerRange of the given enemy type and sets every material colour to EnemyParam_GetBrightColor; returns the instance. |
| `80174648` | `MdlPeObakeP_SpawnForEnemy` | wrapper that calls MdlDataPeObakeP_SpawnForEnemy on lbl_803DABBC (lbl_803DAB40+0x7C, the MdlDataPeObakeP object); callers fn_800BFDBC, fn_800C005C, fn_800C0364. |
| `80174678` | `MdlPeObakeP_Reset` | MdlPeObakeP slot 17 (reset): flag byte +8 = 6, clears +0xC..+0x14. |
| `80175AE0` | `MdlCobwebRec_Ctor` | element constructor of the ten 0x10-byte cobweb records MdlCobwebMgr_Init allocates: self-links +8/+0xC, clears the effect pointer +0 and sets the entry index +4 to -1 (the index MdlCobwebMgr_RemoveForTool matches). |
| `80176168` | `MdlDataCosmosBridge_Init` | called by the scene-2 MdlEffect setup on lbl_803DAB40+0x15C (constructed with __vt__19MdlDataCosmosBridge): resets the embedded instance (slot 17) and sets the MdlEffect id word to 0x22. |
| `801764C8` | `MdlDataKekkai_Init` | called twice by the scene-2 setup (index 0/1) on the two MdlDataKekkai objects at lbl_803DAB40+0xC/+0x44: resets the embedded instance (slot 17) and sets the id word. |
| `80176A70` | `MdlFreezing_SetMtx` | MdlFreezing override of slot 3 (SetMtx): copies the given matrix to the model matrix unless the stop bit 0x10 of +8 is set. |
| `80176AA8` | `MdlDataFreezing_Init` | called by two scene setups on lbl_803DAB40+0x188 (constructed with __vt__15MdlDataFreezing): resets the embedded instance and sets the id word to 0xB. |
| `80176B48` | `MdlDataFreezing_Update` | MdlDataFreezing vtable slot 3, the slot MdlEffectMgr_UpdateAll calls on every registered MdlData. |
| `80176ECC` | `MdlDataFreezing_GetInstance` | MdlDataFreezing slot 6 (instance-acquire slot used by MdlEffect_Spawn, like MdlDataCrystal_GetInstance): releases the old emitters +0x20/+0x24 (slot 10), resets the embedded instance (slot 17), emits lg_eledmg_i_a/b.pcr into +0x20/+0x24 and returns the instanc |
| `80177154` | `MdlIcicle_SetMtx` | MdlIcicle override of slot 3 (SetMtx): copies the given matrix to the model matrix unless the stop bit 0x10 is set. |
| `80177838` | `MdlDataIceBarrier_Init` | called by the scene-2 setup on lbl_803DAB40+0x214 (__vt__17MdlDataIceBarrier): sets the id word to 0xE and resets the embedded instance. |
| `80177C24` | `MdlFreezing_Reset` | MdlFreezing slot 17 (reset): flag byte +8 = 6, clears +0xC/+0x10/+0x18/+0x1C and sets +0x14 to 1. |
| `80177C4C` | `MdlIcicle_Reset` | MdlIcicle slot 17 (reset): flag byte +8 = 6, clears +0xC..+0x14. |
| `8017823C` | `MdlDataCascade_GetInstance` | MdlDataCascade slot 6 (instance-acquire): if the embedded instance at +8 is free, stores the matrix translation, emits taki_smoke.pcr and taki_shibuki.pcr and returns the instance, else 0. |
| `80178494` | `MdlDataCascade_Init` | called by the scene-2 setup on lbl_803DAB40+0x244 (__vt__14MdlDataCascade): resets the embedded instance and sets the id word to 0x27. |
| `80178C08` | `MdlDataRiver_GetInstance` | MdlDataRiver slot 6 (instance-acquire): if the embedded instance at +8 is free, stores the matrix translation, emits particles (fn_80178548), sets material colours and returns the instance, else 0. |
| `80178D10` | `MdlDataRiver_Init` | called by the scene-2 setup on lbl_803DAB40+0x284 (__vt__12MdlDataRiver): resets the embedded instance and sets the id word to 0x29. |
| `80178DC4` | `GlowSprite_SetupGX` | shared GX set-up called first by GlowSpriteMgr_Draw and GlowSprite_DrawRoom: loads ps_ball.bti (GameArc_Get) as the texture and sets vertex format, channel and TEV state. |
| `80178FBC` | `GlowSprite_DrawRoom` | called from Effect_DrawMdlBuf1: after GlowSprite_SetupGX and additive blending, draws ps_ball sprites for player 0's current room (room record 0x14C*room in lbl_804D8178, fn_80018D78) with a fade value lbl_804D8E48 that restarts when the room changes (lbl_804D |
| `80179274` | `GlowSpriteMgr_Init` | called by Effect_InitAll: JKRHeap_AllocCurrent of 0x438 bytes (45 0x18-byte sprite records) for the pool at lbl_804D8E58 and initialisation from lbl_8020D668. |
| `8017957C` | `GlowSpriteMgr_Update` | called by Effect_UpdateAll on lbl_804D8E58: for each record, state 2 raises the fade value +8 until the maximum (then state 1), state 3 lowers it to 0 and frees the record (state 0). |
| `801796EC` | `GlowSpriteMgr_Draw` | called from Effect_DrawMdlBuf1 with lbl_804D8E58: GlowSprite_SetupGX, additive blend (GXSetBlendMode 1,4,1), then one ps_ball quad per active record with its colour and fade. |
| `8017996C` | `GlowSpriteMgr_Free` | called by Effect_DestroyAll: JKRHeap_Free of the record array of lbl_804D8E58 and clears the pointer. |
| `801799AC` | `GlowSpriteMgr_Add` | takes the first free (state 0) of the 45 records of lbl_804D8E58, stores position pointer, size float and colour, zero fade and state 2 (fade in); returns the record or 0; callers PECandle_OnEmitterUpdate, PECandleMgr_PlayNamed and khGenElFire code. |
| `80179A0C` | `GlowSpriteMgr_Remove` | sets state 3 (fade out, freed by GlowSpriteMgr_Update) on the given record; returns 1, or 0 for a null record. |
| `80179A2C` | `StaticInit_GlowSpriteMgr` | .ctors entry (0x8020BD6C): clears lbl_804D8E58 and registers its destructor fn_80179A68. |
| `80179A68` | `GlowSpriteMgr_Dtor` | destructor registered for lbl_804D8E58 by StaticInit_GlowSpriteMgr (operator delete when the flag is set). |
| `80179AA8` | `ElemObake_SetMtx` | ElemObake slot 3 (+0xC, SetMtx): calls SetMtx on its model child and SetPos (+0x10) on its emitters. |
| `80179B60` | `ElemObake_SetPos` | ElemObake slot 4 (+0x10, SetPos): empty; it is placed through ElemObake_SetMtx. |
| `80179B64` | `ElemObake_Hide` | ElemObake slot 7 (+0x1C, Hide): calls slot 7 on its four children. |
| `80179BDC` | `ElemObake_Show` | ElemObake slot 6 (+0x18, Show): calls slot 6 on its four children. |
| `80179C54` | `ElemObake_Pause` | ElemObake slot 8 (+0x20, Pause): calls slot 8 on its four children. |
| `80179CCC` | `ElemObake_Resume` | ElemObake slot 9 (+0x24, Resume): calls slot 9 on its four children. |
| `80179D44` | `ElemObake_Release` | ElemObake slot 10 (+0x28, release): calls slot 10 on its four children. |
| `80179DC4` | `ElemObake_SetScale` | ElemObake slot 5 (+0x14, MdlEffectBase_SetScale's slot): forwards to slot 5 of its model child. |
| `80179E2C` | `ElemObake_EmitParts` | only caller ElemObake_Spawn: spawns MdlEffect 0x2C (MdlEffectMgr_Spawn) and emits the element particles with ParticleMgr_Emit, attaching ElemObake_OnParticleUpdate to one emitter (+0xC8). |
| `8017A25C` | `ElemObake_OnParticleUpdate` | ElemObake's LPSCallBack2 hook (RTTI base LPSCallBack2 at +4; reached through thunk fn_8017A630, stored in emitter +0xC8 by ElemObake_EmitParts): per-particle PSVECAdd/fn_8014569C step like PEVacuum_OnParticleUpdate. |
| `8017A4E0` | `ElemObake_Spawn` | takes the first free entry (byte +8 == 0) of the 5-entry ElemObake pool chosen by the kind argument 0..2 (lbl_803DA8C8 +0/+4/+8, the pools ElemObake_InitPools builds), marks it used and calls ElemObake_EmitParts; callers are the khGenElFire/Ice/Water state cod |
| `8017A630` | `ElemObake_OnParticleUpdateThunk` | this-adjusting thunk (r3 -= 4) to ElemObake_OnParticleUpdate in the ElemObake second vtable. |
| `8017A6E4` | `ElemObake_IsFree` | ElemObake slot 12 (+0x30, IsFree): returns 1 when the in-use byte +8 (set by ElemObake_Spawn) is 0. |
| `8017A85C` | `ElemBullet_SetMtx` | ElemBullet slot 3 (+0xC, SetMtx): calls SetMtx on its model child and SetPos on its emitter. |
| `8017A900` | `ElemBullet_SetPos` | ElemBullet slot 4 (+0x10, SetPos): empty. |
| `8017A904` | `ElemBullet_Show` | ElemBullet slot 6 (+0x18, Show): calls slot 6 on its three children. |
| `8017A978` | `ElemBullet_Hide` | ElemBullet slot 7 (+0x1C, Hide): calls slot 7 on its three children. |
| `8017A9EC` | `ElemBullet_Pause` | ElemBullet slot 8 (+0x20, Pause): calls slot 8 on its three children. |
| `8017AA60` | `ElemBullet_Resume` | ElemBullet slot 9 (+0x24, Resume): calls slot 9 on its three children. |
| `8017AAD4` | `ElemBullet_Release` | ElemBullet slot 10 (+0x28, release): calls slot 10 on its three children. |
| `8017AB50` | `ElemBullet_EmitParts` | only caller ElemBullet_Spawn: spawns the model child (MdlEffectMgr_Spawn) and emits the bullet particles with ParticleMgr_Emit. |
| `8017AEE8` | `MdlImpulseWave_SetScale` | MdlImpulseWave slot 5 (+0x14, SetScale): forwards slot 5 to its child when that child is not free (slot 12). |
| `8017AF50` | `MdlImpulseWave_Show` | MdlImpulseWave slot 6 (+0x18, Show): calls slot 6 on each of its four children that is not free. |
| `8017B038` | `MdlImpulseWave_Hide` | MdlImpulseWave slot 7 (+0x1C, Hide): calls slot 7 on each non-free child. |
| `8017B120` | `MdlImpulseWave_Pause` | MdlImpulseWave slot 8 (+0x20, Pause): calls slot 8 on each non-free child. |
| `8017B208` | `MdlImpulseWave_Resume` | MdlImpulseWave slot 9 (+0x24, Resume): calls slot 9 on each non-free child. |
| `8017B2F0` | `MdlImpulseWave_Release` | MdlImpulseWave slot 10 (+0x28, release): calls slot 10 on its four children and clears the child pointers +4..+0x10. |
| `8017B3B0` | `MdlImpulseWave_IsFree` | MdlImpulseWave slot 12 (+0x30, IsFree): returns 1 when the in-use byte +0x14 (set by MdlImpulseWave_Spawn) is 0. |
| `8017B3C0` | `MdlImpulseWave_EmitParts` | only caller MdlImpulseWave_Spawn: spawns the model child (MdlEffectMgr_Spawn) and emits mopdm.pcr/mopdm2.pcr/mopdm3.pcr with p_hsbs3/hitmark/hit.bti. |
| `8017B734` | `ElemBullet_Spawn` | takes a free entry from the ElemBullet pools held in lbl_804D8DF0 (built by ElemBullet_InitPools) by kind, marks it used and calls ElemBullet_EmitParts; caller fn_80147614. |
| `8017B84C` | `MdlImpulseWave_Spawn` | takes the first of the three 0x18-byte MdlImpulseWave entries at lbl_803DA8EC (effect block +0x3EC) whose in-use byte +0x14 is not 1, marks it and calls MdlImpulseWave_EmitParts; caller fn_800D60A8. |
| `8017B954` | `MdlImpulseWave_SetMtx` | MdlImpulseWave slot 3 (+0xC, SetMtx): empty. |
| `8017B958` | `MdlImpulseWave_SetPos` | MdlImpulseWave slot 4 (+0x10, SetPos): empty. |
| `8017B95C` | `ElemBullet_IsFree` | ElemBullet slot 12 (+0x30, IsFree): returns 1 when the in-use byte +0x14 is 0. |
| `8017B96C` | `PSVec2_RSqrtEstimate` | psq_l two floats, ps_rsqrte, psq_st to the output: reciprocal square-root estimate of a float pair; caller khEnElement_ExecNormal. |
| `8017D0B0` | `khGenElement_EnterReadToolParams` | State 0x0 enter handler: reads appear_time, pos_x/y/z and arg0/1/2/6/7 of its map tool entry (Character_GetToolEntry, ToolData_GetInt/GetFloat) and finds the room at that position. |
| `8017D5FC` | `khEnElFire_EnterHitPlayer` | State 0x4 enter handler: sends player message 0x2A carrying EnemyParam_GetHitDamage of its enemy type to its target player (Player_SendMessage). |
| `8017D8B0` | `khGenElFire_ExecSetupFire` | State 0x0 exec handler: reads arg3/arg4 of its tool entry, emits candle_moe.pcr (ps_ball.bti), starts a fire with PEFirepMgr_SpawnFire, adds a glow sprite (GlowSpriteMgr_Add) and changes state. |
| `8017DB58` | `khGenElFire_ExecGenerate` | State 0x1 exec handler: fire/glow handling (PEFirepSlot_Start/StopEmit, GlowSpriteMgr_Add/Remove) and spawning of the element ghost with EnemyGenerator_SpawnOne plus ElemObake_Spawn at its position. |
| `8017E894` | `khEnElIce_EnterHitPlayer` | State 0x4 enter handler: same as khEnElFire_EnterHitPlayer (player message 0x2A with EnemyParam_GetHitDamage). |
| `8017EB0C` | `khGenElIce_ExecReadToolParams` | State 0x0 exec handler: reads dir_x/y/z and arg3/4/5 of its tool entry, builds a rotation matrix (Mtx_MakeRT_S16) and changes state. |
| `8017ECB0` | `khGenElIce_ExecGenerate` | State 0x1 exec handler: spawns the element ghost with EnemyGenerator_SpawnOne plus ElemObake_Spawn and places it (Character_SetPos). |
| `8017F2F8` | `khEnElWater_EnterHitPlayer` | State 0x4 enter handler: same as khEnElFire_EnterHitPlayer (player message 0x2A with EnemyParam_GetHitDamage). |
| `8017F518` | `khGenElWater_ExecReadToolParams` | State 0x0 exec handler: reads dir_x/y/z and arg3/4/5/8 of its tool entry, builds a rotation matrix (Mtx_MakeRT_S16) and changes state. |
| `8017F760` | `khGenElWater_ExecGenerate` | State 0x1 exec handler: spawns the element ghost with EnemyGenerator_SpawnOne plus ElemObake_Spawn and places it (Character_SetPos). |
| `8017FF50` | `khEnElDoorBase_EnterEmitDoorEffect` | State 0x0 enter handler: reads arg0 of its map entry and emits door_f.pcr or door_s1.pcr (kaen_ok.bti) with ParticleMgr_Emit. |
| `801803F8` | `khEnElDoorBase_EnterEmitDoorS2` | State 0x1 enter handler: emits door_s2.pcr (hokori4.bti) and plays sound 0x381C with Sound_PlaySeNoPos. |
| `80180568` | `khEnElDoorBase_ExecWaitThenNotify` | State 0x1 exec handler: once the state frame counter +0x10 passes 150 sends a message to its EnThought (EnThought_HandleMessageDefault) and player message 0x15 to player 0. |
| `801808AC` | `khEnKekkai_EnterShowBarrier` | State 0x0 enter handler: spawns its MdlEffect at its position (MdlEffect_SpawnAtPos) and emits the bkey_p/g/b/y_senko.pcr particle chosen by Player_GetProgressStage. |
| `80180E18` | `khGenElDoorBase_EnterReadToolPos` | State 0x0 enter handler: reads pos_x/y/z of its tool entry into +0x14..+0x1C and sets next state 1. |
| `80180EE0` | `khGenElDoorBase_ExecSpawnAtToolPos` | State 0x1 exec handler: EnemyGenerator_SpawnOne and Character_SetPos of the new character at the position read by khGenElDoorBase_EnterReadToolPos. |
| `80182424` | `khGenStar_ExecCheckMaxEnemyOnce` | State 0x1 exec handler: goes to state 3 when lbl_804D8E68 is set, to state 2 while the live count (+0x85C) is below the tool value "max_enemy_once", otherwise restarts stars that are in state 7 (fn_80182080). |
| `80182514` | `khGenStar_ExecSpawnStar` | State 0x2 exec handler: spawns a khEnStar (EnemyGenerator_SpawnOne), places it at path point pnt0 (Character_GetPathData, ToolData_GetFloat) and sets next state 1. |
| `801827CC` | `khGenStar_EnterEmitSenko` | State 0x3 enter handler: emits bkey_b_senko.pcr (hoso_senko4.bti) with ParticleMgr_Emit. |
| `8018384C` | `khGenDemoTelesa_EnterReadToolPos` | State 0x0 enter handler: reads pos_x/y/z of its tool entry into +0x18..+0x20, finds the room there, sets flag 0x2 of generator +0x870 and sets next state 0x103. |
| `80183984` | `khGenDemoTelesa_ExecCheckMaxEnemy` | State 0x2 exec handler: after 2 frames goes to state 1 while the live count (+0x85C) is below 10; when the spawned total (+0x860) equals the tool value "max_enemy" calls fn_8012D8B8 on +0x24/+0x28. |
| `80183A1C` | `khGenDemoTelesa_ExecSpawnTelesa` | State 0x1 exec handler: spawns the khEnDemoTelesa character (EnemyGenerator_SpawnOne, dynamic cast to khEnDemoTelesa, path "tdemotel" via ObjArc_FindPth), places it, plays sound 0x49CB and sets next state 2. |
| `8018441C` | `khEnDemoTelesa2_EnterPlaySound` | State 0x2 enter handler: plays sound 0x49C9 at its character position (fn_8018A138) and returns 1. |
| `80184B90` | `khGenDemoTelesa2_EnterReadToolPos` | State 0x0 enter handler: reads pos_x/y/z of its tool entry and sets next state 2. |
| `80184C88` | `khGenDemoTelesa2_ExecWaitThenGotoSt1` | State 0x2 exec handler: sets next state 1 once the state frame counter reaches 4 and the generator's live count (+0x85C) is at most 15. |
| `80184CD4` | `khGenDemoTelesa2_ExecSpawnTelesa` | State 0x1 exec handler: spawns a khEnDemoTelesa2 (EnemyGenerator_SpawnOne, dynamic cast), places it on a circle (Sin/CosTableS16) and sets next state 2. |
| `80185864` | `khEnGoldRat_DtorThunk` | this-adjusting thunk (r3 -= 0x64) to khEnGoldRat_Dtor in the khEnGoldRat vtable, like khEnStar_DtorThunk. |
| `8018586C` | `khEnGoldRat_Dtor` | destructor: stores the khEnGoldRat vtables (lbl_80388458+0x244/+0x254/+0x278), calls __dt__8SaEnRat3Fv and EnemyStrategy_OperatorDelete when the flag is set. |
| `8018741C` | `UpModel_LoadRankModel` | called by UpModel_Load; formats "/Nakamura/up%s" from Rank_Get, loads it with DvdLoad_ArcSync and builds a MdlInst (MdlInst_Ctor/SetKey/SetFrame) |
| `80187530` | `UpModel_LoadById` | called by UpModel_Load; formats "/Nakamura/up%s" from fn_800555EC, loads it with DvdLoad_ArcSync and builds a MdlInst |
| `80187938` | `ObjArc_GetSlotObject` | indexes ObjArc_SlotTable by slot (stride 0x40) and returns entry +0x1C[idx] when 0<=idx<+0x18 count, else 0; sole caller fn_8003BE54 |
| `8018D618` | `AudioSys_UpdateOncePerFrame` | runs AudioSys_Update only when lbl_804D9328 differs from the last-seen value lbl_804D9268, and the first time also calls fn_80190BD4(sys, 0x80000021) |
| `8018F3A0` | `AudioSys_Update` | per-frame sound-system pass: calls a fixed sequence of helper passes on the system object and increments its frame counter at +0x4C; only caller fn_8018D618 |
| `8018FF88` | `AudioSys_PopFreeToActive` | unlinks the head of list[0] (next link +0x2C) and pushes it onto list[1] (prev +0x28), clearing +0x38; returns the node or 0 when list[0] is empty |
| `8018FFE0` | `AudioSys_MoveActiveToFree` | clears node +0x30/+0x38, unlinks it from the doubly linked list[1] (+0x28/+0x2C) and pushes it onto the head of list[0]; inverse of AudioSys_PopFreeToActive |
| `801903C8` | `AudioSys_GetFrameCount` | returns the +0x4C counter that AudioSys_Update increments each pass |

</details>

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
| `801DF758` | `OSGetProgressiveMode` | Locks SRAM, returns (sram.flags & 0x80) != 0; called from video setup code (Progressive_CheckAtBoot); os/OSRtc.h. |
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
| `801E6770` | `DVDCheckDisk` | Maps drive status (jump table) to TRUE/FALSE, checking DI CVR cover/state bits when idle; callers DiscError_Check, Scene_CheckChange and __OSReboot; dvd.h `BOOL DVDCheckDisk(void)`. |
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
| `J2DScreen.cpp` | J2DScreen_MakeHierarchy J2DScreen_CreateUserPane J2DScreen_PanicUnknownPane |
| `JKRAram.cpp` | JKRAram_MainRamToAram JKRAram_MainRamToAramBlock JKRAram_AramToMainRam JKRAram_Sync |
| `JKRAramStream.cpp` | JKRAramStream_WriteToAram |
| `JUTPalette.cpp` | JUTPalette_StoreTLUT |
| `JKRExpHeap.cpp` | JKRExpHeap_AppendUsedList JKRExpHeap_JoinTwoBlocks |
| `JKRHeap.cpp` | JKRHeap_DefaultErrorHandler |
| `Pad.c` | PADSetSamplingRate |
| `character.cpp` | Character_Create |
| `dataselect.cpp` | fn_80049184 |
| `dsp_cardunlock.c` | DspCardUnlock_ExiTransfer DspCardUnlock_DspDone |
| `dvdfs.c` | DVDConvertPathToEntrynum DVDReadAsyncPrio DVDReadPrio DVDPrepareStreamAsync |
| `keyframe.cpp` | Key_AimJointZKeepY Key_AimJointZKeepX |
| `mxic.c` | AudioDsp_Init |
| `readfile.cpp` | fn_80061C94 |
| `s3dmodel.cpp` | MdlInst_Init |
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
