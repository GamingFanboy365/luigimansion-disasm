# The element meter

When Luigi has fire, water or ice in his vacuum, a small tube shows how much is left. This page says what the tube
really shows, what each use costs, and what it was once meant to show as well.

Where the elements come from is on [Fire, water and ice](Fire-Water-and-Ice.md).

## Ten steps

The tank holds 100 points. The tube has only ten pictures, one for every 10 points, and the game rounds **up**. So:

- A full tube means more than 90 points, not always 100.
- As long as the lowest step is there, something is left. It can be less than 1 point.
- When the tank is empty, the element is gone and the tube fades out in half a second. It fades in just as fast.

| Element | Colour of the tube | Sign beside it |
|---|---|---|
| Fire | red | flame |
| Water | blue | drop |
| Ice | pale blue | ice |

If you swap one element for another, the colour blends over in 5 frames, a sixth of a second.

## What it costs

Pull **L** a little and Luigi sprays. Press it **all the way in, until it clicks**, and he fires one big shot.

| Use | Cost | A full tank lasts |
|---|---|---|
| Spray, trigger all the way down | 5 points a second | 20 seconds |
| Spray, trigger half way | 2.5 points a second | 40 seconds |
| Spray, trigger just touched (a fifth) | 1 point a second | 100 seconds |
| One big shot | 10 points | see below |

**All three elements cost the same**, and all three have the big shot.

- **Holding the click does not fire again.** It gives one shot, and after that the spray.
- **You get 9 or 10 shots from a tank.** Pressing the trigger also sprays for a moment. With short clicks each shot took about 11 to 12 points.
- **The last shot is a bargain.** The game only asks that the tank is not empty. With 0.7 points left we still got a whole shot of fire.

## The tube was made for the vacuum too

With no element, the tube is invisible. But the game still works out how full it should be, and it has a colour for it: **grey**.
What it measures then is a second, hidden tank that belongs to **the vacuum itself**.

It looks like the vacuum was meant to overheat:

- The hidden tank has 300 points. The tube would be empty with a rested vacuum and **fill up** as the points are used.
- There is a timer that locks the vacuum, by the look of it for 30 frames. While it runs, the tube would be full and the vacuum does not start.
- At rest, the tank gets back 3 points a frame. So from empty to full takes a bit more than three seconds.
- There is even an input that gives back 30 points a frame, but it belongs to no button.

None of this happens in the game. Nothing takes points from the tank, and every frame it is set to 300 again. So the vacuum never gets tired.

**The lock still works.** We set the timer to 90 frames by hand while Luigi was vacuuming. The vacuum went off at once, stayed off for the 90 frames
with the trigger held, and then came back by itself. The step number of the tube jumped to 10 and back, but nothing was drawn.

## What was tested

In an emulator, with the USA version. We filled the tank with each element and read the points in every frame while the trigger was held at four
depths. Then we clicked until the tank was empty: fire gave 10 shots, water and ice 9. Our trigger only reached 88 percent, so the numbers for "all the way
down" are worked out from the others. The cost follows the trigger exactly.

Water jumps between two amounts from frame to frame, but the average is the same as for fire and ice.

The colours, the ten steps and the part about the vacuum's own tank are read from the program. That it was about overheating fits [the Professor's first lesson](The-First-Lesson.md), where he warns: "Keep sucking too long and it overheats." The Japanese
version has the same costs and the same hidden tank.

**Where this comes from:** `EMeter_Update` (`0x80045F58`) and `EMeter_Draw` (`0x80046120`) for the tube, `Player_RefreshPlayerData` for the ten steps and the grey
level, messages `0x2E` and `0x2F` of `Player_HandleMessage` for the costs, `ElemShot_UpdatePlayerShots` (`0x801481CC`) for the big shot,
`Player_UpdateVacuum` and `Player_UpdateVacuumMode` (`0x800B36B8`) for the hidden tank (`Player_VacuumGaugeMax`, `Player_VacuumGaugeRecover`,
`Player_VacuumStoppedDelay`). The function names are ours.

See also: [Fire, water and ice](Fire-Water-and-Ice.md), [Items and hazards](Items-and-Hazards.md), [Controls](Controls.md),
[The heart on the screen](The-Heart-on-the-Screen.md).
