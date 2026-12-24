# The Rec Room

The mansion has its own gym. [Biff Atlas](Biff-Atlas-Workout.md) trains here, but the most important thing in the room is a machine he isn't using.

## What stands here

| Thing | How many | What it does |
|---|---|---|
| Running machine (`o_run1`) | 1 | gives a key, see below |
| Punching bags (`o_sando1`) | 3 | the only things that [hurt Biff](Things-That-Wake-a-Ghost.md#biff-atlas-and-his-equipment). They hurt Luigi, too |
| Exercise bikes (`o_ziten1`) | 2 | a blue ghost [hides in one of them](Speedy-Spirits.md) |
| Weights (`o_chika1`) | 1 | only a remark: "My brother might be able to lift this..." |
| Shields with crossed swords (`o_ken1`) | 4 | only a remark: "I don't care much for pointy objects..." |
| Bench (`ohiki1`) | 1 | may hold something |
| Hanging lamps (`o_hika1`) | 2 | may drop something when they [swing far enough](Things-That-Spin-and-Swing.md) |

The Boo Booregard can hide in the bench, the weights and both bikes. The bench is the likeliest place, at 40 %: see [how Boos hide](How-Boos-Hide.md).

## The running machine

Luigi's own words are a hint: "I've always been a good runner..."

Step on from the open end and keep running. The machine adds up how fast Luigi runs, and at 1,000 it drops **key 74**, which opens the door between hallways 18 and 19.

| What Luigi does | Time until the key falls |
|---|---|
| runs | 68 frames, 2.3 seconds |
| tiptoes, with the stick a third of the way | 126 frames, 4.2 seconds |
| runs, stands still for a while, runs on | the count waits for him |
| steps off halfway | **the count goes back to 0** |

- **It counts his speed and nothing else.** Biff doesn't have to be caught first. Knocking and the vacuum do nothing.
- **The belt is real only for the eye.** Luigi stays in place because the front of the machine stops him. The belt turns as fast as he runs.
- **Only the middle counts.** He has to be within 50 units of the centre of the machine. Running up to it from the end brings him there by himself.

## When Biff is caught

The light goes on and a chest appears: 20 coins, 20 bills, 2 gold bars and a diamond, together 2,700,000. That makes it one of the
[richest money chests](Chests-and-Furniture.md) in the house.

## What was tested

In an emulator, with the USA version: five runs on the machine from the open end, with real steps, as in the table. Our program put Luigi in front of the machine. The chest was
[tested earlier](Chests-and-Furniture.md). The rest is read from the game's tables, and we drew the models to see what they are.

**Where this comes from:** `Furniture_UpdateAnimByPlayerMotion` (`0x80037344`), the rows of room 22 in `furnitureinfo` and `treasuretable`, and lines 65, 105 and 107 of
`event77`. The function name is ours.
