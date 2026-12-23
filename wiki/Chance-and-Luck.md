# Chance and luck

How the game rolls its dice, whether two games can have the same luck, and what is left to chance at all.

## One long list of numbers

The game has no real dice. It has a formula that turns one number into the next. The result looks like chance, but it is a fixed list:
who starts at the same number always gets the same numbers after it. The list only repeats after about 4.3 billion steps.

**The game always starts at the number 1.** It goes back to 1 each time it starts a new part of the program: the title
screen, the file screen, the mansion, a boss arena, the ending. The time of day plays no part, and the place in the list is not saved.

The first ten rolls from 0 to 99 after such a start are always these:

48, 67, 38, 65, 32, 47, 86, 21, 8, 35

What changes is **who gets which number**. All ghosts, items and scenes draw from the same list. If one ghost draws a number a moment earlier, every roll
after it goes to somebody else.

## Can two games have the same luck?

**In principle yes, in practice hardly.** Everything would have to happen on the same frame, and there are 30 of them in a second:
every step, every button, and every pause for loading.

- **The list runs by itself.** Even when Luigi stands still, the game takes 12 to 32 numbers from it on every frame. One second more or less moves the list on
  by several hundred.
- **Loading a save does not bring back the old luck.** The list starts at 1 again, but what you do next is never quite the same.
- **Waiting is not a trick.** You cannot see the list, and it never stops.

## What is left to chance

| What | Chance | More |
|---|---|---|
| A ghost with a percentage stands in a hallway | 33 %, in the blackout 50 % | [Hallways](Hallways.md) |
| A gold mouse comes out on its spot | 1 in 5 | [Mice, bats and flying things](Mice-Bats-and-Flying-Things.md) |
| What a piece of furniture drops | by its table | [Chests and furniture](Chests-and-Furniture.md) |
| What a caught ghost leaves | by its table | [What ghosts leave behind](What-Ghosts-Leave-Behind.md) |
| Where a Boo hides | by the furniture in the room | [How Boos hide](How-Boos-Hide.md) |
| A Boo's fake is a ball or a bomb | 50 % each | [How Boos hide](How-Boos-Hide.md) |
| A ghost gives up after 4 seconds without an attack | 1 in 100 on every frame | [How ghosts attack](How-Ghosts-Attack.md) |
| Uncle Grimmly jumps at Luigi's back | 1 in 4 after each movement | [Uncle Grimmly's scare](Uncle-Grimmlys-Scare.md) |
| Bowser breathes fire or breathes in | 50 % each | [Swallowed by Bowser](Swallowed-by-Bowser.md) |
| A broken pillar in Bowser's arena | 50 % heart, 25 % mushroom, 25 % nothing | [Boss fights](Boss-Fights.md) |
| Slim Bankshot's balls | any direction, 0 to 359 degrees | [Slim Bankshot's billiards](Slim-Bankshots-Billiards.md) |
| Melody's question | 1 of 2 | [Melody's quiz](Melodys-Quiz.md) |
| Lightning | 1 in 500 on every frame | [Lightning, breath and scares](Lightning-Breath-and-Scares.md) |

Some smaller rolls, not described elsewhere:

| What | Chance |
|---|---|
| Nana's knitting movement | 90 % the usual one, 10 % a second one. The second never comes twice in a row |
| A wandering ghost changes direction | 2 % on every frame |
| Which way some caught portrait ghosts swing to start with | left or right, 50 % each |
| What a bill looks like, if the number of bills cannot be divided by three | 1 of 3 kinds |

Scenes can roll too. Their [script language](Events.md) has a command that jumps to one of several places by chance. It is used 282 times.

**Not chance at all:** [the icicles](Icicles.md) and the [amount of money](Chests-and-Furniture.md) in a piece of furniture.

## Chances that are always zero

- **Biff Atlas** has a roll that would let him break off his chase. Its chance is 0.
- **Spooky** has a value called `sPercentHowl`. It is 0 too, so this roll never succeeds.

## Other lists

The game has separate lists for things that are mostly for show, so they do not shift the main one.

| For | Starts at |
|---|---|
| [smoke, sparks and dust](Smoke-Sparks-and-Dust.md), candle flames, the drifting of the elemental ghosts | 0 when the game is started. It is never set back |
| small differences in pitch and loudness of sounds | a fixed number, but it mixes in the console's clock |
| the picture in the mirrors | a fixed number |
| the memory card's lock | the console's clock |

So the only thing the game itself cannot foresee, apart from you, is in its sounds.

## What was tested

In an emulator we read the number while the game ran:

- **It starts at 1.** We followed the formula from 1, and after 12,624 steps it met the number the game had at that moment.
- **How fast it runs:** in five rooms, with Luigi standing still, the game took about 12 numbers per frame, in the Observatory 32.

The rest is read from the code. The chances on the linked pages have been tested as described there. That the list has 4.3 billion steps follows from its
formula. The ten rolls were calculated with it.

**Where this comes from:** `Rand_Next` (`0x80009638`) with the number `Rand_Seed` (`0x804CFF78`), `Rand_ResetSeed` (`0x8000962C`), which only
`Game_SceneLoop` (`0x8000B7F4`) calls, `Light_UpdateFrame` (`0x800168EC`), `KtEnObaasan_StartRandomAmimono` (`0x8009C1CC`), `EnRandomMove_ExecMove`,
`KtEnTsuriKihon_StartPattern`, `Bills_SpawnOneRandomKind` (`0x80151DD4`), `Effect_RandSeed` (`0x804D8DE0`), `AudioRand_Next` (`0x801A35E0`),
`Mirror_RandSeed` (`0x804D82C4`) and `DspCardUnlock_RandomKey` (`0x8019F0C0`). The function names are ours.

See also: [the clock](The-Clock.md), [events](Events.md).
