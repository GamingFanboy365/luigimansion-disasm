# Luigi's three faces

Luigi's fear is in his face. The game keeps three everyday faces for him, numbered by how bad things are, and each movement brings one of them along.

| Face | How it moves | Movements that use it |
|---|---|---|
| **0, calm** | slow: from one shape to another in one second | 41 |
| **1, afraid** | it trembles: four shapes in turn, a new one every 2 frames | 84 |
| **2, very bad** | it trembles too: five shapes in turn, a new one every 2 frames | 11 |

The frightened face goes through its four shapes almost four times a second. The most common face by far is the afraid one: he wears it in twice as many movements as the calm one.

## When he wears which

| Luigi | Face |
|---|---|
| stands in a lit room | calm |
| opens a door, jumps, knocks, looks at the Game Boy Horror | calm |
| stands in a dark room | afraid |
| walks through the dark with the flashlight | afraid |
| shivers with [cold](When-Luigi-Stands-Still.md), burns, is bitten | afraid |
| is still reeling from a hit | afraid |
| **stands with 30 HP or less** | very bad, in the light too |
| is frozen, spins around, or does his [cut crouch](Luigis-Moves.md#the-missing-crouch) | very bad |
| is [dragged by a ghost](Dragged-by-a-Ghost.md) | very bad in half of the movements for it, afraid in the others |

At 31 HP he still has the same face as at 100. [30 HP](Luigis-Health.md) is the border here as well.

## Faces for one moment

Some movements bring their own face: some of his frights, the first moments of a blow from the front or from behind, being poisoned, breathing out, and the pose with a new find in his hand.

When he [calls for Mario](Luigis-Voice.md), only his upper body and his face change. The legs go on with what they were doing.

## What was tested

In an emulator, with the USA version. Our program read the number of his face in every frame:

- in a dark room and in a lit one, standing, walking, running, with the vacuum on, and with 100, 31, 30 and 10 HP,
- and in 15 movements that we made him do.

The rest of the lists above comes from the game's tables. We counted the shapes in the files and didn't compare pictures.

**Where this comes from:** the pairs `lv0_face`, `lv1_face` and `lv2_face` in the folders `sls` and `slk` of `model/luige.szp` ([format_lm_anim.md](../docs/format_lm_anim.md)); `KeyLink_luige`, which ties a movement to a face, and `MotionTbl_luige`;
`Character_SetMorphOverride` (`0x800682DC`), for a face that comes from somewhere else. The function names are ours.
