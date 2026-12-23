# The three telephones

Three telephones stand in a row in the Telephone Room. For most of the game they do nothing. During the
[blackout](Areas-and-Blackout.md#the-blackout) they ring, and what you say on the first one decides which one rings next.

## Who calls

| Call | Telephone | Caller | Rings when |
|---|---|---|---|
| 1 | middle | Toad | the power is out and Luigi has been at the left end of the hallway outside |
| 2 | left | Toad again | you said "It's Bowser!!" in call 1 |
| 3 | right | Professor E. Gadd | Toad has had his say, in call 1 or 2 |

**Call 1.** Toad asks who is there, and you can choose:

- **"It's Luigi."** Toad tells you about the big breaker switch in the basement.
- **"It's Bowser!!"** Toad screams "Eeeek!!" and hangs up. Then the left telephone rings.

**Call 2.** Toad asks once more. This time there is no choice: he recognizes Luigi and tells the same story. So the joke works only once.

**Call 3.** The Professor explains that Uncle Grimmly hides only in the darkest places, and that this may be your only chance to catch him. As
soon as he hangs up, the doors lock and [three ghosts](Blackout-Ghosts.md) attack.

## Nothing forces you to answer

None of the calls is needed to go on. If you leave the telephones alone, those three ghosts never come either.

The ringing has no time limit. It ends when Luigi answers, or for good when the power is back. In our test the first telephone still rang after
30 seconds with Luigi standing a few steps away.

## How they work

- Each telephone waits for its own script flag: 11, 191 or 192. When the flag is set, it plays its ringing movement `SOUND`.
- The conversation doesn't belong to the telephone. It starts from a spot on the floor in front of each one. **No button is needed:** as soon as
  Luigi stands there, he answers.
- The first two telephones share one script, `event93`. It looks at flag 191 to find out which of the two Luigi has picked up.
- The Professor's call sets flag 10, the same one as the lever in the Breaker Room. That flag switches off all the spots, so no call can come
  twice.

In the files, a telephone is called `iphone`. The game came out in 2001, so this has nothing to do with the one in your pocket. A second name
starts with `tel`: `tel1`, `tel2` and `tel3`. The Japanese word is 電話 (でんわ, *denwa*), and that is what the room is called.
[Uncle Grimmly has the same name](Japanese-Names.md), though he lives in another room.

## A leftover

A telephone can also set a flag by itself when Luigi stands close (160 units) and in front of it. It would then stop ringing. The map has a column for the number
of that flag, but it is 0 for all six telephones: the three of the normal mansion and the three of the blackout.

## What was tested

In an emulator, with the USA version, during a real blackout: both answers to call 1 and what each one leads to, call 2, call 3, the locked doors, the
three ghosts, a telephone left ringing, and the silence after the power is back. We put Luigi in the hallway and in front of the telephones. The rest is read from the scripts,
the tables and the code.

**Where this comes from:** `event92`, `event93`, `event94`, the tables `eventinfo` and `teidenobserverinfo` in `Map/map2.szp`,
`SaEnTelephone_ExecWaitFlagThenGotoSt3` (`8014FA64`), `SaEnTelephone_ExecSound` (`8014FB2C`) and `SaEnTelephone_TrySetArgFlag` (`8014FB70`).
