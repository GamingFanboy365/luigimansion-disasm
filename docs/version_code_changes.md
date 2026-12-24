# What the changed code does

182 functions exist in both the Japanese (`GLMJ01`) and the USA version
(`GLME01`) with different code: 163 that kept their place, and 19 that
`tools/port_symbols.py` matched by their references or rewrites. All of them
were read; the others are identical once addresses are masked. This page lists the
changes that alter what the game does. Functions that differ only in register
choice or in how the compiler arranged them are left out.

Everything is read from the two executables and, where stated, from disc
files; nothing here was tried in play. "Likely" marks a conclusion that is not
proved. Function names are our own (`docs/naming_log.md`). Addresses are USA
addresses unless marked "JP". "Player data" is the record returned by
`Player_GetDataByIndex`; "Player" is the object itself.

## The hidden-mansion flag

`MainGame_HiddenMansionFlag` (804D80C0, JP 804A0C40) is 1 while the hidden
mansion is selected.

- `EvtScr_Interpret` stores 1 for the command `URALUIGI` (80065D58, JP
  800650D4) and 0 for `OMOTELUIGI` (80065D64, JP 800650E0).
- `SceneSelect_Init` stores 0 (8000B98C, JP 8000B858).
- There is no other store in either build. No data word holds its address.
- The two commands occur only in event08 and event26. When event flag 5 is on,
  the choice list has the extra entry `urayasiki`; it runs `URALUIGI`, then
  `OPENING`. Event flag 5 is set by `DataSelect_SetFlagsForClearedSave`.

Both builds write the flag at the same places. They differ in who reads it.

| Effect of the flag | Function | JP | USA |
|---|---|---|---|
| Ghost HP drain in the first 10 frames of a pull: 1 HP per frame, not per 2 (after that 1 HP per 10 frames in both mansions) | `VacLink_DrainEnemyHp` | yes | yes |
| Light bind time x0.5 | `EnLight_CalcBindFrames` | yes | yes |
| Extra HUD pane fades in | `GameHud_Update` | yes | yes |
| Damage to the player x2 | `Player_SubtractHp` (800B9680) | no | yes |
| Coin threshold raised | `Player_HasCoinsForDoubleHeart` (800E70CC), `EnThought_EmitSpawnEffectForType` (800E77B0) | no | yes |

| Coin threshold (player data +0x6C8) | JP | USA |
|---|---|---|
| Normal | 100 | 200 |
| Hidden mansion | 100 | 400 |

`Player_SubtractHp` exists only in the USA build. It is used by
`Player_ApplyHitDamage`, `Player_UpdateVacLinks`, `Player_UpdateStatusTimers`,
`Player_UpdateHpDrainStatus` and `Player_UpdateCrashAndSpitLanding`. JP calls `Player_SetHp` with
the plain difference.

## Player

- `Player_ApplyHitDamage`: USA gives no damage while the mirror-warp timer
  (Player +0x1150) is not 0 (800B918C). JP does.
- `Player_SetScanView`: leaving the scan view during a mirror warp cancels the
  warp in USA (800B9800-800B9824). JP leaves it running.
- `Player_HandleMessage`, message 43 (suction warp): USA refuses it while
  Player +0x11A0 (vacuum link) is set (800B045C).
- `Player_HandleMessage`, message 3 (hit): USA skips the follow-up reaction
  when the floor id is 0xFFFF (800AF080).
- `Player_HandleMessage`, message 19, kind 3: USA counts the first 54 caught
  bits (Player +0x800) and sets event flag 56 at 5 or more
  (800AF934-800AFADC). In JP only the script event29 sets flag 56.
  `Door_UpdateAll` skips one lock block when the flag is on, in both builds.
- `Player_HandleMessage`, type 0xDD: USA also sets Player +0x117C to 600
  (800AFAF8). Both builds set +0x10C4 to 600.
- `Player_UpdateItemGet`: where it sets event flag 0x42, USA also sends message
  0x15 for type 0xDD if captured bit 0xDD is still clear (8007B684-8007B6BC).
  That registers its portrait. JP does not.
