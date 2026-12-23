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
| While the vacuum holds a ghost | `*---/`, over and over: a tick six times a second, for up to two minutes |
| Each time the ghost starts to lose HP | a stronger jolt, [depending on the ghost](#you-can-feel-how-strong-a-ghost-is) |
| The doors of a room lock or open again, a door's barrier breaks | `*****-*-*-*----` |
| Something shakes the camera | `**-/`, over and over |

So a hit for 10 HP feels the same as one for 40. The size of a thing in the vacuum comes from the game's table of objects.

## You can feel how strong a ghost is

Each ghost has a number for how hard it pulls. The game picks the jolt by that number, not by how well Luigi pulls.

| Jolt | Pull | Portrait ghosts | Others |
|---|---|---|---|
| `**-*----` | below 0.4 | Neville, Lydia, the Floating Whirlindas, Shivers, Madame Clairvoya, Sue Pea, Vincent, Uncle Grimmly | Gold Ghosts, Temper Terrors, Mr. Bones |
| `***----` | 0.4 to below 0.8 | Mr. Luggs, Spooky, Biff Atlas, Melody, Slim Bankshot, Nana, Henry and Orville, the Clockwork Soldiers, Jarvis, Sir Weston | Purple Punchers, Flashes, Grabbing Ghosts, Garbage Can Ghosts |
| `****----` | 0.8 and more | Chauncey, Miss Petunia, Bogmire | blue ghosts, Blue Twirlers, Blue Blazes |

Neville pulls least of all portrait ghosts that pull at all (0.1), Chauncey and Miss Petunia most (1.0). A jolt comes whenever the HP begin
to fall again after a break, so in a clean pull there are few of them.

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
- Luigi caught Lydia and Spooky with the vacuum while the motor was recorded in every frame. While he held them it ran in one frame of
  five. With Lydia (0.2) the jolts were `**-*`, with Spooky (0.7) `***-`. Both ended with the long pattern for a large thing,
  about a second after their HP had reached 0.
- The jolts of the other ghosts are taken from their settings. Chests, walls, the elements and locking doors are read from the code only.

The routines that choose and play the patterns are the same in the Japanese version. [Bowser's bombs](Release-Versions.md#smaller-changes)
rumble in the USA version only.

**Where this comes from:** `Rumble_PatternTable` (`0x803520BC`), `Rumble_PlayPattern` (`0x80086730`), `Rumble_UpdateIntensity`
(`0x80086E18`), `Player_SetHp`, `Player_HandleMessage`, `Player_UpdateVacLinks` (`0x800B41E0`), `Player_UpdateFootSounds`, `Door_BeginLockdown`,
`CamCtrl_UpdateCurrent`. The pull is `mHikiPower` in each ghost's `.prm` file.
