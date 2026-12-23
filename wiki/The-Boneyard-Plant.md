# The plant in the Boneyard

A small plant grows in the Boneyard. It is worth **20,750,000**, but only if you water it in three different parts
of the game. Miss one, and the treasure is gone for good.

## When to water it

| Water it | What you find there | After watering |
|---|---|---|
| after Chauncey, before Bogmire | a seedling (`seed`) | it grows |
| after Bogmire, before Boolossus | a bud (`blossom`) | it grows again |
| after Boolossus, before the blackout | the fruit (`nut`) | the treasure falls out |

You get 30 coins, 20 bills, 2 gold bars and the gold diamond.

Once is enough in each part. After that the plant is done, and more water does nothing until the next boss is beaten.
Before Chauncey is beaten, and from the blackout on, there is no plant at all.

## If you miss a part

| Watered in part 1 | Watered in part 2 | What stands there in part 3 |
|---|---|---|
| yes | yes | the fruit, with the treasure |
| yes | no | a withered plant (`kareki`) |
| no | yes | only the bud |
| no | no | still the seedling |

- **Only the first row pays.** The bud and the seedling still grow when you water them in part 3, but nothing falls out.
- **The withered plant is a dead end.** It shakes like the others, but it never grows, however much water you use.
- **Oddly, it only withers if you began well.** A seedling that was never watered just waits. One that was watered once and then
  forgotten dies.

## How much water

The plant has 100 points. When they are used up, it grows.

- **Spraying** takes about 1 point per frame. The whole plant needs about 3.5 seconds, and roughly a sixth of a full tank.
- **A big water shot** takes 30 points, so four should be enough.
- After the first few points the plant starts to shake. That is the sign that you are hitting it.

How to get water is on [Fire, water and ice](Fire-Water-and-Ice.md).

## What was tested

In an emulator, with the USA version. Our program set which bosses were beaten and which waterings had already happened, put Luigi in
front of the plant and gave him water. He then sprayed it in all six cases: the three good ones and all three ways to miss a part.
Only the fruit gave treasure.

Only read from the code and the plant's settings: the 30 points of a big water shot, and that no plant stands there before Chauncey
and from the blackout on.

**Where this comes from:** `EnTree_GetExpectedType` (`0x800D6CB0`, picks the plant from the part of the game and event flags 78, 79 and
48), `EnTree_IsLifeDepleted` (`0x800D6BA8`, never true for the withered one) and `EnNut_DropTreasure` (`0x800D6FE8`).
