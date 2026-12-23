# When Luigi stands still

Leave the controller alone, and after a moment Luigi starts to do something by himself. What it is depends on his health and on the floor.

| Luigi | Starts after | What he does |
|---|---|---|
| does not have the vacuum yet | 2 seconds | looks around (`LookAround`) |
| carries the vacuum | 10 seconds | looks around |
| **has 30 HP or less** | 1 second | his exhausted movement, with the vacuum too |
| **stands on ice** | 2 seconds | shivers (`Cold`), with the vacuum too |

If two of these fit, low health comes first, then the ice, then the vacuum.

## Low health shows at once

At 30 HP or less, Luigi does not even wait a second to look bad. As soon as he stops walking he stands differently: the game's name for it
is `WaitFixDying`. At 31 HP he still stands normally. So you can see from his posture that he needs a heart, without looking at the
[Game Boy Horror](Game-Boy-Horror.md).

The limit is three tenths of his full 100 HP. More borders like this are on [Luigi's health](Luigis-Health.md).

## The ice

Two places have an icy floor: the **Cold Storage** and part of the **Pipe Room**. Luigi really slides there:

- He is slow to get going. After half a second he runs only a little more than half as fast as he does on a normal floor.
- When you let go of the stick he slides on. On a normal floor he stops after about 26 units. On ice he had slid 180 to 275 units after
  1.3 seconds and was still moving. That is seven to ten times as far.

## What stops the clock

Walking, turning with the C stick, using the vacuum or an element, and holding a ghost all start the count again. So does anything that
takes the controls away for a moment, such as opening a door or being hit.

## What was tested

In an emulator, with the USA version. Our program set Luigi's HP, put him on the floor and read his state in every frame.

- He started to look around after 2 seconds without the vacuum and after 10 with it.
- With 31 HP he behaved as with 100. With 30, 29, 26, 25, 24, 20 and 1 he stood differently at once and changed after 1 second more.
  With the vacuum and 10 HP it was the same.
- He was put on the ice at four spots, two in each room, and ran and slid in four directions. The numbers above leave out the runs that
  were stopped by a wall or by the edge of the ice. When left alone he began to shiver.
- The order when two things fit, what stops the clock, the exact time before he shivers, and shivering with the vacuum, are read from the code.

**Where this comes from:** `Player_UpdateStateMachine`, `Player_UpdateStatusTimers`, `Player_IdleFrames` (`0x804D2C58`),
`Player_LowHpIdleFrames` (`0x804D2C54`), `Player_SlipFloorIdleFrames` (`0x804D2C50`), `Player_StatusEightIdleFrames` (`0x804D2C4C`),
`PlayerState_PoseNames` (`0x80353B00`), and `polygoninfo` in map 2. The four times are the same in the Japanese version.
