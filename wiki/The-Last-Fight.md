# The last fight

On the roof Luigi fights Bowser, or rather a Bowser suit with King Boo inside. The basics and the damage of each attack are in [Boss
fights](Boss-Fights.md#bowser-and-king-boo). This page shows how Bowser decides, how long everything takes, and how to make use of it.

## How Bowser chooses

After nearly every action he checks where Luigi is. Chance plays only a small part:

| Luigi is | Bowser |
|---|---|
| straight behind him, closer than 1000 units | swings his tail, but never twice in a row |
| off to the side or behind | turns round. Half the time he looks around for 3 seconds first |
| in front, up to 1500 units | breathes fire or [breathes in](Swallowed-by-Bowser.md), half and half |
| in front, over 1500, **no bombs left on the roof** | **throws three bombs** |
| in front, 1500 to 3000, bombs still there | walks towards him, and runs from 1800 |
| in front, over 3000, bombs still there | jumps |

"In front" and "behind" mean within 30 degrees of the exact line.

**So you can order bombs:** get in front of him, more than 1500 units away, when the last three are gone. Up close he never throws any.

His first move is always the same: the scene before the fight ends in fire breath.

## His attacks, second by second

- **Fire:** the flame comes 1.1 seconds after he starts and sweeps for 2.7 seconds. If Luigi is still in front and within 1500 units, a second sweep
  follows. His body doesn't turn meanwhile, so walk round him.
- **Tail:** it hits from 0.5 to 0.9 seconds after he starts.
- **After spitting Luigi out** he always breathes fire. The flame comes about 1.5 seconds later, so run at once.
- **Jump:** nearly 8 seconds in all. He stays in the air for 2.5 seconds and follows Luigi, much faster than Luigi can run. Then his spot is fixed and
  he drops within 0.8 seconds. **Be running in a straight line by then, and don't stop.** That is just enough. After landing he breathes fire or
  breathes in, wherever Luigi is.
- **Near the back edge** of the roof he jumps to the middle instead of going on, however close Luigi is.

## The bombs

He gets ready for 1.5 seconds, then lets go of them 0.8, 1.6 and 2.2 seconds into the throw.

- **The 10 seconds run on in your hands.** The bomb moves faster and faster. If it goes off while Luigi holds it, it costs him 10 HP.
- **The blast reaches 450 units.** It also sets off every loose bomb within 400. Bowser's fire sets them off, too.
- **A fired bomb flies dead straight** and bursts on the first thing it touches. A hit on his body does nothing: only the head counts.
- **You don't have to wait for a pause.** By the code a bomb on the head works during any of his moves.

**The 12 pillars** stop your bombs, and Bowser breaks them by walking or landing on them. They don't come back.

## King Boo is out

| Time after the hit | What happens |
|---|---|
| 1.3 seconds | King Boo comes out of the body. The vacuum doesn't work on him yet |
| 4.7 seconds | now you can pull him |
| from about 5.5 seconds | the loose head can shoot ice |
| 11.2 seconds | he flies back to the body. A pull can still catch him in the first 3 seconds |

**He gets slower as he gets weaker.** With full health he moves 15 units per frame, near the end only about 6. He stays 200 to 400 units from a spot
near Luigi and often changes direction.

**He drags Luigi along** while he has 200 HP or more. Below that he can't.

**Full strength means ice.** The head shoots when Luigi is within 600 units of King Boo. The vacuum works at full strength only up to 500. From 600
units on the head stops shooting, but you drain only half.

**King Boo himself does no damage** when he touches Luigi.

**A second bomb on the loose head** should, by the code, make the body dizzy all over again while King Boo stays outside. But you can't vacuum while you
hold a bomb, so it costs time. We haven't tried it.

## When the head goes back on

It takes 2.2 seconds, then he chooses his next move as usual. But if King Boo has less than 200 HP at that moment, the head goes on backwards. Bowser
then runs across the roof and bounces off its edges for at least 5 seconds. Only his feet are dangerous in that time. Then he turns to Luigi and twists
the head back in 2.6 seconds. **It can't happen after the first opening:** one opening takes 284 of his 500 HP at most.

At 0 HP King Boo is caught and his crown drops right where Luigi stands.

## In the Hidden Mansion

In the USA version [all damage to Luigi is doubled](Hidden-Mansion.md). We found nothing else in the code of this fight that looks at which mansion it is.

## Never used

- **Seven of King Boo's movements** are in his list, but nothing in his code for this fight plays them. Going by their names he could laugh, appear,
  attack, wait, get an electric shock, be shy and lie down.
- **The bombs have a second clock**, but it is always set to 0.
- One more is on the page about [unused content](Unused-Content.md).

## What was tested

In an emulator, with the USA version, we held Luigi at one distance and watched what Bowser chose:

- **In front, 1,400 units:** 14 moves, all of them fire or breathing in. He threw no bombs, although none were left.
- **In front, 2,000 units, bombs on the roof:** he ran at Luigi, walked the last part, and breathed fire.
- **Right behind him, 600 units:** the tail for 20 HP, and then he turned round instead of swinging again.
- **After spitting Luigi out** he breathed fire, both times.

The rest is read from the code, for example the jump from more than 3,000 units. Whether Luigi outruns the jump is worked out from his [running
speed](Luigis-Moves.md#how-fast-he-is). More that was measured is under [Boss fights](Boss-Fights.md#probably-never-seen-in-the-game).

**Where this comes from:** Bowser is `KtEnKoopa` with `KtEnKoopa_ChooseNextAction` (`0x800A441C`), `KtEnKoopa_IsTargetCloseBehind` (`0x800A4718`),
`KtEnKoopa_ExecWalk_S03` (`0x800A4B88`), `KtEnKoopa_ExecJumpLp_S06` (`0x800A4EE0`), `KtEnKoopa_ExecireRot` (`0x800A5744`) and `KtEnKoopa_ExecHit`
(`0x800A6070`); the head `KtEnKoopahead` with `KtEnKoopahead_ExecHedHuyu_S07` (`0x800A8270`) and `KtEnKoopahead_EnterFlyBack` (`0x800A84E8`); the bombs
`KtEnKoopabomb` with `KtEnKoopabomb_Execanger_S4D` (`0x800A963C`) and `KtEnKoopabomb_EnterExplode` (`0x800A9844`); King Boo `SaEnKoopaTelesa` with
`SaEnKoopaTelesa_UpdateMoveParamsByHp` (`0x80126EF4`) and `SaEnKoopaTelesa_DrainHp` (`0x80126E08`); `kptelesa.prm`; the timing files in
`model/kopabody.szp`; `Event/event75.szp`. The function names are ours.

See also: [Swallowed by Bowser](Swallowed-by-Bowser.md), [Into the vacuum](Into-the-Vacuum.md), [Burning, soaked, frozen](Burning-Soaked-Frozen.md).