- `Player_UpdateVacuumMode`: Player +0x10EA is no longer set while a suction
  warp is active (+0x1042) (800B3AB8). That byte starts sound 0x849.
- `Player_UpdateLate`: USA also ends the scan view when Player +0x1058 is set
  (800AEA7C).
- `Player_SetHp`: at 0 HP USA calls
  `Sound_PlayPlayerDeathSeAndSilenceCategories` (800B963C).
- `Player_SetupFromSpawnInfo`: USA sends the HP to the sound system at spawn
  (800AE344).

### Walking on a rail can now be cancelled

`Player_UpdateRailMove` passes on whether another character is pushing the
player (+0x9C >= 0, written by `Character_PushApartPair`). If so,
`PlayerRail_StepTowardTarget` returns -1 before the target is reached
(8007A6E0). `PlayerRail_Update` then calls `PlayerRail_RequestCancel` (8007B05C), which makes the new
request 0x1A; `PlayerState_Request` sets the player state to 0 (80073F60).
JP keeps walking. The old requests 0x1A..0x1F became 0x1B..0x20.

## Ghosts and bosses

| Function | Value | JP | USA |
|---|---|---|---|
| `KtEnObaasan_OnHitPlayer` | frames without contact damage after a hit | none | 60 |
| `KtEnBaby_ExecPoyon` | arrival tolerance per axis | 10 | 15 |
| `KtEnBaby_ExecPoyon` | step per frame | always 20 | at most 20 |
| `KtEnKoopa_ExecWalk_S18` | lower z limit | -2134 | -1700 |
| `KtEnMoku_EnterCharge` | sound when +0x1B9 is set | 0x4853 | 0x4857 |

- `KtEnKihon_OnPlayerContact` and `KtEnKihon_ExecRunEnLight_S104` call two new
  virtual functions (+0xA4 and +0xA0). The base versions are empty. Six
  vtables hold the base versions; only `KtEnObaasan` has its own.
- `KtEnObaasan_OnEnLightDone`: fades out its helper character (target alpha 0)
  when the light reaction ends.
- `KtEnObaasan_OnFrame`: the timer +0x1E8 counts down and contact damage
  (+0x1AD) is on only at 0 (8009BCA0-8009BCE0).
- `KtEnTubone_OnExecSt104`: USA hides the character (flags 0xC000) while its
  alpha is 0 and shows it when it appears (8009DA48, 8009DB88). JP never
  changes the flags here.
- `KtEnKoopa_ExecireEnd`: USA goes straight to state 0xB if head byte +0x2A0 or
  +0x2A1 is set (800A5974).
- `AILamp_EnterHidden`: USA sets character flags 0xC400, JP 0xC000.
- `AIShadow_ExecFuyu`: USA stops the counter that leads to state 3 while the
  player has a vacuum link (8006E5FC).
- `AIGirl_ExecNormal`: USA also sets event flag 91 when the battle starts
  (8006ABC8). event78 tests that flag.

### `KtEnKoopabomb`

- `KtEnKoopabomb_UpdateRollPhysics`: new rolling sound 0x10D1 near the floor,
  louder with speed.
- `KtEnKoopabomb_ReflectOffSurface`: new impact sound 0x18D2 when the impact is
  stronger than 15.
- `KtEnKoopabomb_Execanger_S2D`, `KtEnKoopabomb_Execanger_S4D`: the arena test
  now has a lower y limit.
- `KtEnKoopabomb_ExecNocol_S03`: on release the speed is set to 0 if player
  data +0x56 (suction warp active) or +0x57 is set.
- `KtEnKoopabomb_EnterExplode`, `KtEnKoopabomb_EnterNocol_S06`: USA sends the
  player message 0x33, which frees the bomb from the four held slots at Player
  +0x10EC.

## Rooms, camera, light, furniture

