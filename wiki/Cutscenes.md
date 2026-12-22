# Cutscenes

Nothing you see between the playable parts is a film, apart from one real
[movie file](File-Formats.md) in the USA version. The game moves its normal
models and a camera, and there are two ways it does that.

## Events

Most cutscenes are [events](Events.md): a text script says who does what. For a
moving camera the script names a camera file. There are 43 of them, a little over
ten minutes of camera work in all. The longest are:

| Event | File | Length |
|---|---|---|
| 1 | `cam_tdm1` | 58.6 s |
| 2 | `kamera_yure` | 33.3 s |
| 52 | `edrp` | 33.3 s |
| 75 | `bkdemo` | 32.0 s |
| 64 | `demo2` | 31.7 s |

A camera file is a set of curves: where the camera is, what it looks at, how far
it leans to the side and how wide it sees. All of them are relative to the place
where the event happens, so the same movement can be used anywhere.

Some events bring their own moving lights, up to six at a time. A character that
walks through a scene has a third kind of file, which moves it along a path that
fits the steps of its animation.

## Scenes

The other kind is a small stage of its own with its own models, camera and up to
eight lights. The game has a table of 78 of them, and 62 have a name:

| Scenes | What they are |
|---|---|
| 56 door scenes | the close-up when you try a door: 14 kinds of door, 4 scenes each |
| `opening` | the opening, in seven cuts |
| `donyu` | two cuts, `thunderbolt` and `drbyebye` |
| `gb_call01`, `gb_endcall`, `gb_minigame1` | the Game Boy Horror calls and the training game |
| `gameboy` | the Game Boy Horror itself; no script plays it |

Which scene you see depends on the key. Without it, a short scene plays: the hand
rattles the door and it stays shut. With it, a longer one shows the key turning
and the door opening. Each comes in two mirrored versions.

16 more entries each show a single cut of these, and nothing in the game plays
them.

The scripts start scenes 16 times by name: `gb_call01` 11 times, `gb_minigame1` four
times and `gb_endcall` once. See [Game Boy Horror](Game-Boy-Horror.md) for the calls.

## Sounds that belong to a movement

Footsteps, squeaks and thumps are not in the scripts. Each animation can have a
list that says "at frame 12, play this sound at this volume". There are 785 such
lists with 2,621 sounds. A sound can be told to play only while the animation
runs forwards, or to stop when the character does something else. Some get
higher and louder when the animation runs faster.

The longest list belongs to a prop in the Clockwork Room: 90 sounds for
one animation.

## Frames and seconds

In play the game draws 30 pictures a second. The pause menu and the list and save
screens run at 60.

**Where this comes from:** the files themselves, `EvtCamera_EvalKeys`
(`0x80024168`), `Demo_Table` (`0x80373AA4`), `Demo_PlayDoorDemoByVariant`
(`0x8011496C`), `PlayerDoor_CheckLockAndStartOpen` (`0x80079E20`),
`Video_SetFrameInterval` (`0x80007E60`) and the functions that
call it.

**Details:** [format_scene.md](../docs/format_scene.md),
[format_bas.md](../docs/format_bas.md), [event_scripts.md](../docs/event_scripts.md).
