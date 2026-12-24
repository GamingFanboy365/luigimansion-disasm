# Mario's lost things and Madame Clairvoya

Mario dropped five things in the mansion. Madame Clairvoya, the fortune-teller, can
read them, and she lets Luigi catch her only after she has read all five.

## Where they are

| Thing | Internal name | Room | How it appears |
|---|---|---|---|
| Hat | `mcap` | Laundry Room | search the washing machine (`sen`) |
| Letter | `mletter` | Courtyard | search the bird house (`a_bird_1`) |
| Glove | `mglove` | Projection Room | in the chest |
| Shoe | `mshoes` | The Twins' Room | in the chest |
| Star | `mstar` | Observatory | on the floating platform |

They can be found in any order. They never vanish from the floor: unlike coins and
hearts, they have no time limit.

### Reaching the star

The star lies on its platform from the start, but the Observatory is a closed room at
first.

1. **Use the telescope** with A. A short scene shows the moon. After it, part of the wall
   is gone and a small ledge with a railing leads outside. Shooting stars now fall past
   it, one at a time.
2. **Catch a star with the vacuum.** It hangs at the nozzle for as long as the vacuum
   runs, and Luigi can turn with it.
3. **Let go to fire it at the moon.** The star flies straight ahead for two seconds and
   about 1,500 units. It hits if it then looks to be in front of the moon: between
   the moon's left and right edge *as seen on the screen*. Height does not matter. The
   gap is narrow, about 53 of the 640 pixels across.
4. **Walk to the platform.** The moon bursts, the room's light comes on, and a scene
   shows a winding path at the end of the ledge. Invisible walls keep Luigi on it.
   Touching the star picks it up.

A miss costs nothing. The next shooting star comes a moment later.

## Calling her

Madame Clairvoya is invisible at first. To make her appear, keep the flashlight on the
crystal ball on her table for two seconds without a break. After that the light is no longer
needed, and she shows herself three seconds later. Then talk to her with A.

Without any of Mario's things, she only explains what she does. Luigi can ask who she
is or ask for a fortune, but she feels nothing.

## The readings

She reads **one thing per visit**. If Luigi carries several, talk to her again for
each. She always takes them in this order: glove, shoe, letter, star, hat.

For each thing she first says what it is. The fortune after that does **not** depend on
the thing. It depends only on how many she has read so far:

| Reading | What she sees |
|---|---|
| 1st | Mario is alive, in a way, but she cannot see where |
| 2nd | He is trapped in a painting above a strange altar |
| 3rd | He warns Luigi about King Boo, who caught him |
| 4th | Boos grow stronger in numbers, but fear the vacuum |
| 5th | Bowser is somewhere in the mansion, and she cannot explain it |

The first reading also has a few extra lines in which she works out that Mario is
Luigi's brother. Only the letter has text of its own: Mario tells Luigi to look out for
Boos.

## Catching her

- **Before the fifth reading** the vacuum does nothing to her.
- **After the fifth reading** her power is used up and she asks to be sent back to her
  painting. The battle music starts and she can be caught at once. Like the other
  [portrait ghosts](Portrait-Ghosts.md), she has 100 HP.
- **She doesn't fight back.** Her touch costs nothing, she doesn't drag Luigi around, and nearly any direction of the stick
  is [good enough](Vacuum-and-Damage.md#pulling-the-right-way).
- **If she breaks free,** she is back at her table about 3 seconds later. Her heart shows at once, and she keeps the HP
  she has left. In our test she got away with 33 HP and was caught on the second pull, after 48 seconds in all.
- Luigi does not have to do it right away. If he comes back later, lighting the crystal
  ball makes her appear ready to be caught, without another talk.
- The chest in her room holds [key 56](Keys-and-Doors.md), for the Safari Room.

**Saving:** a [save file](Toad-and-Saving.md) keeps which things Luigi has found, which
ones she has read, and whether she is finished. It does not keep that she was visible,
so light the crystal ball again after loading.

## An older version of her lines

Her script still holds Japanese notes from an earlier draft. The game never shows them.
Three differ from the final text:

| | Draft | Final |
|---|---|---|
| Letter | "You mustn't come! Luigi!" | watch out for Boos |
| 4th reading | "Don't let your guard down around the Professor" | the power of the Boos |
| 5th reading | Bowser is behind it all | she sees Bowser and cannot explain it |

Other scenes changed even more: see [the first drafts](The-First-Drafts.md).

## Japan and USA

The places and the order are the same, and so are the Observatory's walls and the path of
the shooting stars. The script of the telescope and path scenes differs a little in
timing and music: only the USA version starts its own track (53) when the path appears.
The fortunes say the same things in both
versions, but the USA text adds jokes. In Japan her name is ミエール (Miēru), which
sounds like the word for "can be seen".

**Where this comes from:** the scripts and messages of the events 18 to 21, 36, 37, 41
and 68; the tables `eventinfo`, `characterinfo`, `treasuretable`, `itemappeartable` and
`furnitureinfo` in `Map/map2.szp`; `Furniture_UpdateSetFlag58WhenLitByHandLight`
(`0x8003467C`, the crystal ball: more than 60 frames of light, then on
to 150 frames in all, at 30 frames per second),
`EnMarioItem_IsPermanent` (`0x800D0BE4`), `khEnStar_ExecLaunched` (`0x80181914`),
`khGenStar_ExecSenkoSequence` (`0x80182900`), `GameFlag_SetFlag31AndMapCol`
(`0x800377C4`) and `GameFlag_SetFlag32AndMapCol`.

**What was tested** (USA version, in an emulator; Luigi was given the things directly
and did not search for them):

- She appears when the light is on the crystal ball. She does not when the light is off,
  or when Luigi stands to the side with the light off the ball.
- We watched the ball's own counter: it goes up by one per frame, and she was called at 150.
- With all five things, she read one per visit in the order above.
- The vacuum did nothing after four readings. After the fifth it caught her and took
  her from 100 HP to 0.
- In another test we skipped the readings and made her ready to be caught. She broke free once, came back and was caught.
  Luigi lost no HP.
- The Observatory works as described, in one go from the telescope to picking up the
  star. Luigi was placed in the room with the vacuum; everything after that was done with
  the sticks and buttons.
- We measured 23 shots from the ledge. The two that ended between the moon's edges
  hit, and the 21 that ended outside them missed, one of them by a single pixel.
- Without the telescope, no stars fall and Luigi cannot leave the room.

The saving part and the rest are read from code and data.
