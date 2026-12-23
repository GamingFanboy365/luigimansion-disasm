# Tablecloths and sheets

28 pieces of furniture are covered with a cloth. The vacuum gets stuck on it, a Boo can sit safely under it, and two of them would
not come off however hard we pulled.

## Taking one off

1. Hold the nozzle right at the edge of the cloth. On a table, aim at the edge of the table top. Too low or too far in, and nothing happens.
2. Once the vacuum has caught the cloth, Luigi is tied to it. He cannot go farther than about 320 units away.
3. Walk backwards until the cloth is tight, and keep pulling for **1.5 seconds**.

- Pull from a **side**, and the cloth slides off to that side. Pull from the **middle**, and it shrinks away.
- If you stop pulling, the 1.5 seconds start again.
- A cloth that is gone stays gone for that visit. We did not check whether it comes back later.

## Why it is worth doing

**A Boo under a cloth cannot be knocked out.** We put a Boo into the covered kitchen table and knocked three times. The Boo stayed
where it was. The same table without its cloth let the Boo out.

**Taking the cloth off lets the Boo out by itself.** It appeared about one second after the cloth was gone, without any knocking. The light in
the room has to be on.

A Boo can choose five covered pieces:

| Room | Covered piece |
|---|---|
| Kitchen | the table |
| Parlor | a table |
| Sitting Room | a table |
| Telephone Room | a table |
| Breaker Room | a table |

**It also keeps your vacuum free.** A nozzle that catches a cloth holds Luigi back, and that is a bad moment for a ghost to arrive.

## The sheets that would not come off

Two sheets are made of something stretchy: the **screen in the Projection Room**, and one on the wall of the **upstairs Washroom**.

They pull Luigi back harder the farther he goes. At the Projection Room screen he ends up running on the spot, 571 units away. The
game wants 576. We held on twice for about half a minute and never got it off. In the Washroom, where we also tried twice,
Luigi was stopped even earlier.

The game does have a plan for someone who pulls hard enough: **the sheet snaps back and throws him down, for 5 HP.** We only saw it after
making the sheet weaker with our program. Even then it stayed on the wall.

## Where they are

| Room | Covered pieces |
|---|---|
| Butler's Room | 2 |
| Foyer | the mirror |
| Laundry Room | 2 |
| Kitchen, Dining Room | 1 table each |
| Projection Room | the screen |
| Storage Room | 2 on the walls |
| Washroom, downstairs | 1 |
| Conservatory, Courtyard | 1 each |
| The Twins' Room | 1 |
| Sitting Room, Parlor | 1 table each |
| Guest Room | 1 the size of a bed, once on the ceiling and once on the floor |
| Master Bedroom | 1 the size of a bed |
| Sealed Room | the mirror |
| Washroom, upstairs | 2 |
| Tea Room | 2 long tables |
| Armory | 1 on the wall |
| Telephone Room | 1 table and 1 on the wall |
| Breaker Room | 1 table |

The curtains that wake a ghost are something else. They are on [Things that wake a ghost](Things-That-Wake-a-Ghost.md#curtains).

## What was tested

In an emulator, with the USA version. We pulled off the cloths of the kitchen table, a table in the Tea Room and the Foyer mirror, and
pulled at both stretchy sheets. Our program placed Luigi, moved the sticks, switched the lights on and chose where the Boo hid.

Only read from the code and the furniture table: the other cloths, the four other hiding places, and the difference between pulling
from a side and from the middle.

**Where this comes from:** the furniture table's `sheet`, `sheet_gum` and `telesa_hide` columns, `FurnCtrl_SetupRoomCloths`
(`0x8007BE48`), `KtNuno_UpdatePlayerHold` (`0x80090E18`), `KtNuno_StartRemoval` (`0x80091618`), `Player_ApplyTetherPull`
(`0x800B69DC`) and `Furniture_ReleaseHiddenTelesa` (`0x80031C28`).
