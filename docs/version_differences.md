# Differences between the versions

What separates the Japanese release (`GLMJ01`) from the USA release
(`GLME01`). Everything here comes from comparing the two discs; descriptive
names are our own (see `docs/naming_log.md`).

| | Japan | USA |
|---|---|---|
| Build stamp in `main.dol` | Aug 28 2001, 03:09:59 | Sep 24 2001, 14:49:49 |
| `main.dol` size | 3,754,304 bytes | 3,799,584 bytes |
| Functions dtk finds | 10,890 | 10,988 |
| Files on the disc | 820 | 847 |

## How the port works

`tools/port_symbols.py` lines up the functions of both builds in link order
and carries names, object boundaries and source-file splits from the USA
version to the Japanese one.

- 11,215 functions and code fragments are matched: 11,033 have identical code
  once addresses are masked, 163 were changed but keep their place, 11 are
  placed by what refers to them, and 8 were rewritten but fill the same table
  slot or have the same callers.
- The check: two matched functions must refer to matching things at the same
  instruction. The alignment does not use this, so it is a real test. Of
  31,891 such references 31,886 agree. One match was rejected.
- 17,578 data objects are matched, by references or by identical contents.
- Units in `splits.txt` keep their USA name (`tu_<USA address>`), so the same
  source file has the same name in both versions.

Known limits: a changed function keeps its USA name, although its behaviour
may differ in detail, and in `.bss`, where there is nothing to compare,
objects between two matched ones are placed by distance alone (509 objects).

```sh
python3 tools/port_symbols.py --from GLME01 --to GLMJ01 --report
```

The report lists every function that exists in one version only and every
function whose code changed.

## Only in the USA version

- **The whole movie player.** The scene that plays a movie (`SceneMovie_*`,
  `Movie_*`), the video decoder (`Hvqm4_*`), the audio streamer that feeds it
  (`AudioFileStream_*`) and the locked-cache helpers it needs. The Japanese
  disc has no `Movie` folder; the USA one has `Movie/pikminS.h4m`.
- `SaveData_SetWasReset` / `SaveData_WasReset`: a flag about a reset save.
- `KtEnKihon_OnHitPlayer`, `KtEnObaasan_OnHitPlayer` and their
  `OnEnLightDone` partners; `Player_SubtractHp`;
  `SaEnEater_StartBgmWhenPlayerInRoom`; `MemCard_IsFileStatusValid`.
- English text and textures: `Ending/English`, `Kawano/ENGLISH`, room-name
  textures `e_*.bti` where the Japanese version has `j_*.bti`, and
  `Game/game_usa.szp`.

## Changed code

What each of the 182 changed functions does differently is in
[version_code_changes.md](version_code_changes.md). The changes a player could
notice:

| | Japan | USA |
|---|---|---|
| Hidden mansion: damage to the player | normal | doubled |
| Coins needed before a heart (`sheart`) heals 20 instead of 10 | 100 | 200 (400 in the hidden mansion) |
| Boss Boo | swerves around the points where it can be split, just when it can be split | swerves only before that; its lanes always span the arena |
| Bowser's run with the head on backwards (`KtEnKoopa_ExecWalk_S18`), lower z limit | -2134 | -1700 |
| Being pushed while walking on a rail | keeps walking | the walk is cancelled |
| Item touched by the vacuum after its time ran out | can be collected | cannot |
| Music while the vacuum holds a ghost | one tune, then the mansion music | two tunes, then whatever played before |
| Dining-room ghost | no music of its own | its own music |
| Text speed | 1 character per frame | up to 3 |
| Damaged save data | reset without a word | a notice is shown |
| Options menu | 5 rows | 6 rows (the new one plays the movie) |

## Changed data

- **Map 2 (the mansion).** The Japanese version has one more row each in
  `characterinfo`, `furnitureinfo` and `treasuretable`, and two more in
  `railinfo`. The paths `escape_12` and `escape_18` have one and two more
  points. Three rows of `roominfo` differ (`sound_room_code` twice, `Lv`
  once), one row of `groupinfo` (`VRbox`), one object is moved by 50 units,
  and 147 floor polygons have another `sound_material`.
- **Collision of map 2.** 101 of 11,829 triangles differ, in two places. In the
  Safari Room (52) the far wall stands at x 4,120 in Japan and 4,100 in the USA
  (91 triangles). At the Bottom of the Well (69) a small block is 350 units tall
  at x 710 to 790 in the USA, but 10 units tall at x 680 to 710 in Japan. The
  other 13 collision files are identical.
- **Rooms.** `room_70`'s model is larger (285,088 against 209,376 bytes) and
  one furniture model of `room_08` (`reizo.bin`) differs.
- **Event scripts.** 33 of the script texts differ, mostly in sound-effect
  numbers and waiting times. Some USA scripts hold staff notes that the
  Japanese ones lack; one next to a wait command reads "アメリカ版より"
  ("from the American version").
- **Sound.** All three wave banks, the audio setup file and the sequence
  archive differ.
