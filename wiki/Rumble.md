# Rumble

When the controller shakes, and how strongly. A GameCube controller's motor can only be on or off. The game makes weak and strong shaking
out of that by switching it on and off many times a second.

## Fixed patterns

The game has 20 patterns, written as text in the program. `*` means motor on, `-` off, `/` brake, one character per frame.
There are 30 frames in a second.

| When | Pattern |
|---|---|
| Luigi loses 1 HP | `**----` |
| Luigi loses 2 to 9 HP | `***-*----` |
| Luigi loses 10 HP or more | `****-*----` |
| A small thing goes into the vacuum | `**/` |
| A medium one | `***/-*/*/` |
| A large one | `*****/---**/*/` |
| Luigi shoots fire, water or ice | `*****/` |
| Luigi walks into a chest | `***-------*-------*` |
| Luigi walks into a wall | `****/------***/` |
| While the vacuum holds a ghost | `*---`, over and over, for up to two minutes |
| Each time the ghost starts to lose HP | one of three stronger ones: `**-*----`, `***----` or `****----` |
| The doors of a room lock or open again, a door's barrier breaks | `*****-*-*-*----` |
| Something shakes the camera | `**-/`, over and over |

So a hit for 10 HP feels the same as one for 40. The size of a thing in the vacuum comes from the game's table of objects.

## Shaking that fades

For everything else the game asks for a strength and a time.

| When | Strength | Time |
|---|---|---|
| A coin goes into the vacuum | 30 % | a third of a second |
| A bill goes into the vacuum | 20 % | a third of a second |
| Luigi crashes head-on into a wall | 50 % | half a second, fading |
| Luigi falls on his backside | 90 % | a third of a second, fading |
| Luigi slides on his backside | 10 % | while it lasts |

A strength of 50 % means the motor runs in every second frame. **Money that Luigi walks into does not shake the controller at all.**
Only the vacuum makes coins and bills felt.

Up to four patterns and four fading shakes can run at once. The strongest one wins; they are not added up.

## Switching it off

The vibration setting in the [options](The-Title-Screen.md#options) cuts the motor off at the very end. The game goes on computing the
patterns.

## What was tested

In an emulator, with the USA version. Our program read in every frame whether the game had the motor switched on.

- Damage of 1, 5, 9, 10 and 20 HP gave exactly the patterns in the table; 5 and 9 felt the same, and so did 10 and 20.
- Strengths of 100, 50 and 20 % switched the motor on in every frame, in every second one and in about every fifth.
- Luigi walked into a coin, a bill and a ruby and got all three without any shaking. A bill taken with the vacuum did shake it.
- Chests, walls, the elements, ghosts in the vacuum and locking doors are read from the code only.

The routines that choose and play the patterns are the same in the Japanese version. [Bowser's bombs](Release-Versions.md#smaller-changes)
rumble in the USA version only.

**Where this comes from:** `Rumble_PatternTable` (`0x803520BC`), `Rumble_PlayPattern` (`0x80086730`), `Rumble_UpdateIntensity`
(`0x80086E18`), `Player_SetHp`, `Player_HandleMessage`, `Player_UpdateVacLinks`, `Player_UpdateFootSounds`, `Door_BeginLockdown`,
`CamCtrl_UpdateCurrent`.
