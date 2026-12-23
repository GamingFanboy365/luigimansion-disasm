# Nana's knitting

Nana sits in Nana's Room and knits. She can't be caught until three balls of her own yarn have hit her. The balls lie on the small table in front of her.

## Getting the yarn

Knock on the table, and three balls roll through the room. Catch one with the vacuum, turn toward her, and let go of the vacuum button. How that works is
described under [Nana's yarn](Things-That-Wake-a-Ghost.md#nanas-yarn).

## She only moves while you hold a ball

This is the trick of the whole fight.

| Luigi | Nana |
|---|---|
| holds a ball at the nozzle | circles through the room at up to 10 units per frame |
| holds nothing | slows down and stops within a moment |

Her way is an ellipse, about 400 units wide and 600 long. So she is a moving target as soon as you are ready to throw. Either aim a little ahead of her, or throw at once:
in our tests the quickest throws came less than a second after the catch.

## She fights back

Up to the first hit she does nothing. Afterwards she shoots at Luigi, always two shots together:

- **10 HP** for a hit
- one pair at most every 1.7 seconds, and only while Luigi holds a ball
- only if he is within 650 units and roughly in front of her

While she gets ready for the next pair, she drifts along at 1 unit per frame. **That is the best time to throw.**

## One miss is too many

There are three balls and she needs three hits. If a ball misses and hits a wall, she laughs and disappears, and so do the other balls. It doesn't matter how many hits she
already had.

**Then leave the room and come back.** Nana sits there knitting again, the three balls are back on the table, and she needs three hits again. We tried it twice.

Just letting a ball roll away isn't a miss. You can pick it up again.

## Catching her

After the third hit her heart shows at once, for just under 2 seconds. She has 100 HP. If she breaks free, she disappears and is back in her chair 4 to 6 seconds later,
**with her heart already showing**. She needs no more yarn, and she keeps the HP she has left.

That is only true as long as Luigi stays. In one fight he ended up outside the door, and everything started from the beginning.

| Fight | Pulls | HP after each pull | Time from the start | Luigi lost |
|---|---|---|---|---|
| 1 | 2 | 73, 0 | 59 seconds | nothing |
| 2 | 3 | 37, 10, 0 | 71 seconds | 31 HP |

## What was tested

In an emulator, with the USA version. The knock, the yarn, the throws, the light and the vacuum were real. A small program of ours pressed the buttons and moved Luigi to a good place near the
yarn. It was not a perfect player: several other fights ended with a miss, and in some it never got to throw.

The distance and the angle for her shots, and the size of the ellipse, are read from the code.

**Where this comes from:** the class `KtEnObaasan`, with `KtEnObaasan_OnExecNormal`, `KtEnObaasan_UpdateMoveAndShoot`, `KtEnObaasan_OnHitByKeito` and `KtEnObaasan_GotoSt108`
(the laugh), and the yarn's class `KtEnKeito`. The function names are ours. [Obaasan](Japanese-Names.md) is Japanese for grandmother, and keito is knitting wool.

See also: [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md), [Slim Bankshot's billiards](Slim-Bankshots-Billiards.md).
