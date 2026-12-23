# Leaves in the wind

When you open the curtain in Lydia's bedroom, leaves blow in through the window. It is the only place in the game with leaves, and the
game treats them almost like money.

## What happens

1. Luigi pulls the [curtain](Things-That-Wake-a-Ghost.md#curtains) open.
2. A few frames later the leaves start: **one new leaf in every frame**, as long as there is room.
3. Lydia notices the draught, turns round and [shows her heart](Catching-Portrait-Ghosts.md) for 1.3 seconds.
4. She goes to the window and closes it. The leaves stop.

In our test the wind blew for a little over five seconds.

## Rules for a leaf

- A leaf lives for **100 frames**, a little over three seconds.
- At most **15 leaves** are in the air at once. The game keeps 50 ready, but it can only handle 15 gusts, and each gust brings one leaf.
- **A leaf that touches Luigi is gone.** Being within 60 units of him is enough. It does nothing else: no money, no damage, no sound of its own.
- Each leaf has its own size and spin. It flutters on the way down and turns flat on the floor.

## Money that is not money

Bills, coins and leaves share the same code for flying, falling and landing. Leaves are bills with a few changes: they turn more, they last a shorter time,
and picking them up is worth nothing. The code even lets the vacuum pull them in, and they shrink on the way to the nozzle as
[bills](Picking-Up-Money.md) do.

## What was tested

In an emulator, with the USA version. Our program set the mark that says "the window is open" instead of pulling the curtain.

- The leaves began 3 frames after the mark and stopped 158 frames later, when Lydia went to close the window.
- We followed every leaf in every frame. There were never more than 15. Those that ended by themselves were 99 or 100 frames old.
- With Luigi in the way, 12 of 23 leaves ended early. Each had been 60 to 84 units from him one frame before.
- Luigi's HP and money stayed the same.
- With the vacuum running we did not see a leaf being sucked in. That part is only read from the code, and so is the flutter.

**Where this comes from:** `AEnFamily_StartLeafEffects` (`0x80105590`), `AEnFamily_SpawnLeafGust` (`0x801056BC`),
`AEnFamily_StopLeafEffects` (`0x8010562C`), `LeafManager_UpdatePiece` (`0x801359B8`), `LeafManager_CheckPlayerTouch` (`0x80136080`) and
`LeafManager_CreateModels` (`0x80135564`).