- **Models.** Small changes in `boy`, `father` and `kopabody` (animation
  sound timing and one key animation).

### Found in a second comparison

- **Refrigerator in the Kitchen:** the same picture with one word changed. In Japan the two boxes
  read "Chees", in the USA "Cheese" (`room_08/reizo.bin`, one 128 x 128 texture).
- **Secret Altar (70):** the USA room model has two extra parts at the front wall, a
  door with a spade and bones (28 triangles) and a round yellow knob (48), and
  their two textures. The Japanese model lacks them. It is still larger, because
  it stores five textures twice.
- **Billiards Room (12):** the extra Japanese `furnitureinfo` row is a picture,
  `gakub01`, at (-575, 250, -3710).
- **`characterinfo`:** Japan has three `kdust` at z 190 in the basement hallway; the
  USA has two, at z 120 and 130. The extra `treasuretable` row is `key_72` for room 57.
- **`omark` tiles:** four of the six have `not_transparent` 1 in the USA, 0 in Japan.
- **`map4` `characterinfo`:** `dluige03` is `invisible` 1 in the USA, 0 in Japan.
- **`escape_12`** has one more first point in Japan (-2040, 260, -3880); **`escape_18`** two more,
  near (-1540, 260, -4150).
- **Same rows, different bytes:** `eventinfo`, `keyinfo`, `polygoninfo`, `generatorinfo`,
  `enemyinfo` and `observerinfo` of map 2 differ only in bytes after the end of
  strings, which are leftover memory of the export tool (formats.md).
- **Models:** the sounds of `boy` (`deru`, `syutugen`) have volume 97 in the USA and
  127 in Japan; the shock sound of `father` starts at frame 0 instead of 9.
- **Music archive:** `HeyHoo.com` and `Demo_Star.com` are only on the USA disc (89 entries
  against 87). 27 other entries differ. `Fishing_Event` has 11,360 bytes in the USA and 96
  in Japan. `Mario02.com` 22,848 against 27,808, `PianistQuiz01` 1,312 / 768,
  `PianistQuiz02` 1,632 / 832, `PianistQuiz03` 608 / 800.
- **Banner in the console menu (`opening.bnr`):** the picture says "Luigi's Mansion" in the USA and
  "Luigi Mansion" in Japan; the texts differ.
- **All 189 `.prm` files are the same,** and all other loose files not named here or in
  version_differences.md.
- **Only on the USA disc:** `Game/game_usa.szp`, `Kawano/ENGLISH/` (8 files), 13 pictures in
  `Ending/English/`, `Movie/pikminS.h4m`. No file is only on the Japanese disc.

## Text only in the Japanese executable

The Japanese version keeps the messages the USA one has in English. Our
translations:

| Address | Text | Meaning |
|---|---|---|
| `802FB468` | ディスクを読み込んでいます。 | Reading the disc. |
| `802FB488` | 「ルイージマンション」のディスクをセットしてください。 | Please insert the "Luigi Mansion" disc. |
| `802FB4C0` | ディスクカバーを閉めてください。 | Please close the disc cover. |
| `802FB4E4` | このディスクは「ルイージマンション」のディスクではありません。 | This disc is not the "Luigi Mansion" disc. |
| `802FB524` | ディスクを読めませんでした。 | The disc could not be read. |
| `802FB544` | くわしくは、本体の取扱説明書をお読みください。 | For details, please read the console's instruction manual. |
| `802FB5EC` | 本体のパワーボタンを押して電源をＯＦＦにし、 | Press the console's power button to turn it off, and |
| `802FB61C` | 本体の取扱説明書の指示に従ってください。 | follow the instructions in the console's manual. |
| `802FB680` | プログレッシブモードで表示しますか？ | Display in progressive mode? |
| `802FB6A8` | 画面表示モードは | The screen display mode |
| `802FB6BC` | インタレースモードに | to interlaced mode |
| `802FB6D4` | セットされました。 | has been set. |
| `802FB6E8` | プログレッシブモードに | to progressive mode |
| `80329700` | エリア２まで (also ３, ４) | Up to area 2 (3, 4) |
| `80329848` | せっていかんりょう！じゃ。 | Settings complete! |
| `8037D8E8` | ルイージマンション | Luigi Mansion |
| `8037D8FC` | %d月%d日のセーブデータです | Save data from month %d, day %d |
| `804990EC` | はい | Yes |
| `804990F4` | いいえ | No |

## Unused content in both versions

The switches listed in `docs/unused.md` as never set are just as dead in the
Japanese version: the extra-player count, the depth-of-field pass, the manual
shadow-light control, the particle statistics and the debug-print object are
read by the same functions, and nothing in either version turns them on. The
rail and collision debug drawing code is identical too.

Comparing the two discs has not turned up any file that exists only on the
Japanese one, apart from two version-control leftovers
(`CVS/Entries.Log`, `Ajioka/CVS/Entries.Log`). The first of them
adds the folders `Koga`, `Kohno`, `Sato`, `demo` and `movie`, so a movie
folder was already in the project's file tree although this disc carries no
movie.
