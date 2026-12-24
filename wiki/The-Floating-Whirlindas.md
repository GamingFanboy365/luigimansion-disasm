# The Floating Whirlindas

The dancing couple in the Ball Room looks simple: they dance, they pause, and the heart shows. But there is a trick to it that is easy to miss. **Luigi has to stand on one of
the two turning pieces of floor.** Anywhere else, he never gets to see them.

## Getting them to dance

They come once Luigi has caught the six [Dancing Ghost Guys](Ordinary-Ghosts.md#light-first-then-the-vacuum) in the room. When they appear, the
[two round pieces of floor](Things-That-Spin-and-Swing.md#the-ballroom-floor) start to turn.

## The turning floor decides

We watched them for three to four minutes each time, once with Luigi on the turning floor and once with him between the two pieces:

| Luigi stands | You see them | Pauses | Heart |
|---|---|---|---|
| on the turning floor | while he has his back to them, and in every pause | 8 | 7 times, the test ended in the eighth |
| beside it | never | 8 | never |

They dance the same way in both cases. Beside the floor they are simply invisible, and even their pause goes by without a heart.

**What counts is the moment when the pause begins:**

| | Pauses | Heart |
|---|---|---|
| Luigi steps onto the floor just after the pause has begun | 10 | never |
| Luigi stands on the floor, and leaves it 1.5 seconds into the pause | 9 | every time |

So be on the floor in time. After that you may step off.

## The dance

1. **They float from point to point** around the room, and turn in circles as they go.
2. **They stop for a figure**, for about 5 seconds.
   One of the figures has [a damaged list of noises](A-Noise-for-Every-Movement.md#a-damaged-list).
3. **After one or two figures they pause.** The game rolls a die for it, so they never do more than two figures in a row.
4. **The pause lasts 200 frames (6.7 seconds)**, and the heart shows all the time.

In our tests, a pause came about every 14 to 35 seconds.

During the pause they are visible wherever Luigi looks. If the [flashlight](Flashlight.md) shines on them, the heart can stay longer: twice it showed for about 11
seconds instead of 6.7.

## Catching them

We caught them with a real vacuum. It took two hearts:

| Heart | HP before | HP after | Time on the vacuum |
|---|---|---|---|
| first | 100 | 41 | 9.4 seconds, then they got away |
| second | 41 | 0 | 8.3 seconds |

Both dancers vanished at the same moment.


- The vacuum may be up to [60 degrees](Vacuum-and-Damage.md#pulling-the-right-way) off.
- They pull very little, as [the rumble](Rumble.md) also shows.
- Only one of the two has to be caught. The partner is attached to the first dancer and only copies the movements.

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the room, took the six Ghost Guys away and moved Luigi on and off the floor. In the catching test it also
turned him toward the dancers when the heart showed; the light, the vacuum and the pulling were real.
That the six have to go first was tested earlier with real light and a real vacuum: see [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).

The die for the figures and the copied movements are read from the code.

**Where this comes from:** the classes `SaEnDancer` and `SaEnDancer2`, with `SaEnDancer_IsPlayerOffSpinZone`, `SaEnDancer_EnterChankama`,
`SaEnDancer_EnterChooseNextAction` and `SaEnDancer_ChankamaFrames` (`804D5F25`). The function names are ours. In the game's files they are `dancer` and `dancer2`.

See also: [several ghosts at once](Several-Ghosts-at-Once.md), [reading a ghost's heart](Reading-a-Ghosts-Heart.md).
