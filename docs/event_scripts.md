# Event scripts (GLME01)

Each `Event/eventNN.szp` archive holds a text script (`eventNN/text/eventNN.txt`)
and, for most events, a message file (`eventNN/message/messageNN.csv`), plus
camera (`.cmn`) and light (`.lig`, `.lio`) files that the script names. This
page documents the script language as the interpreter in `main.dol` reads it.
Everything here comes from the code; the scripts on the disc were used only to
check the result and to count usage.

Lister and checker: [`tools/formats/event_script.py`](../tools/formats/event_script.py).

    python3 tools/formats/event_script.py list  files/Event/event08.szp --messages --skipped
    python3 tools/formats/event_script.py stats files/Event
    python3 tools/formats/event_script.py check files/Event

## Method

1. The tag names are stored in `main.dol` as a table of 131 fixed 32-byte
   entries at `0x80339C6C` (`WINDOW`, `SAY`, `SPEAK`, ... `END`). It is
   immediately followed by two jump tables (`0x8033ACE4`, 115 entries;
   `0x8033AEB0`, 131 entries) and an 11-entry state table (`0x8033B0BC`).
2. The readers of the name table are `EvtScr_FindNextTag` (find next tag),
   `EvtScr_RunActorCommand` (the `ACTOR` command) and `EvtScr_Interpret` (`8006385C`) (the interpreter).
   They copy the text between `<` and `>` and compare it with each entry in
   turn (`strcmp`, `fn_80205214`). The match index selects the handler.
3. Each handler was read in the disassembly. The table in this page was
   generated from the jump tables and checked against the tag table, so every
   handler address is the jump-table entry for that index.
4. `event_script.py` reimplements the reader (the same byte-level rules) and
   was run over all 99 scripts on the disc.

## Loading and running

| Function | Role |
|---|---|
| `EventMgr_Update` (`8002B7BC`) | Event manager: builds `/Event/event%02d.szp` from the event number (event object `+0x38`), mounts it, calls the loader, then calls the runner once per frame. |
| `EvtScr_Load` (`80065DDC`) | Loader. Takes the **first file** of the archive's `/text` directory as the script and the first file of `/message` as the message file. File names are not checked. Stores the event number at context `+0x0`, clears the `CANCEL` flag, and sets state 1 if the state was 0. |
| `EvtScr_Run` (`80065F7C`) | Runner: `fn_8006385C(&ctx)` with the context at `0x803D2D40` (`lbl_803D1D40 + 0x1000`). Returns 1 when the script has ended. |
| `EvtScr_Interpret` (`8006385C`) | The interpreter (one call per frame). |
| `EvtScr_ResetContext` (`80063688`) | Resets the context: window 0, states, cancel flag, and all 256 script flags. |
| `EvtScr_Clear` (`80065DA4`) | Clears the script and message pointers (called at event teardown). |

Context fields used by the interpreter (offsets from `0x803D2D40`):

| Offset | Size | Use |
|---|---|---|
| `0x00` | s16 | Event number at load. The interpreter does nothing while the current event number (`EventMgr_GetCurrentEventNo`) differs. |
| `0x04` | s32 | Index of the tag being executed. |
| `0x08` | u8 | Current window (`WINDOW`). |
| `0x09` | u8[] | Counters. `CLEARCOUNT`/`COUNTUP`/`COUNTJMP`/`CHECKTELESA` use counter 0; `COUNTJMP2(n)` reads counter n. Game code sets them with `EvtScr_SetCounter(n, value)`. |
| `0x0C` | ptr | Script read position. |
| `0x10` | ptr | Message file. |
| `0x1C` | s32 | Wait state (below). |
| `0x20` | s32 | `WAIT` frame counter. |
| `0x24` | s32 | Set by `CANCEL`. |
| `0x28` | char[16] | Shared string buffer: current jump label, `ACT`/`CAMERA`/`GCAMERA`/`PATHLIGHT`/`GPATHLIGHT` names. 15 bytes plus NUL; the longest such string on the disc is exactly 15 (`kamera_yure.cmn`). |
| `0x38 + w*0x104` | s32 | Colour of window `w` (`COLOR`). |
| `0x3C + w*0x104` | char[0x100] | Text buffer of window `w` (four windows, 0-3). |
| `0x448 + i*0x20` | char[32] | Label slots for `CHOICE`, `RAMDOMJMP`, `COUNTJMP`. |
| `0x548 + i*0x20` | char[32] | Choice text slots. |
| `0x648` | u8 | Flag waited on by `EVENTWAIT`. |
| `0x659` | u8[32] | 256 script flags (bit `n & 7` of byte `n >> 3`). |

