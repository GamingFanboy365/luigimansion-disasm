# Jarvis's jars

Jarvis lives in the jars of the Ceramics Studio. First he wants to play. Only if you win does he let you fight him.

## The game

You need [ice](Fire-Water-and-Ice.md). Jarvis looks out of a jar seven times, and every time you must freeze him.

- He uses **only four jars**, all on the same side of the room.
- He stays out for 2 seconds, but the pauses get shorter, from 6.7 seconds to 2. The [table of pauses](Catching-Portrait-Ghosts.md#jarvis) shows them all.
- **Six are not enough.** Then he counts your hits, and you are thrown out, into the Armory. The same happens if you say no.

You may try as often as you like. If he has asked you before, he greets you with fewer words. He forgets that when you leave the mansion.

## The fight

Once you have won, two things change:

- He now uses **eight jars**: the four from the game, and four more on the other side of the room. The next one is picked at random.
- The [poltergeist](The-Poltergeist.md) throws five other jars at Luigi, 5 HP for each hit.

He looks out about every 3.6 seconds, and each time his heart shows for only about **1 second**. That is all the time there is to get him with the vacuum. If the jar is on
the other side of the room, waiting for the next look is easier than running.

He has 100 HP. The stick may be only [30 degrees](Vacuum-and-Damage.md#pulling-the-right-way) off, which makes him one of the hardest ghosts to hold.

## He doesn't heal

If he breaks free, he goes back to his jars and keeps the HP he has left. That is even true after you have been outside:

- **Leaving the room ends the fight.** You have to win the game with the ice again.
- **His HP stay as low as they were.** In one test he had 3 HP left when the fight broke off. We won the game a second time, and he started the new fight with 3 HP.

So a fight you didn't finish was not for nothing. We don't know whether this still holds after saving and loading.

## What was tested

In an emulator, with the USA version, with his real event, real ice, the light and the vacuum. A small program of ours put Luigi in front of each jar in the game and kept him inside the room
in the fight.

| Test | What happened |
|---|---|
| 1 | won the game, caught him 45 seconds after the fight began, in two pulls: 100 to 9 HP, then 0 |
| 2 | brought him down to 3 HP, the fight broke off; game won again, caught |
| 3 and 4 | won the game, but he got away again and again until our time ran out |
| 5 | left the room on purpose at 72 HP: fight over, and he still had 72 |

In another round, only six looks were hit, and Luigi was out of the room. A few earlier tries are left out, because our program aimed at the wrong jar or let Luigi slip out of the room.

The rule for the shorter greeting, and what saying no does, are read from the event script.

**Where this comes from:** the script `event33`, the classes `AITubone` (the game) and `KtEnTubone` (the fight) with `KtEnTubone_OnExecSt104`, and the paths `tubone_55_1` and
`tubone_55_3` with the places of the jars. The function names are ours. [Tsubo](Japanese-Names.md) is Japanese for jar.

See also: [the other minigame](Training-Room.md), [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).
