# Boss fights

Each boss has an arena of its own. Times assume 30 frames per second. Damage is
for the normal mansion. In the USA version [the Hidden Mansion](Hidden-Mansion.md)
doubles it.

| Boss | Map | What you must do | Health |
|---|---|---|---|
| Chauncey | 10 | hit him with a ball, then vacuum | 100 |
| Bogmire | 13 | hit him with a shadow ball, then vacuum | 100 |
| Boolossus | 11 | split him, freeze the Boos, vacuum them | none: 15 Boos |
| Bowser | 9 | bomb his head off, then vacuum King Boo | King Boo: 500 |

Bosses need no flashlight stun. Each has its own opening instead. What happens before the fight, and how long it takes, is under
[how the boss fights begin](How-the-Boss-Fights-Begin.md).

## Chauncey

More about this fight: [Chauncey](Chauncey.md).

1. **Rocking horses.** With 50 HP or more he sends one horse twice, from
   alternating sides. Below 50 HP there are three turns, the last with both
   horses. They also charge sooner and faster.
2. **Balls.** He launches five, one per second. The side balls vanish at the
   wall. Only the third, from the middle, stays for you to pick up. You have
   about 13 seconds to use it. If a ball hits you, he launches no more. Instead he
   floats up high and laughs, and a level throw passes under him. Hold on to the
   ball until he sinks again.

Hit him with the ball and you can vacuum him for about 10 seconds, and at no
other time. Once you take 35 HP in one pull, he starts to break free, then
bounces around the arena. By our sums that makes about three rounds.

| Attack | Damage |
|---|---|
| Touching Chauncey | 10 |
| Rocking horse | 5 |
| Ball | 2 |

## Bogmire

More about this fight: [Bogmire](Bogmire.md).

Bogmire appears, leaves a shadow and stays visible for about 7 seconds. Then he
fades and moves. At most seven shadows exist at once. A shadow does 10 damage
and vanishes when it touches you.

- Vacuum a small shadow for 1 second, or a big one for 2, to make a ball. You
  can have only one ball at a time.
- You can hold a small ball for 10 seconds and a big one for 20.
- The ball must reach Bogmire while he is visible. It traps him for up to 13
  seconds, the only time he can be vacuumed.
- **Do not light him up while he is trapped.** The light ends the trap early.
- Below 75 HP he breaks free after about 7 seconds of pulling. Five lightning
  strikes follow, also when he slips away earlier, and each leaves a shadow. The
  lightning itself does no damage.

In the USA version, a shadow cannot turn into a ball while your vacuum is locked
on to a ghost. In the Japanese version it can.

## Boolossus

More about this fight: [Boolossus](Boolossus.md).

The big Boo has no health and can never be vacuumed. You win by catching all 15
small Boos.

**Splitting him.** Each of the two statues has a point that bursts him. It works
only once he has flown for 4 seconds. Your vacuum pulls him to a spot about 390
units in front of the nozzle and holds him there. So stand with the statue between
you and him, and aim up at its top. Touching him costs 10 HP.

**Catching them.** The small Boos stay apart for 20 seconds, then gather again.
An unfrozen one cannot be caught: freeze it with ice, then vacuum it. The last
Boo never merges again.

The fewer are left at the split, the harder they are:

| Boos left | Stay frozen | Damage of a dash |
|---|---|---|
| 11 to 15 | 5.3 or 4.7 seconds | 3 |
| 8 to 10 | 4 or 4.7 seconds | 4 |
| 5 to 7 | 3.3 or 3 seconds | 5 |
| 2 to 4 | 3 seconds | 6 |
| 1 | 2.7 seconds | 7 |

**The last ones.** With few left, a Boo flies away when you spray ice near it, and a fleeing
Boo cannot be frozen. The last one may notice from up to 700 units away. It cannot
flee while it laughs or dashes, and it only laughs behind your back. So **turn your back
on it**, stay 300 to 700 units away, and when it laughs, spin round and spray ice. Then
vacuum it.

The dash comes from behind you, after a laugh. An ordinary touch costs 3 HP. A
frozen Boo does no damage.

In the USA version he avoids the two points only in the first 4 seconds of a
flight, when they do not work. In the Japanese version he avoids them exactly
when they do.

## Bowser and King Boo

More about this fight: [the last fight](The-Last-Fight.md).

Bowser cannot be vacuumed. King Boo, inside him, has the health.

| Attack | When | Damage |
|---|---|---|
| Tail | you are close behind him | 20 |
| Feet and landing | you are under them | 20 |
| Fire breath | you are in front, fairly close | 10 |
| [Inhaling](Swallowed-by-Bowser.md) | same, chosen half the time | swallows you, then spits you out: 15 when you land |
| Three bombs | you are farther away | 10 in the blast, 5 to touch |
| Jump | you are very far away | 20 |

