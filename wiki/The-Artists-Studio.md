# The Artist's Studio

Vincent Van Gore paints ghosts, and in his studio they come alive. It is the longest fight against ordinary ghosts in
the mansion: 21 of them in one room, and then the painter himself.

## The fight

It starts when Luigi talks to Vincent. After a few words the doors lock, and the paintings wake up one after
another. The next group comes when the last ghost of the group before is gone.

| Group | Three of | HP each | Attack |
|---|---|---|---|
| 1 | Gold Ghost | 10 | punch, 10 |
| 2 | Purple Puncher | 20 | uppercut, 10 |
| 3 | Blue Twirler | 30 | shockwave, 10 |
| 4 | Grabbing Ghost | 20 | holds on, 1 every 10 frames |
| 5 | Ghost Guy | 20 | spear, 10 |
| 6 | Garbage Can Ghost | 40 | banana peels, 5 |
| 7 | Purple Bomber | 0 | small bomb, 5 |

That makes 420 HP to drain before Vincent has lost any of his 100. How each attack works is
explained in [How ghosts attack](How-Ghosts-Attack.md).

## Vincent himself

With all seven groups gone he mourns his creations in a short speech. Right after it his heart shows, for about 20
seconds, and it keeps coming back if he gets away. Stun him with the light, then use the vacuum. Nobody is left to help him.

Afterwards the light comes on and the doors open. One painting [bursts](What-Falls-and-Breaks.md#the-paintings-in-the-artists-studio) and leaves the key to the
[Secret Altar's corridor](Keys-and-Doors.md).

## Tips from the code

- **Ghost Guys:** pull off the mask with the vacuum first. The light does nothing before that.
- **Garbage Can Ghosts:** a peel stays on the floor for 10 seconds, and slipping on one costs 5 HP. Move to a clean
  part of the room before you start to pull.
- **Purple Bombers:** they hang 450 units above the floor, so tilt the light up steeply. They have no HP, so
  they are caught the moment the vacuum has a hold.
- **Grabbing Ghosts:** five quick flicks of a stick shake one off.

## What was tested

The whole fight, in an emulator with the USA version. Our program moved Luigi around the room and kept his health up;
the masks, light and vacuum were the game's own, and no group was skipped.

- All 21 painted ghosts were caught, group after group in the order above.
- Vincent gave his speech, showed his heart and was caught in three pulls: 100, 61, 9 and 0 HP.
- It took our clumsy program about 20 minutes of game time. One Blue Twirler and one Garbage Can Ghost
  got away again and again.

We did not follow this run past the moment he was caught. The light, the doors and the painting are
described from [other tests](Lighting-Rooms.md) and the code.

**Where this comes from:** events 38 (the opening) and 82 (his last speech); flags 177 to 183, one for each
painting, 122 for the doors and 187 for the end of the last group; `enemyinfo` in `Map/map2.szp`; `mLife`
in each ghost's parameter file; `KtEnGaka_OnExecNormal` (`0x8009D4A8`) and `KtEnGaka_OnEnterSt104` (`0x8009D65C`).