- `RoomVis_AddNeighborRooms`: in game mode 2 USA also shows room 31 from room 26
  (80013CFC). Both builds show rooms 64 and 31 from room 43.
- `PlayerCam_SetSpecialMode`, `PlayerCam_UpdateBySpecialMode`: USA remembers the
  room and drops the special camera mode when the room changes (80021804). JP
  keeps it until something clears it.
- `LightEye_SetupProjection`, `LightEye_PlaceForDepthPass`: the override eye set
  by `Furniture_UpdateLampInDark` is tested first in USA and also selects the
  fixed projection (near 60, far 5110). In JP it only has an effect while
  `LightEye_Enabled` is 1.
- `Event_TriggerPlayerInspect`: USA also refuses to inspect when player data
  +0x78 or +0x94 is 1. JP tests only +0x89 and +0x70B.
- `Furniture_UpdateInstrumentAnim`: USA resets the animation of an instrument
  that goes out of view while playing (80035798).

## Text, HUD, system messages

| Function | Value | JP | USA |
|---|---|---|---|
| `MsgWindow_Run` | characters typed per frame | 1 | up to 3 |
| `SysMsg_Ctor` | text scale | 1.3 | 0.9 |
| `SysMsg_Ctor` | field +0x10 | 100 | 56 |
| `SysMsg_DrawDiscError` | lines for message 11 (disc unreadable) | 2 | 3 |
| `SysMsg_DrawProgressivePrompt` | spacing factors | 2.5 / 1.5 | 2.2 / 1.2 |
| `DataSelect_Draw2D` | help text scale | 0.9 | 0.72 |
| `MsgWindow_Render` and others | number at 804D0518 | 0.9 | 0.85 |
| `MsgWindow_Render` | number at 804D0548 | 0x16 | 0x12 |
| `MsgWindow_DrawChoices` | number at 804D0558 | 0x195 | 0x170 |

- `HudRoomName_Update`: in the scan view USA changes the room-name texture at
  once when the room differs. JP does nothing there in sub-mode 4.
- `ListScreen_Run`: USA fills two panes with "Years Old", or "Year Old" when
  the ghost type is 0x40 (80052698). JP has no such text.

## Data select, options, save

- **Notice about a reset save.** `MemCard_ReadSaveFile` sets a flag when both
  copies of the save are bad. In USA
  `DataSelectMenu_UpdateStateFromCardStatus` then shows a new screen (state
  0x15) and `DataSelect_Run` waits for A, B or Start (8004A998). JP resets the
  file without a notice.
- **Movie entry.** The USA options menu has six rows, JP five. The new row
  returns scene 7 (8004AB08), the movie scene. Its help text is "Press the A
  Button to view scenes from Pikmin(TM) for NINTENDO GAMECUBE(TM)." In JP slot
  7 of `Scene_DescTable` is 0.
- `DataSelect_Run`: after loading the options USA also applies rumble and sound
  (8004A6B8). `GameOptions_ApplySoundMode` forces mono if the console is set to
  mono, and stereo if the console is stereo but the save says mono.

## Money tally and staff roll

- `AccountTally_BuildLayout`: the frame of each portrait shows this game's own
  grade (player data +0x68, 8004DEBC). JP uses `GalleryRec_GetPortraitGrade`,
  the grade in the gallery record.
- The rank and the high-score update moved from `AccountTally_Init` (JP) to
  `AccountTally_BuildLayout` (USA), after the archive has loaded.
- `AccountTally_UpdateGhostPage`: three panes fade in in JP, two in USA (8004F4D0).
- `StaffRoll_Run`: after the last picture USA waits for the music cue or at most
  600 frames (8000FB34, 8000F998). JP waits for the cue only.

## System

- `Boot_InitHeaps`: USA fills the free memory with 0 before it makes the main
  heap. JP does not.
- `SceneTitle_Init`: USA also clears the free part of the second heap.
- `DiscError_Check`: USA clears `DiscError_Active` for drive status 0
  (800062E8). JP leaves it as it was.