### Frames and waiting

On each call the interpreter first looks at the state (`+0x1C`):

| State | Set by | Meaning on the next call |
|---|---|---|
| 0 | state 9 | Finish: release Luigi, clear the script pointer, return 1. |
| 1 | load; every command | Run. |
| 2 | `SPEAK` | Run (same as 1 here; game code can read the state with `EvtScr_GetState`). |
| 3 | `ANYKEY` | Wait for A or B (`pad+0x1C & 0x300`). If a text window has finished printing, play sound `0x380B` and run; otherwise finish the text at once and keep waiting. |
| 4 | `WAIT(n)` | Decrement the counter; run when it reaches 0. `WAIT(0)` would wait about 2^32 frames (no script uses it). |
| 5 | `CAMERAWAIT` | Run when the camera animation reports done (`EvtCamera_IsFinished`). |
| 6 | `EVENTWAIT(n)` | Run when flag n has been cleared. |
| 7 | `CHOICE` | Wait for a choice (`MsgWindow_GetChoice` returns -1 until then), copy that choice's label and jump to it. |
| 8 | `WARPMOVE` | Finish the warp (`Wipe_StartIn`), then run. |
| 9 | `END` | Wait until `MsgWindow_IsAnyActive()` returns 0 and `Wipe_State` is 0 (apparently the windows closing), then go to state 0. |
| 10 | `ENDLESS` | Never run again. |

In the run state the interpreter executes **one command per frame**: after
each handler it returns, unless a `FRAMESTART` is open. `FRAMESTART` sets a
local "keep going" variable and `FRAMEEND` clears it, so everything between
them runs in the same frame. Commands that set a wait state inside such a
block do not stop it; the wait starts on the next frame. Unknown tags and
`CASE` also use up a frame each outside a block.

## Grammar (as read by the code)

The interpreter never tokenises lines. Its main loop (`EvtScr_Interpret` (`8006385C`)
`0x80063C3C`) is:

1. Skip bytes until a `<` (no end-of-buffer check).
2. Copy bytes up to `>` as the tag name and look it up (exact,
   case-sensitive; 131 names).
3. Jump to the handler. The handler reads exactly the arguments it needs
   from the bytes right after the `>`, then the loop repeats.

So **everything that is not a tag or a tag's arguments is ignored**: there is
no comment syntax. `//`, `/* */`, `---`/`===` rules, Japanese notes, and lines
whose `<` was deleted (90 lines on the disc look like `ACTOR>"demo_luigi"MASKOFF>`,
a way of commenting out a line) are all skipped as free text. An ASCII `<` in
a note would start a tag; none of the disc scripts has one (Shift-JIS trail
bytes are never `0x3C` or `0x3E`). About 39% of the script bytes on the disc
are skipped text.

Argument readers (inlined in most handlers; out of line in `EvtScr_ReadIntArg`,
`EvtScr_ReadParenInt`, `EvtScr_ReadStringArg`):

| Kind | Written | Exact rule |
|---|---|---|
| integer | `(n)` | Skip one byte without looking at it, copy up to the next `)`, skip it, `atoi` (`atoi`). Negative values work (`THUNDERN(-3400)...`). |
| string | `"text"` | Skip one byte without looking at it, copy up to the next `"`, skip it. |

Because the opening byte is skipped blindly, arguments must follow the `>`
or the previous argument directly. A missing argument makes the reader take
bytes from further on (the checker reports this; no disc script does it).

`ACTOR` reads a string (the actor name), skips to the next `<`, and reads one
more tag, the sub-command, which applies to that actor (`EvtScr_RunActorCommand`). The
actor is found by name with `Character_FindByName`; if it does not exist the
sub-command is not run. Only tag indices 8-122 have actor handlers; any other
sub-tag, or one whose actor handler is the shared exit, does nothing.

### Labels and jumps

`<CASE>"label"` marks a jump target. The main loop treats `CASE` as a no-op
(its label is skipped as free text), so execution falls through labels.

A jump copies the chosen label into the buffer at `+0x28` and calls
`EvtScr_FindNextTag` repeatedly. That function finds the next tag from the current
position; when it is `CASE` (index 15) the jump reads its string and compares
it. The search **only goes forward** from the jump. There is no backward
jump, so scripts cannot loop, and a label that does not exist further down
makes the reader run past the end of the script. A jump costs one frame and
execution continues after the matching `CASE` tag.

