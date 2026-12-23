# Luigi's voice

Press A where there is nothing to search and Luigi calls out. In the game's files this is simply `Call`. How he sounds depends on his
health.

## The call

| Luigi's HP | Recordings |
|---|---|
| 70 to 100 | 3 |
| 40 to 69 | 7 |
| below 40 | 3 |

- **The game picks one at random**, but never the same one twice in a row.
- **Only the group matters.** At 1 HP he uses the same three recordings as at 39 HP.
- **The recordings last** between 0.7 and 2.3 seconds. The 13 recordings are the same in Japan and in the USA.

## When he calls

A first tries everything else: a chest, then furniture, then [knocking on a wall](Rumble.md#knocking-with-a). Only if there is nothing
does he call.

- **He keeps moving.** The call only moves his upper body, so he can run or use the vacuum at the same time.
- **One call takes two seconds.** Pressing A again before it ends does nothing. Holding A gives one call.
- **Sometimes you see the call but hear nothing.** That happens when another of his own voice sounds is just playing, such as the one
  he makes when he starts to look around.
- **Not through the Game Boy Horror.** There A examines things.
- **Only in the mansion.** In the lab, the Training Room, the Gallery and the boss arenas he can still knock on walls, but he never
  calls.

## The humming stops for it

While the mansion music plays, Luigi's [humming](Music-and-Sound.md#the-mansion-music) falls silent whenever his voice is heard. After
a call it comes back about two and a half seconds after you pressed A.

## The rest of his voice

The call is one of 41 voice sounds listed in his movements and in the code. **28 of them sound different when he has less than 40
HP**, among them the one for opening a door and the one for shaking furniture. Only the call has three steps; the others have two. What they
are for is on [the sounds Luigi makes](Luigis-Sounds.md).

The game does not choose the recording itself. It sends Luigi's HP along with the sound, and the small program that plays all the sound
effects decides.

## Left over

`Call` also exists as a full action, which would make him stand still. The code for it is there, but nothing starts it: the game uses the
upper body movement instead.

## What was tested

In an emulator, with the USA version. Our program pressed A in an empty spot of the Foyer and read which recording the sound chip was
given. We did not judge the sounds by ear.

- 92 calls at 100, 70, 69, 40, 39 and 1 HP. Every one came from the group in the table, all 13 recordings were played, and none came
  twice in a row.
- Running, vacuuming, holding A, pressing it every 12 frames, and pressing it in the view through the Game Boy Horror.
- Pressed up to 8 frames after his looking-around sound, the call stayed silent. From 14 frames on it was heard.
- The humming, at 100, 60 and 20 HP.
- In the Training Room, the Gallery and on the roof, Luigi walked around and never called. In the Gallery he did knock on a wall. For the lab and the other boss arenas this is
  read from the code.
- The other voice sounds and the Japanese version were read from the files, not played.

**Where this comes from:** `Player_UpdateKnock` (`0x800B2F98`), `PlayerOverlayAnim_RequestLayerA` (`0x8007D748`), `ac_call.bas` (sound
`288E`), `JAAAnimation_StartSound` (`0x8018D334`) and `Sound_PlayPlayerSe` (`0x80189F78`), which send the HP, `Sound_SetPlayerHp`, and entry
142 of the third table in `LuigiSe.bms`.