- `Game_RunScene`: USA does not run the scene's update once a scene change is
  pending (8000B714).
- `EMeter_LoadTextures`, `PlayerRail_Ctor`: USA sets fields that JP left
  uninitialised.
- `EnemyGenManager_CreateGenerator`: the "slot has a strategy" test looks at the
  whole pointer in JP but only at its low byte in USA (800C2ACC).

## Items: collecting, blinking and expiring

The USA version adds a byte `+0x91` ("life has run out") to items.
`EnItem_Ctor` clears it (800CF908). It is set to 1 when the life timer reaches 0
in `EnFiniteItem_Expire` (800D1380), `EnHeartItem_UpdateActive` (800D1704) and
`EnJewel_UpdateActive` (800D1C78).

| Test before an item is collected | Japan | USA |
|---|---|---|
| Held by something (`+0x5C4` of the Character) | only on the touch path, in `EnItem_IsShownAndSettled` (JP 800CE76C) | in `EnItem_TryCollect` (800D00D8), so on every path |
| Life has run out (`+0x91`) | no test | `EnItem_TryCollect` (800D00EC) |
| Already collected (`+0x90`) | no test here | `EnItem_TryCollect` (800D0100) |

- `EnFiniteItem_TryCollect` (800D114C) is also what the vacuum path calls. In
  Japan it is a full copy of the collect code without any of the three tests
  (JP 800CF818). In the USA it only calls `EnItem_TryCollect`.
- So the Japanese code allows an item to be collected through the vacuum path
  while it is held, after its life ran out, or a second time. That this happened
  in play is likely, not proved.
- The life timer stops once an item is collected in the USA:
  `EnFiniteItem_UpdateLife` (800D1240), `EnHeartItem_UpdateActive`,
  `EnJewel_UpdateActive`. In Japan it kept counting, blinking and expiring.
- `EnJewel_StartActive` (800D1BD4): Japan always plays sound 0x1875. The USA
  version does not play it for object row 204 (`crown`).

## Coins needed for a full heart

The threshold table is under "The hidden-mansion flag" above.
`Player_HasCoinsForDoubleHeart` decides whether a heart of row 205 (`sheart`)
heals 20 instead of 10 (`EnHeartItem_SetupAmount`, 800D1458; these two numbers
did not change).

## Boss Boo (`SaEnBossTelesa`)

| What | Japan | USA | Function |
|---|---|---|---|
| Flight, first 120 frames | straight at the player | swerves around the two split points when within 600 units of the nearer one | `SaEnBossTelesa_ExecFly02` (801382B0-801382CC) |
| Flight, after 120 frames | swerves around the split points | straight at the player | same |
| Start x of the 7 gather lanes | the room's lowest x | -2323 (arena edge -3323 + 1000) | `SaEnBossTelesa_EnterInit` (80137648) |
| Lane width | room width / 7 | 4567 / 7 = 652.4 | same (8013765C-80137688) |
| Player outside all lanes | x stays at the base point | nearest end lane is used | `SaEnBossTelesa_CalcGatherPosByPlayerLane` (80139BA4, 80139C18) |
| Bounce off the arena walls | velocity set only if the speed is not 0 | velocity always set, plus the wall normal x 1.0 | `SaEnBossTelesa_BounceOffArenaWalls` (8013A318-8013A350) |
| Sound with the smoke burst and camera shake | none | 0x4849 | `SaEnBossTelesa_ExecState` (80137480) |

- The test for touching a split point runs only after 120 frames in both versions
  (80137F08). In Japan the boss avoids the split points exactly while the test is
  active; in the USA it no longer does. It is likely that this makes the boss
  easier to split in the USA version.
- `SaEnBossTelesa_ExecTimerThenGotoSt6` (8013850C) computes the gather position
  once instead of twice. The result is the same.

## Other enemies and objects