**The opening.** Pick up a bomb with the vacuum and fire it at his head. The
vacuum does not draw bombs in from afar: the nozzle must be almost touching one. Bombs
explode 10 seconds after he throws them. A hit knocks the head off and King Boo
comes out for about 6.5 seconds. If you are pulling him when time runs out, you
get up to 3 seconds more.

You drain up to 30 HP per second when close, but only about half that from 500 units
away, and nothing from 900. So don't run away from King Boo while you pull: stay near
him. And don't pick up another bomb first, because you can't vacuum while you hold
one. One opening is worth about 284 HP at most, so you need **at least two**.

**The loose head** fires ice when you come near King Boo, at most once every 2
seconds. A hit costs 10 HP and freezes you. You then lose 1 HP every third of a
second until you are free.

**The backwards head.** If King Boo returns with less than 200 HP, the head goes
on the wrong way round. Bowser then runs around the roof for at least
5 seconds before he twists it back.

**A small mercy.** While you vacuum a King Boo with 1 HP or less, Bowser's
attacks do no damage.

Pillars break when Bowser walks into them. Half the time one leaves a heart, a
quarter of the time a poison mushroom, otherwise nothing. The fight ends when
you pick up King Boo's crown.

## Probably never seen in the game

- Boolossus has a state in which he appears and fades out after 10 seconds, and
  the small Boos have a "spin and shrink" state. We found nothing in their own
  code that starts either one.
- Bowser's forced fire breath is covered in [Unused content](Unused-Content.md).

**Tested in an emulator:** a small program of ours fought all four bosses. It placed
and aimed Luigi and refilled his health and ice, so it says nothing about how hard the
fights are. Every catch, throw, hit and pull was the game's own doing.

| Boss | How it went |
|---|---|
| Chauncey | beaten in three rounds: 100, 65, 30, 0 HP |
| Bogmire | beaten in four openings |
| Boolossus | beaten: all 15 Boos caught, once in 3 tries with the final method. The other two ran out of time with 1 and 4 left |
| Bowser | King Boo went from 500 to 170 HP in one run. In others we lowered his health first to reach the end |

What we could measure matched the code: the damage of each attack in the tables for
Chauncey and Bogmire, a touch of either kind of Boo, the dashes, Bowser's bombs, ice and
spitting, the length of the openings, the horses' turns, the seven shadows, the freeze
times, the 4 and 20 seconds of Boolossus, the 200 HP limit of the backwards head and the
"small mercy". The most we drained from King Boo in one opening was 198 HP; 284 is the
limit by the sums.

Only read from the code: how long you can hold a shadow ball, the light that ends
Bogmire's trap, and what the pillars leave behind.

**Where this comes from.** Read from the code and the parameter files.

- **Chauncey:** `KtEnBaby_ExecGarawait_S02` (`0x8009EC34`),
  `KtEnBaby_ExecGarafire_S08` (`0x8009F1DC`), `KtEnBaby_ExecRunSubStrategy_S0D`
  (`0x8009F808`), `KtEnMoku_ExecSwoop` (`0x800A13C0`), `bbaby.prm`.
- **Bogmire:** `AIFire_CheckShadowBallHit` (`0x8006D004`), `AIFire_ExecMogakuA`
  (`0x8006D794`), `AIShadow_ExecFuyu` (`0x8006E47C`), `bfire.prm`.
- **Boolossus:** `SaEnBossTelesa_ExecFly02` (`0x80137E24`),
  `SaEnBossTelesa_AssignMiniRoles` (`0x80138F2C`),
  `SaEnBossMiniTelesa_OnPlayerContact` (`0x8013D1DC`),
  `SaEnBossMiniTelesa_CalcWanderDirOrStartNigeru` (`0x8013CAD4`),
  `SaEnBossMiniTelesa_CanLaughBehindPlayer` (`0x8013C15C`), `characterinfo` in
  `Map/map11.szp`.
- **Bowser and King Boo:** `KtEnKoopa_ChooseNextAction` (`0x800A441C`),
  `KtEnKoopabomb_Execanger_S4D` (`0x800A963C`), `SaEnKoopaTelesa_DrainHp`
  (`0x80126E08`), `KtEnPillar_DropRandomItem` (`0x800A9DE0`),
  `Player_UpdateCrashAndSpitLanding` (`0x800B5110`).

**Details:** [version_code_changes.md](../docs/version_code_changes.md) (what differs
in the Japanese version).
