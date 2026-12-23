# Uncle Grimmly's scare

Uncle Grimmly is only there during the [blackout](Areas-and-Blackout.md#the-blackout). He stands in front of the mirror in the Wardrobe Room and never leaves that spot. The Breaker Room key
only appears when he is gone, so you have to catch him.

## Turn your back on him

He hides as soon as Luigi looks in his direction, and comes back when Luigi looks away. For the game, "in his direction" means the whole half of the room in front of Luigi.

We let Luigi stand still for 15 seconds each time:

| Luigi | Grimmly was visible | Hearts |
|---|---|---|
| faces him | 10 % of the time | none |
| faces him, flashlight off | 10 % | none |
| stands sideways | 87 to 88 % | 2 |
| has his back to him | 96 to 100 % | 1 to 4 |

It is Luigi's **head** that counts. When he stands still, he looks around, and that is why Grimmly shows up for a moment even in the first row. The flashlight makes no difference.

## The scare

Every time one of his movements ends, he has a chance of **1 in 4** to jump at Luigi's back. That is the moment his heart shows, for 1 second. As long as it shows, you may
turn around: he doesn't hide.

If the light falls on him then, the heart stays longer. In our tests it was up to 11.6 seconds.

So: back to the mirror, wait, turn around when he jumps, vacuum. If nothing happens, just keep waiting. The longest wait we saw was about 35 seconds.

## He is harmless

He can only frighten you. His settings give his touch 0 damage, and he pulls with a strength of 0. Among the portrait
ghosts, only [Madame Clairvoya](Marios-Lost-Things.md#catching-her) is as gentle.

| Try | Waited for the heart | HP | Pull |
|---|---|---|---|
| 1 | 2 seconds | 100 to 0 | 12.7 seconds |
| 2 | about 35 seconds | 100 to 0 | 9.4 seconds |

Luigi lost nothing in either. The stick may be [60 degrees](Vacuum-and-Damage.md#pulling-the-right-way) off.

If he does break free, he is back at the mirror after 2 seconds, as soon as Luigi is a few steps away from him.

## What was tested

In an emulator, with the USA version, in the real blackout. In the first table, Luigi was turned with the stick and then left alone. In the two catches, a small program of ours turned him and pulled
with the stick. What happens when he breaks free is read from the code.

**Where this comes from:** the class `KtEnDenwa`, with `KtEnDenwa_PickOdoodoOrWait` (the chance), and `KtEnKihon_UpdateHideWhenWatched` (the hiding). The function names are ours. The scare is
called `ODOODO`, and [denwa](Japanese-Names.md) is Japanese for telephone, though he has none.

See also: [ghosts in the blackout](Blackout-Ghosts.md), [the three telephones](The-Telephones.md), [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).