- `SaEnEater` (the dining-room ghost) has its own music in the USA version. New
  function `SaEnEater_StartBgmWhenPlayerInRoom` (8014B600), called from
  `SaEnEater_ExecWaitThenAttack` (8014A3D0) and `SaEnEater_ExecAttack01`
  (8014A474), requests BGM 0x8000003C once while the player is in its room.
  `SaEnEater_EnterKyoro2` (8014A258) stops all music unless the vacuum already
  held the ghost. Nothing in this class requests that BGM in Japan.
- `AEnBeamBase_ExecVanishOutsideVisibleRoom` (800F6CC4) is an empty handler in
  Japan. In the USA version a projectile of object row 61 (`tomato`) or 157
  (`bone1`) is removed when it is more than 300 frames old and is outside every
  room, or in a room that is not visible.
- `AEnBarbell_EnterThrown` (80106534): the flight time is raised to 1 when it is
  0 in Japan, and when it is below 1 in the USA. A negative time is now caught.
- `SaEnTelesa_ExecNormal_S01` (8013199C): the two sounds of an escaping Boo
  (0x49CC, 0x49C8) are always played in Japan. In the USA they are played only
  when the player and the Boo are in the same area (one byte is compared).
- `EnKarakuri_ExecStop_S01` (800CEDC4): on event flag 0xA9 Japan goes straight to
  state 3. The USA version goes to state 2 (800CEE34), which waits until the
  object is fully opaque and then goes to state 3.
- `EnAtkToritsuki_EnterUntie` (800CE0D8): the USA version sets the three-frame
  counter `+0xA0` back to 0. In Japan it goes on from its old value.
- `khEnStar`: `khEnStar_EnterLaunched` (8018188C) also sets the target alpha to
  255; `khEnStar_EnterFadeOut` (80181D10) also clears the byte `+0x7F`;
  `khEnStar_ExecFadeOutThenGotoSt7` (80181D94) checks the effect pointer before
  using it, which Japan does not.
- `PEFirepMgr_UpdateFires` (8016D2E0): the USA version clears the float `+0x28` of
  each fire slot at the start of every update.
- `KtEnObaasan_Create` (800EF9EC) and `KtEnKoopabomb_Create` (800F050C) allocate 4
  bytes more (0x280 to 0x284, 0x1D4 to 0x1D8).

## Memory card

- First save, `MemCard_WriteSaveFile` (80186290). The file has two copies of the
  save data. Japan writes the first copy and fills the second one (file offset
  0x2000) with zeros. The USA version writes the real data with a checksum to both
  (801862D4-801862F8).
- Japan sets the file status (banner and icon) right after writing the banner. The
  USA version does it only after the data is written and read back (80186390).
- `MemCard_ReadSaveFile` (801863CC): the USA version also checks the file status
  with the new `MemCard_IsFileStatusValid` (8018677C) and resets the save data if
  it is wrong. The player is told; see "Data select, options, save" above.
- `SaveFile_SetComment` (801865A0): the text in the memory card screen is
  `Luigi's Mansion` / `Last saved on %d/%d` instead of `ルイージマンション` /
  `%d月%d日のセーブデータです`. Both print the month, then the day.

## Music

- **Vacuum music**, `Sound_SetPlayerVacLinked` (8018BBB8), stage 2:

  | | Japan | USA |
  |---|---|---|
  | Start | at once | after 3 frames (`Sound_DeferredStartVacLinkBgm`, 8018BAC0) |
  | Condition | BGM 0x80000007 is playing | the same; if the music itself has sent cue 5, any main BGM |
  | Tune | 0x80000013 | 0x80000013, or 0x80000014 after cue 5 |
  | Afterwards | BGM 7 | the BGM that was playing before (not if 0x80000012, the death music, plays) |

  Cue 5 is a sequencer callback that only the USA version handles
  (`JAAMain_SeqCallback`, 8018DAC4). No code in Japan names tune 0x80000014.
