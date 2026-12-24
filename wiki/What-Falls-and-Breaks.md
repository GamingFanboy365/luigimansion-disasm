# What falls and what breaks

The mansion looks as if it could fall apart any minute. Hardly anything does. Of the 730 [pieces of furniture](The-Furniture-in-Numbers.md),
**one falls and eight burst**. Luigi can knock on all the rest as often as he likes: nothing drops from a shelf, and no vase ever breaks.

| What | Where | When |
|---|---|---|
| Chandelier | Foyer | sometimes, when Luigi walks under it |
| 7 paintings | The Artist's Studio | when their ghosts come out |
| 1 painting on an easel | The Artist's Studio | when Vincent is beaten |

Some things that are not furniture fall or break too: [icicles](Icicles.md), [jars](Jarviss-Jars.md),
[bowling balls](Bananas-and-Bowling-Balls.md) and [heaps of dust](Dust.md).

## The chandelier in the Foyer

### It rolls the dice

Every time Luigi walks under the chandelier, the game draws a number. **One time in three it comes loose.** If it stays up, it is safe until he
walks away and comes back:

- The draw happens when he gets within 200 units of its middle.
- The next draw needs him to go more than 300 units away first.

Standing still under it is therefore no risk. Walking to and fro is.

### Only in the first part of the game

| Part of the game | Does it fall? |
|---|---|
| before the [first scene in the Parlor](The-First-Key.md) | never |
| from then until [Chauncey](Chauncey.md) is beaten | one time in three |
| afterwards | never again |

It also waits while Luigi looks through the Game Boy Horror.

### What happens then

| After | What happens |
|---|---|
| 0 seconds | it comes loose. The camera shows it, and Luigi can't move |
| 1.7 seconds | it starts to spin and slide down |
| 2.9 seconds | Luigi can move again |
| 4.2 seconds | it lands. If he is still below, he loses **10 HP** |
| about 8 seconds | it is pulled up again |
| 11.7 seconds | it hangs in its place as if nothing had happened |

**There is time to run.** From the moment Luigi can move, he has more than a second. He got away even when he waited almost another second before he started.

**While it lies there, it is a wall.** It stops Luigi about 280 units from its middle, but touching it does not hurt.

### The vacuum has nothing to do with it

The chandelier is built like the [lamps that swing](Things-That-Spin-and-Swing.md), and it even holds money. But it hangs too high. The vacuum reaches 480 units,
and neither from the floor nor from the nearest places upstairs did it move at all. When our program lifted Luigi right up to it, it swung and
lost its money, but it did not fall.

So we know of no way to get that money.

## The paintings in the Artist's Studio

Each of the seven paintings on the wall holds [three ghosts](The-Artists-Studio.md). The first one bursts when the fight begins, and each of the others when the ghosts
of the one before are gone.

| After | What happens |
|---|---|
| 0 seconds | a cloud covers the painting. Luigi can't move |
| 3.4 seconds | the picture is gone, and Luigi is free |

The camera turns to every painting except the first.

The eighth stands on the other side of the room. It takes a second longer, and [key 72](Keys-and-Doors.md) falls out.

## An idea that was dropped

The rooms are full of [invisible watchers](What-Exists-When.md). Each waits for something and then does one thing, such as switching on the light or locking the doors. One of the things
they could do is called **"fall chandelier"**. No watcher in the game uses it, and there is nothing behind it: the code is empty. It seems that the chandelier was
once going to fall on command.

## What was tested

In an emulator, with the USA version.

- **The odds:** our program put Luigi under the chandelier again and again, in three games. It came loose 165 times out of 494 draws, exactly the third
  that the code asks for. The Japanese version has the same number.
- **The parts of the game:** 100 visits after Chauncey and 96 before the first scene, and no draw at all. We changed the game's own notes for this.
- **Falling:** he was hit whenever he stayed within 160 units of its middle. Three times he ran, and it missed him.
- **The vacuum:** five places on the upper floor, up to six angles each, and two on the ground floor.
- **The paintings:** two of the seven and the one with the key. We gave the signals ourselves.

Read from the code only: that it waits for the Game Boy Horror, and what the watchers can do.

**Where this comes from:** the `move` column of `furnitureinfo` in map 2 (kind 20 is row 101, kind 39 rows 690 to 697; rows counted from 0),
`Furniture_UpdateHangingSwingThenFall` (`0x800354D0`), `Furniture_UpdateFallHitPlayer` (`0x80035298`), `PlayerStatus_GetProgressStage` (`0x80073910`),
`Furniture_UpdateBurstOnFlag` (`0x80036EDC`), `Furniture_Burst` (`0x80036BF4`), `Furniture_BurstDropItem` (`0x80036DAC`), `EnDoActionSet_GetByType` (`0x800E0E88`) and
`EnFallChandelier_EnterState` (`0x800E0C28`); script flag 1, which `event01` sets, 177 to 183 and 55; `syan_1.anm`. The function names are ours, but the game itself
calls the watchers' action `EnFallChandelier`.

See also: [furniture that hits back](Furniture-That-Hits-Back.md), [the Foyer](The-Foyer.md).