| Command | Arguments | Target |
|---|---|---|
| `RAMDOMJMP` | `"l0""l1"...` | `rand() % count` (LCG at `Rand_Next` (`80009638`)). With one label it is an unconditional goto; 267 of the 282 uses are that. |
| `CHECKFLAG` | `(f)"on""off"` | `on` if flag f is set, else `off`. |
| `GHOSTTOTAL` | `(n)"ge""lt"` | `ge` if the value at player data `+0x6C0` is >= n, else `lt`. |
| `COUNTJMP` | `"l0""l1"...` | Label number counter 0. The labels before it are stored in the 0x20-byte slots at `+0x448`. |
| `COUNTJMP2` | `(c)"l0""l1"...` | Label number counter c. Skipped labels go through `+0x28`, so the list has no length limit (event77 has 136 labels). |
| `CHOICE` | `"label"(msg)"label"(msg)...` | Shows up to four choices; the chosen one's label. |

`CHOICE` reads `"label"(msg)` pairs until the next byte is `<`. Every script
ends the list with `<LISTEND>`, which is **not** a known tag: it only stops
the pair loop and is then skipped as an unknown tag. Each `msg` is a message
number; the line is copied to a choice slot (`EvtScr_CopyChoiceLine`) and registered
with `MsgWindow_SetChoice` (four slots of 128 bytes).