- **Tempo and footsteps**, `Sound_UpdateMainBgmFrame` (8018BD84). In Japan the
  mansion music always follows the player's steps. In the USA version it does so
  only in layer 7, the lit room (8018C110-8018C130). At exactly 12 frames per step
  the factor is 1.0 in the USA and 1.2 in Japan (8018C1B8; JP 8018A000).
  The first tempo change after a track starts is immediate in the USA; in Japan it
  takes 10 frames like the later ones.
- **Rooms**, `Sound_OnPlayerAreaCodeChanged` (80189858), stage 2. Three area codes
  are new in the USA version; in Japan they take the default (BGM 7):

  | Area code | USA |
  |---|---|
  | 0x0A | starts BGM 0x80000057 if the room light bit 0 is set (80189A8C) |
  | 0x39 | volume of sound category 4 is 0x50 inside, 0x7F again outside (80189AF4, 80189A5C) |
  | 0x46 | BGM 7 stops inside and starts again outside (80189B08) |

- `Sound_UpdateBgm07TracksForZone` (80189488): track changes fade over 60 frames in
  the USA when BGM 7 is already playing, otherwise at once. Japan uses the
  caller's value (0), and 30 frames in areas 0x13, 0x20 and 0x41.
- `Sound_SetPlayerVacLinked` and `Sound_DeferredVacuumLoopUpdate` (8018A990): stage
  0xD uses the track mix of BGM 0x8000002E in the USA. Japan uses the mix of
  0x8000002B in both stage 0xA and stage 0xD. Rows of `Sound_BgmTrackMixData`
  (8038EC08) for 0x2B, 0x2E and 0x31 also differ.
- `Sound_StartMainBgm` (801889FC): for BGM 0x80000021 the USA version also resets
  the pause mode and, if needed, the scene's sound state.
- Two music entries are new in the USA sound table (`JaiInit.aaf`): 0x57 and 0x58
  (89 against 87). 0x58 is script BGM number 53 and is played by `event68.szp`.

## Sound effects

- **Some sounds now die away with distance.** The falloff code
  (`AudioSound_CalcDistanceVolume`, 801982B4) is the same in both versions, but the
  curve number, bits 16-18 of an entry in the sound table of
  `AudioRes/JaiInit.aaf`, was changed. Curve 0 falls to the "far" volume at the
  full distance and stays there. Curves 4-7 fall to silence much earlier.

  | Sound entries | Japan | USA | Silent at (share of the full range) |
  |---|---|---|---|
  | 0x40D0-0x40D2, 0x40D4-0x40DF | 0 | 4 | 1/2 |
  | 0x40C2, 0x4120-0x4125 | 0 | 5 | 1/4 |
  | 0x40C0, 0x40C1, 0x40D3, 0x4199, 0x419C, 0x419D | 0 | 6 | 1/8 |
  | 0x419F | 0 | 7 | 1/16 |

  The range is counted from the minimum distance. Entry numbers leave out bit
  0x800, which the code may add. The sounds are not named here, because no code
  constant leads to them; they are probably started from data files.
- Three priorities changed in the same table (a higher value wins a voice more
  easily): 0x2026 from 0x80 to 0xA0, 0x2030 from 0xFF to 0xA0, 0x208E from 0x80 to
  0x70.
- Seven entries that are empty in Japan are filled in the USA table: 0x10D0-0x10D3,
  0x200F, 0x3022, 0x4057. Their uses in the USA code:

  | Sound | Where |
  |---|---|
  | 0x10D0 | stage 9 background, `Sound_UpdateForPlayerSoundZone` (80189C9C) |
  | 0x10D1 | rolling bomb of the final boss, `KtEnKoopabomb_UpdateRollPhysics` (800A8F34) |
  | 0x18D2 | bomb bouncing, `KtEnKoopabomb_ReflectOffSurface` (800A911C) |
  | 0x280F | the player's death, `Sound_PlayPlayerDeathSeAndSilenceCategories` (8018B7D4) |
  | 0x4857 | `KtEnMoku_EnterCharge` (800A1818), instead of 0x4853 when byte `+0x1B9` is set |
  | 0x3822 | script sound 98 (Japan 0x28D1), played by `event52.szp` |

  No code or script use of 0x10D3 was found.
