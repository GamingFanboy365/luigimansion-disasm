# When a portrait ghost shows its heart

A [portrait ghost](Portrait-Ghosts.md) can only be stunned while its heart shows. The game
calls this moment `SINPAKU` (心拍, "heartbeat"). Each ghost has its own trigger, and for many
of them the heart shows only for a short time.

Once it shows, shine the [flashlight](Flashlight.md) on the ghost and start the vacuum.

The four [bosses](Boss-Fights.md) work differently and are not on this page.

## The family

| Ghost | What makes the heart show | For how long |
|---|---|---|
| Neville | Turn your back. He appears, reads for two rounds, then yawns. Facing him before that hides him again | one yawn |
| Lydia | Open the curtain. The draught bothers her | 1.3 seconds, then she goes to close it |
| Henry and Orville | Suck their toy away. They fall and bounce | 2 seconds |
| Nana | Hit her with 3 balls of yarn | again and again while she is angry |

## Ghosts who must be disturbed

| Ghost | What makes the heart show | For how long |
|---|---|---|
| Mr. Luggs | Eat up his food with the vacuum. He attacks with rounds of 1, 2, 3, 4 and 5 fireballs, each round faster, then collapses | 4 seconds |
| Spooky | He goes for the bone and eats | while he eats, as long as the bone is near him |
| Biff Atlas | Hit him 3 times with his own swinging equipment, from close by | 4 seconds, then he gets up |
| Miss Petunia | Open the curtain, then hit her with ice | 3 seconds |
| Slim Bankshot | Hit him 3 times with his own billiard balls | 4 seconds |
| Sue Pea | Wet her 3 times with water. A hit only counts once she is asleep again | until she is caught |
| Shivers | Light 3 [candles](Candles.md) together | part of his fright |
| Sir Weston | Light both fires, then melt his ice with 100 hits of fire | 2 seconds, then the ice is back in full |

After Mr. Luggs has collapsed once, he no longer builds up: every later round has 5 fireballs at
top speed, and he collapses again after one round.

## Ghosts who show it by themselves

| Ghost | When | For how long |
|---|---|---|
| The Floating Whirlindas | They pause after at most two other dance figures | 6.7 seconds |
| Uncle Grimmly | He tries to scare you: a chance of 1 in 4 each time one of his movements ends, and only while you are not facing him | one movement |

## Ghosts with helpers

| Ghost | When | For how long |
|---|---|---|
| Melody Pianissima | None of her sheets of music is left | until she sends new ones |
| Vincent Van Gore | All seven groups of [painted ghosts](Lighting-Rooms.md#rooms-with-a-portrait-ghost) are beaten | again and again |
| Clockwork Soldiers | The key is off the soldier's back and it is not attacking | while it wobbles |
| Madame Clairvoya | She has read all of [Mario's lost things](Marios-Lost-Things.md) and laughs | again and again |

## Jarvis

Jarvis first wants to play. He looks out of his jars 7 times, for 2 seconds each time,
and you must hit him with ice every time.

| Look | Pause before it |
|---|---|
| 1 | 6.7 seconds |
| 2 | 5.3 seconds |
| 3 | 4.7 seconds |
| 4 | 4 seconds |
| 5 | 3.3 seconds |
| 6 | 2.7 seconds |
| 7 | 2 seconds |

Miss a single one and he throws you out of the room. Hit all 7 and the fight begins. Now he pops in
and out of the jars, and his heart shows whenever he is out.

## What was tested

Only Neville was tried in an emulator for this page, with the USA version. He yawned with
Luigi's back turned, and the flashlight stunned him during the yawn. Everything else here is
read from the code, and agrees with what players describe in general. The exact times and
numbers of hits come from the code alone.

**Where this comes from:** `EnThought_StartSinpaku` (`0x800BF488`) and the places that call it.

- Family: `EnThought_IsPlayerFacingAway` (`0x800F548C`), `AEnFamily_MotherSinpakuFrames`
  (`0x804D4814`), `StaticInit_AEnTwinsParams` (`0x8010C03C`)
- Hits and times: `AEnBuilder_HitsToDown` (`0x804D4C61`), `AEnBuilder_SinpakuFrames`
  (`0x804D4C6C`), `AEnHustler_HitsToDown` (`0x804D472C`), `AEnHustler_ChanceFrames`
  (`0x804D472A`), `SaEnEater_ShotsPerAttack` (`0x804D6235`), `SaEnEater_TaoreFrames`
  (`0x804D6236`), `SaEnDancer_ChankamaFrames` (`0x804D5F25`), `AILamp_LitCount` (`0x804D8768`)
- Jarvis: the event script `event33`, and `KtEnTubone_OnExecSt104` (`0x8009D938`)