`CHECKTELESA(t0)(t1)(t2)(t3)(t4)` sets counter 0 to the first i for which
the value at player data `+0x74` is <= `ti`, or 5 if none is. Every use is
followed by a six-label `COUNTJMP`. A note next to it in event16 says the
same in Japanese ("jumps to the place greater than the previous value and up
to the next value"). The name and the event contexts suggest the value is the
number of Boos caught (*teresa* is the Japanese name for a Boo). In an emulator,
setting that number to 19/20 and 39/40 switched the branch in event85, event96,
event73 and event16.

### Messages

`<SPEAK>(n)` calls `EvtScr_BuildMessage(ctx, n)`. It walks the message file from the
start, counting `CR` bytes: each `0x0D` ends a message and skips one more byte
(the `LF`). Message n is therefore line n of the file, **counted from 0**,
with `CR LF` as the separator. Commas have no meaning; the `.csv` name is
only a name. Inside a message:

- a bare `LF` is a line break inside the window;
- a byte in `0x80-0xBF` or `0xE0-0xFB` is taken as a Shift-JIS lead byte and
  copies two bytes (this range would also catch half-width katakana
  `0xA1-0xBF`, which none of the files use);
- `<anything>(c)` switches the text colour: the name between `<` and `>` is
  not read, only `(c)`. `c` indexes eight RGBA colours at `0x80339C48`
  (white, green, red, orange, black, light blue, cyan, yellow); 8 or more
  gives white. The English files always write `<COLOR>(c)`.

The window text starts with two escapes, `ESC CC[%08x]` and `ESC GC[%08x]`
(strings at `0x8033ACCC`/`0x8033ACD8`), and is shown with `MsgWindow_SetText`. A
`SPEAK` does not wait for the text; scripts follow it with `ANYKEY` or `WAIT`.

Example (event01): `<SPEAK>(2)` shows message 2, `Ouch...`; the Japanese note
after the tag in the script is `イタタタ・・・` ("Ow ow ow...").

**Quirk.** The choice copier (`EvtScr_CopyChoiceLine`) handles `LF` by adding 2 to the
byte *in the message file* (turning it into `0x0C`) instead of advancing the
pointer, and in lines it is skipping it steps over the `LF` and the byte after
it. `EvtScr_BuildMessage` has a matching `0x0C` case that writes a line break. As
compiled, a `LF` inside a choice line therefore modifies the loaded message
file. No choice line on the disc contains a `LF`.

### What happens to the text after `<SPEAK>(n)` (and other free text)

It is never read. The evidence is the code path:

1. `SPEAK` (`0x80063D78`) reads one integer: it skips the `(`, copies up to
   `)`, and leaves the read position on the byte after `)`.
2. It passes n to `EvtScr_BuildMessage`, which reads only the message file (`+0x10`),
   never the script.
3. Control returns to the main loop, whose first step skips bytes until the
   next `<` (`0x80063C3C`). The Japanese after the tag is passed over there,
   byte by byte, without being copied or compared.

The same loop skips every other free-text line. 362 `SPEAK` tags on the
disc are followed by text on the same line, 323 of them Japanese.

The only command that *displays* script text is `SAY` (`0x80063D50`,
`EvtScr_CopyLineToWindow`): it copies the rest of the line, up to `LF`, into the current
window, with `<x>(c)` colour changes and `\` + one byte as a line break. No
script on the disc uses `SAY`. It copies byte by byte, so Japanese text whose
second byte is `0x5C` (`\`) would be broken.

## Command table

"Top" and "actor" give the handler for the tag used directly and as an
`ACTOR` sub-command; `-` means the tag does nothing in that position (the
handler is the shared exit, `0x80065D78` or `0x80063668`), and a blank actor
column means the index is outside the actor table. Uses are counts over the
99 scripts (top level + actor). Confidence: **H** the effect is clear from the
code alone; **M** the mechanism is clear but the in-game meaning is inferred
from the name or context; **L** only the call is known.

"Player message m" means `Player_SendMessage(0, m, ...)`, which looks up player 0
(`Player_Get`) and passes message m to its handler (`Player_HandleMessage`). "Actor
flag" means a bit in `actor+0x40`.

| # | Tag | Args | Top | Actor | Uses | What it does | Conf. |
|---|---|---|---|---|---|---|---|
| 0 | `WINDOW` | `(w)` | `80063CF0` | | 968 | Select text window w (0-3) for later `SPEAK`/`COLOR`. Disc uses 0 and 2. | H |
| 1 | `SAY` | text to end of line | `80063D50` | | 0 | Show the rest of the script line in the window (see above). | H |
| 2 | `SPEAK` | `(n)` | `80063D78` | | 1110 | Show message n (0-based line of the message file). | H |
| 3 | `COLOR` | `(c)` | `80063DFC` | | 968 | Store c as the window's colour and pass it to `MsgWindow_SetColor`, which keeps 0-20 per window (others become 0). Disc values 0-20; likely the speaker/window style. | M |
| 4 | `CLOSEWINDOW` | `(w)` | `80063E74` | | 353 | Close window w (`MsgWindow_Close`). | M |
| 5 | `WAIT` | `(n)` | `80063ED4` | | 938 | Wait n frames (state 4). | H |
| 6 | `LUIGISTOP` | | `80063F3C` | | 84 | Set Luigi's actor flag `0x10`, reset his action (`Character_SetVelocity`, `Character_SetAction`). | M |
| 7 | `LUIGIFREE` | | `80063F74` | | 137 | Clear Luigi's actor flag `0x10`. | M |
| 8 | `HP` | `(n)` | `80063FF8` | `8006364C` | 4 | Top: player message `0x0E` with n. Actor: store n as the actor's s16 at `+0xFC`. Disc uses only the actor form. | M |
| 9 | `HPMAX` | `(n)` | `80064070` | - | 0 | Player message `0x0F` with n. | M |
| 10 | `CAMERA` | `"file"` | `800640E8` | - | 4 | Start a camera file (`EvtCamera_Start` (`80024474`)). | M |
| 11 | `CAMERAWAIT` | | `800641C8` | - | 0 | Wait for the camera to finish (state 5). | H |
| 12 | `FLAGON` | `(f)` | `800641D4` | - | 195 | Set script flag f (0-255). | H |
| 13 | `FLAGOFF` | `(f)` | `80064214` | - | 101 | Clear script flag f. | H |
| 14 | `CHECKFLAG` | `(f)"on""off"` | `80064254` | - | 89 | Jump on flag f. | H |
| 15 | `CASE` | `"label"` | - | - | 790 | Jump target; no-op when reached. | H |
| 16 | `ACTOR` | `"name"<SUB>...` | `80064310` | - | 1307 | Run sub-command on the named actor (`EvtScr_RunActorCommand`). | H |
| 17 | `ACT` | `"anim"` | - | `80063034` | 661 | Set the actor's action/animation by name (`Character_SetActionByName`). | M |
| 18 | `LOOK` | `"actor"` | - | `800630A8` | 83 | Turn the actor towards another actor (angle from the two positions, stored at `+0x8A`). | M |
| 19 | `PATH` | `"path"` | - | `8006315C` | 25 | Attach the actor to a named path (`ObjArc_FindPth`), saving its position. | M |
| 20 | `STOP` | | - | `80063218` | 34 | Set actor flag `0x10`, reset action. | M |
| 21 | `FREE` | | - | `80063238` | 1 | Clear actor flag `0x10`, reset action. | M |
| 22 | `SE` | `(id)` | `8006431C` | `800635DC` | 465 | Play sound id (`Sound_PlaySe`); the actor form passes the actor's position. | M |
| 23 | `LEVSE` | `(id)` | `80064384` | - | 2 | Same call as top-level `SE`. | M |
| 24 | `LEVSTOP` | `(id)` | `800643EC` | - | 2 | Stop sound id (`Sound_StopSe`). | M |
| 25 | `BGM` | `(n)` | `80064454` | - | 169 | Start music n (`Sound_PlayBgm`). | M |
| 26 | `BGMSTOP` | | `800644BC` | - | 13 | Stop music (`Sound_StopBgm`). | M |
| 27 | `KEYLOCK` | `(d)` | `800644C8` | - | 1 | `Door_SetLocked(d, 1)`: lock door d. | M |
| 28 | `KEYUNLOCK` | `(d)` | `80064530` | - | 0 | `Door_SetLocked(d, 0)`: unlock door d. | M |
| 29 | `LIGHT` | `(n)` | `800645A0` | - | 0 | Store n in `CharLight_OwnSpotEnabled`. | L |
| 30 | `WARP` | `(n)` | `80064768` | - | 67 | Set `Scene_Current = 0`, `MainGame_NextMode = n` (a map change request; used after `SETLUIGI`/`WIPEKIND`). | M |
| 31 | `POS` | `(x)(y)(z)` | - | `80063318` | 27 | Set the actor's position (`Character_SetPos`). | H |
| 32 | `EVENTWAIT` | `(f)` | `800648C8` | - | 28 | Set flag f, then wait until game code clears it (state 6). | H |
| 33 | `ANYKEY` | | `8006496C` | - | 717 | Wait for A/B (state 3). | H |
| 34 | `CHOICE` | `"l"(m)...` | `80064978` | - | 38 | Choice menu, jump to the chosen label (state 7). | H |
| 35 | `GCAMERA` | `"file"` | `80064158` | - | 58 | Start a camera file (`EvtCamera_StartG` (`800244EC`); the variant used by most scripts). | M |
| 36 | `CAMERAEND` | | `800649DC` | - | 86 | End the event camera (`EvtCamera_End` (`8002456C`)). | M |
| 37 | `COLON` | | - | `80063274` | 10 | Clear actor flag `0x80` (collision on). | M |
| 38 | `COLOFF` | | - | `80063284` | 18 | Set actor flag `0x80` (collision off). | M |
| 39 | `ALPHA` | `(a)` | - | `80063294` | 49 | Set the actor's target alpha (`+0xE7`). | M |
| 40 | `SHADOWON` | | - | `800632B8` | 96 | Clear actor flag `0x800`: shadows fall on the actor again. | M |
| 41 | `SHADOWOFF` | | - | `800632C8` | 93 | Set actor flag `0x800`: `Character_DrawAll` draws the actor without the light depth map, so no shadows fall on it. Its own shadow stays (seen in an emulator). | M |
| 42 | `PATHLIGHT` | `"file"` | `80064680` | - | 0 | Start a light file (`EvtPathLight_Start` (`800F3D38`)). | M |
| 43 | `GPATHLIGHT` | `"file"` | `800646F0` | - | 22 | Start a light file (`EvtPathLight_StartG` (`800F3E60`)). | M |
| 44 | `RAMDOMJMP` | `"l"...` | `800649E4` | - | 282 | Random jump (spelled so in the table). | H |
| 45 | `BODYON` | | - | `800632F8` | 0 | Clear actor flag `0x4000`. | M |
| 46 | `BODYOFF` | | - | `80063308` | 1 | Set actor flag `0x4000`. | M |
| 47 | `CLEARCOUNT` | | `80064A70` | - | 18 | Counter 0 = 0. | H |
| 48 | `COUNTUP` | | `80064A7C` | - | 11 | Counter 0 += 1. | H |
| 49 | `COUNTJMP` | `"l"...` | `80064A8C` | - | 11 | Jump by counter 0. | H |
| 50 | `FRAMESTART` | | `80064BA8` | - | 204 | Run following commands in this frame. | H |
| 51 | `FRAMEEND` | | `80064BB4` | - | 204 | End of the block. | H |
| 52 | `SETCLEANER` | `"a""b"` | - | `800634B4` | 2 | Give the actor (the Professor in event 1, Luigi in event 2) a vacuum made of actors a and b (`KtOyadama_SetCleaner`). | L |
| 53 | `BEAM` | | - | `800635B4` | 1 | Start the vacuum beam on the actor (`KtOyadama_StartBeam`). | L |
| 54 | `BEAMON` | | - | - | 0 | No handler. | H |
| 55 | `BEAMOFF` | | - | - | 0 | No handler. | H |
| 56 | `BEAMCUT` | | - | `800635CC` | 1 | Stop the vacuum beam (`KtOyadama_StopBeam`). | L |
| 57 | `PATHLIGHTEND` | | `80064760` | - | 0 | Stop the light file (`EvtPathLight_Stop` (`800F3D2C`)). | M |
| 58 | `REPLACE` | | `80064BC0` | - | 0 | Calls `Mission_ExecReplaceCommand`. | L |
| 59 | `EFFECT` | `"obj""cmd"` | `80064BC8` | - | 88 | Send command string cmd to object obj (`Character_SendCommand`). | M |
| 60 | `TITLE` | | `800648A4` | - | 0 | `SceneMainGame_EndRequest = 1`. | L |
| 61 | `FULLSCREEN` | | `80064C9C` | - | 41 | `GameHud_SetFullScreen` (letterbox off/on pair with 62). | L |
| 62 | `NORMALSCREEN` | | `80064CA4` | - | 48 | `GameHud_SetNormalScreen`. | L |
| 63 | `MASKON` | | - | `800632D8` | 7 | Clear actor flag `0x400`: the actor casts a shadow again. | M |
| 64 | `MASKOFF` | | - | `800632E8` | 10 | Set actor flag `0x400`: `Character_DrawSilhouetteAll` skips the actor, so it casts no shadow (seen in an emulator). | M |
| 65 | `WEAPON` | | `80064CAC` | - | 6 | Player message `0x1F`. | M |
| 66 | `NOWEAPON` | | `80064CC0` | - | 2 | Player message `0x20`. | M |
| 67 | `LUIGELTON` | | `80064CFC` | - | 2 | Player message `0x19`. | L |
| 68 | `LUIGELTOFF` | | `80064D10` | - | 0 | Player message `0x1A`. | L |
| 69 | `GHOSTTOTAL` | `(n)"ge""lt"` | `80064D24` | - | 24 | Jump on a player-data count. | H |
| 70 | `PDEMO` | `"name"` | `80064EC0` | - | 16 | `Demo_PlayByName(name, 0)`. | L |
| 71 | `OPENING` | | `800648BC` | - | 4 | `SceneMainGame_EndRequest = 4`. | L |
| 72 | `CAMTARGET` | `"actor"(dy)` | `80064F30` | - | 35 | Point the camera at the actor's position raised by dy (`EvtCamera_SetTarget`, mode 0). | M |
| 73 | `GHOSTRESET` | | `80065218` | - | 30 | Player message `0x14`. | L |
| 74 | `GENON` | `"obj"` | `8006522C` | - | 59 | `EFFECT"obj""start"`. | M |
| 75 | `GENOFF` | `"obj"` | `8006529C` | - | 32 | `EFFECT"obj""stop"`. | M |
| 76 | `PLIGHT` | `(n)` | `80064608` | - | 13 | n != 0: `Room_SetCurrentRoomLightOn`, else `Room_SetCurrentRoomLightOff`. | L |
| 77 | `HLIGHTON` | | `80064CD4` | - | 35 | Player message `0x1D`. | L |
| 78 | `HLIGHTOFF` | | `80064CE8` | - | 67 | Player message `0x1E`. | L |
| 79 | `ALLSTOP` | | `80065308` | - | 24 | Set actor flag `0x40` on every actor (`Character_StopAll`). | M |
| 80 | `ALLSTART` | | `80065310` | - | 76 | Clear it on every actor (`Character_StartAll`). | M |
| 81 | `TIMESTOP` | | `80065328` | - | 11 | `PlayTime_Running = 0`: stops the play-time counter (`PlayTime_Update`). | M |
| 82 | `TIMEACTIVE` | | `80065334` | - | 30 | `PlayTime_Running = 1`. | M |
| 83 | `ACTIVE` | | - | `80063258` | 63 | Clear actor flag `0x40` on one actor and re-init it (`Mission_FindThoughtByCharacter`, `EnThought_StartAttachedEffects`). | M |
| 84 | `COUNTJMP2` | `(c)"l"...` | `80064B24` | - | 39 | Jump by counter c. | H |
| 85 | `DISPOFF` | | - | `800631F8` | 52 | Set actor flags `0xC000` (hide). | M |
| 86 | `DISPON` | | - | `80063208` | 53 | Clear actor flags `0xC000`. | M |
| 87 | `ACCOUNT` | | `80065340` | - | 2 | `EvtAccount_Start`. | L |
| 88 | `SETLUIGI` | `(n)` | `80065348` | - | 4 | `StartPoint_Pending = n`, read once by `StartPoint_Take` (caller `EnManager_InitPlayerStartPoints`); used before `WARP`. | L |
| 89 | `ALLNOCONTROL` | | `80065318` | - | 7 | Set actor flag `0x10` on every actor and reset actions. | M |
| 90 | `ALLCONTROL` | | `80065320` | - | 7 | Clear actor flag `0x10` on every actor. | M |
| 91 | `WARPMOVE` | `(n)` | `800647D4` | - | 18 | Look up position n (`Mission_GetLuigiAppearPoint`), move Luigi there, then state 8. | M |
| 92 | `KILL` | | - | `80063660` | 12 | Remove the actor (`Character_Remove`). | M |
| 93 | `THUNDERN` | `(x)(y)(z)` | `800653B0` | - | 5 | Lightning at a position (`Thunder_Strike`). | L |
| 94 | `MENUON` | | `8006577C` | - | 154 | `MainGame_MenuActive = 0`. | M |
| 95 | `MENUOFF` | | `80065770` | - | 121 | `MainGame_MenuActive = 1` (event teardown clears it). | M |
| 96 | `WIPEKIND` | `(n)` | `80065788` | - | 42 | Screen wipe type (`Wipe_SetKind`). | M |
| 97 | `CAMENDFAST` | | `80065858` | - | 14 | End the event camera immediately (`EvtCamera_EndFast`). | M |
| 98 | `LLIGHTON` | | `80065860` | - | 12 | Player message `0x1C`. | L |
| 99 | `LLIGHTOFF` | | `80065874` | - | 11 | Player message `0x1B`. | L |
| 100 | `SAVE` | | `80065888` | - | 10 | `MainGame_SubMode = 5`, `MainGame_SaveScreenKind = 0`. | L |
| 101 | `NECKOFF` | | `800658B0` | - | 25 | Player message `0x36`. | L |
| 102 | `NECKON` | | `800658C4` | - | 68 | Player message `0x37`. | L |
| 103 | `CAMTARGET2` | `"actor"(dy)` | `800650A4` | - | 16 | As `CAMTARGET`, mode 1. | M |
| 104 | `CHECKTELESA` | `(t0)...(t4)` | `800658D8` | - | 8 | Set counter 0 from thresholds (above). | H |
| 105 | `ENDING` | | `800648B0` | - | 1 | `SceneMainGame_EndRequest = 5`. | L |
| 106 | `WIPETIME` | `(n)` | `800657F0` | - | 33 | Screen wipe time (`Wipe_SetTime`). | M |
| 107 | `GALLERY` | | `8006596C` | - | 1 | `MainGame_SubMode = 6`, `fn_8002BF74`, `UpModel_Load` (`8018712C`). | L |
| 108 | `CONTEXP` | | `80065980` | - | 4 | `MainGame_SubMode = 7`, `ControllerScreen_Create` (`80051774`). | L |
| 109 | `LUIGISTOP2` | | `80063F8C` | - | 79 | Player message 4, reset Luigi's action. | M |
| 110 | `LUIGIFREE2` | | `80063FE4` | - | 149 | Player message 5. | M |
| 111 | `OVERLAP` | | `80065990` | - | 1 | `Event06_AnimTrigger = 1`. | L |
| 112 | `CAMMODEON` | `(n)` | `8006599C` | - | 1 | `PlayerCam_SetSpecialMode(n)`. | L |
| 113 | `CAMMODEOFF` | `(n)` | `80065A04` | - | 1 | `PlayerCam_ClearSpecialMode(n)`. | L |
| 114 | `ENDLESS` | | `80065A6C` | - | 2 | Stop forever (state 10). | H |
| 115 | `CAMSHAKE` | | `80065A78` | - | 25 | `Camera_Shake` on the camera with a constant. | M |
| 116 | `FORCEMOVE` | `(x)(y)(z)(n)` | `80065A8C` | - | 8 | Player message `0x0B` with a target position and n. | M |
| 117 | `TURNOFF` | | `80065C74` | - | 1 | `GameFlag_SetPowerOutage(1)`. | L |
| 118 | `TURNON` | | `80065C80` | - | 2 | `GameFlag_SetPowerOutage(0)`. | L |
| 119 | `HSAVE` | | `8006589C` | - | 2 | `MainGame_SubMode = 5`, `MainGame_SaveScreenKind = 1`. | L |
| 120 | `TIMERSTOP` | `(n)` | `80065C8C` | - | 2 | Player message 6 with n. | L |
| 121 | `THUNDERN2` | `(x)(y)(z)(n)` | `80065558` | - | 3 | As `THUNDERN` with a fourth value, then `Light_StartThunderInRoom`. | L |
| 122 | `ALPHAF` | `(a)` | - | `800632A4` | 3 | Set the actor's alpha now and as target (`+0xE3`, `+0xE7`). | M |
| 123 | `MANLIGHT` | | `80065D0C` | | 2 | `OyadamaCleaner_ChangeSecondCharType(..., 7)`. | L |
| 124 | `GAMEBOYOFF` | | `80065D20` | | 2 | Player message `0x3F`. | L |
| 125 | `GAMEBOYON` | | `80065D34` | | 1 | Player message `0x40`. | L |
| 126 | `CANCEL` | | `80065D48` | | 8 | Set `+0x24`. At teardown (`Event_Finish`, `Event_ForceEnd`, via `EvtScr_IsCancelled`), Luigi's actor flags `0xC00` (`MASKOFF`/`SHADOWOFF`) are cleared only if it is **not** set. A note beside it in event64 says it skips the shadow reset when the event is released. | H |
| 127 | `LUIGISTOP3` | | `80063FC0` | | 21 | Player message 4 and reset action, without `LUIGISTOP2`'s `Character_SetAction`. | M |
| 128 | `URALUIGI` | | `80065D54` | | 2 | `MainGame_HiddenMansionFlag = 1` (*ura*, the hidden mansion). | M |
| 129 | `OMOTELUIGI` | | `80065D60` | | 2 | `MainGame_HiddenMansionFlag = 0` (*omote*, the normal mansion). | M |
| 130 | `END` | | `80065D6C` | | 362 | Close windows (`MsgWindow_CloseAll`) and end (state 9). | H |

Teardown also clears flag 94 (`0x5E`) and `MainGame_MenuActive` (the `MENUOFF`
state), and ends the camera and light files.

### Tags the interpreter knows that no script uses

`SAY`, `HPMAX`, `CAMERAWAIT`, `KEYUNLOCK`, `LIGHT`, `PATHLIGHT`, `BODYON`,
`BEAMON`, `BEAMOFF`, `PATHLIGHTEND`, `REPLACE`, `TITLE`, `LUIGELTOFF` (13).
`BEAMON` and `BEAMOFF` have no handler in either position. The top-level
form of `HP` is also unused (the disc uses only `<ACTOR>"x"<HP>(n)`).

### Tags in scripts that the interpreter does not know

| Tag | Uses | Effect |
|---|---|---|
| `LISTEND` | 38 | Ends every `CHOICE` list. Works only because `CHOICE` stops at any `<`; the tag itself is ignored. |
| `RANDUMJMP` | 2 | Misspelling of `RAMDOMJMP` in event49 (lines 20 and 24). It would be ignored and fall through, but both uses are after the script's first `END`, so they are never reached. |

No script uses a tag in a position where it is a no-op (for example `<ACT>`
without `ACTOR`, or `<ACTOR>"x"<WAIT>`).

## Checker results on the disc

`event_script.py check` over the 99 scripts finds no malformed arguments.
Besides the 40 unknown-tag lines above it reports:

- event03 `COUNTJMP"0""1""2"` has no `CASE"1"`. Counter 0 is raised by two
  `COUNTUP`s per correct answer, so it is 0 or 2 there and the missing label
  is never needed.
- event77 `COUNTJMP2(0)` lists labels `"0"`-`"135"`, but there is no
  `CASE"135"`. Game code sets that counter.
- event37 ends with a developer note that contains tags after the last `END`;
  event67 ends with a `CASE` whose note says execution should never get
  there. Neither is reached.
- event53 has `SPEAK(140)`-`SPEAK(143)` for Boo type 35, but its message
  file has only 140 messages (0-139). Selecting it would read past the file.

The label-slot array at `+0x448` holds 8 labels before it runs into the
choice-text slots; `RAMDOMJMP` writes without a bound and two disc uses
have 10 and 15 labels. That overwrites only the choice-text slots (16 labels
would reach `+0x648`).

## Open questions

- The state 2 value is set only by `SPEAK`; who reads it (`MsgWindow_Run` (`8004225C`),
  `MsgWindow_Render` (`800433B4`) via `EvtScr_GetState`) and why was not traced.
- Many player messages (`0x19`-`0x40`) and the scene-request variables
  (`SceneMainGame_EndRequest`, `MainGame_SubMode`) are named only by their tags.
- The values compared by `GHOSTTOTAL` (`+0x6C0`) and `CHECKTELESA` (`+0x74`)
  are fields of the object returned by `Player_GetDataByIndex(0)`; which counts they
  are was inferred from tag names and comments, not traced.
- The difference between `CAMERA` and `GCAMERA`, and between `PATHLIGHT` and
  `GPATHLIGHT`, is only the function called.