- `Sound_PlayPlayerDeathSeAndSilenceCategories` (8018B7C8, USA only) also blocks
  sound categories 1 and 4 and fades them to 0 in 3 frames. `Player_SetHp` calls it
  (800B9640) after requesting the death music, which both versions do.
  `Sound_ResetForStage` (8018C9F8) unblocks them again.
- The rolling bomb's pitch follows its speed: 0.35 + 0.65 x speed share, and it
  stops at a share of 0.1 or less (`Sound_ModulateBombRollSeOrStop`, 8018D244, USA
  only).
- Script sound numbers 221-226 are new (`Sound_SeIdTable`, 8038E728, 227 entries
  against 221): 0x49AB, 0x4849, 0x4959, 0x4985, 0x4995, 0x4A11. The USA scripts
  use all of them except 222. The sounds themselves are on both discs; see
  [the script list](version_differences.md#event-scripts-one-by-one).
- `JAAAnimation_StartSound` (8018D334): Japan never starts an animation's sound
  when it is outside the listener's zone. The USA version starts it, except when
  the sound id has bit 0x800, the handle is in use, or byte 0 of the animation
  entry is 1.
- `Sound_UpdateForPlayerSoundZone` (80189BDC): sound 0x10CE is not played in area
  code 0x29 in the USA version.
- `Sound_ResetForStage` (8018C9F8): Japan sets the sound code's copy of the
  player's HP back to 100. The USA version does not.

## Audio library

- Loading sequences, `AudioSys_UpdateSeqDataLoads` (80192274): when all data slots
  are taken, the USA version frees one that is no longer in use, or gives the
  sound up. Japan leaves the request waiting. A new "loading" byte `+3` keeps a
  slot from being used twice (`AudioSys_OnSeqDataLoaded`, 80193960;
  `AudioSys_LoadSoundInfo`, 80196058), and `AudioSys_PickSeqDataSlot` (80195D80)
  handles "no slot".
- Streams: stopping one starts the DVD audio reader again in the USA
  (`AudioSys_StopSound`, 8018F8D4). `StereoStream_Open` (8019480C) no longer frees
  the old channels itself; it sets a flag and `StereoStream_FrameCallback`
  (80194A80) frees them.
- `AudioSeqTrack_Init` (801A93E0) and `AudioSeqTrack_Close` (801A9C20) clear the
  mute bits `+0x39A`/`+0x39C`. In Japan a reused track kept the old ones.
- `AudioSys_SetPauseMode` (8018D814) no longer touches sequence slot 2.
- The debug messages are gone from six functions: `AudioHeap_Alloc`,
  `AudioHeap_Init`, `AudioDsp_FlushPendingCmd8B`, `AudioSeqTrack_Exec`,
  `AudioSeq_ExecCommand` and `AudioSeq_CmdFB`. The last one is a sequence command
  that prints a text from the music file; the USA version reads the text and
  throws it away.

## Left over, or without effect

- Japan: `BillManager_CreateModels`, `Bill2Manager_CreateModels` and
  `Bill3Manager_CreateModels` store the colour 255, 255, 255 and
  `BillManager_UpdatePiece` stores the alpha 180 in a record at JP 804A1914
  (`BillManager_PieceColor`). Nothing reads it. The USA version removed it.
- Japan: `Sound_UpdateBgm07TracksForZone` stores two debug values,
  `Sound_Bgm07ZoneUpdateFrame` and `Sound_Bgm07ZoneFadeFrames` (JP 804A1D8C,
  804A1D90), that nothing reads.
- Both: `AudioSys_AllocateSeVoices` (80190E68) has a shorter cut-off distance for
  sounds with flag 0x20, and the formula changed (Japan: distance squared / 10 /
  1024; USA: distance squared). No sound entry on either disc has that flag.
- USA: sound entry 0x10D3 and script sound 222 are filled but no use was found.
