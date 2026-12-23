# How ghosts attack

Every [ordinary ghost](Ordinary-Ghosts.md) has one attack, and a number in its settings says which one.
Portrait ghosts follow their own rules; see [Catching portrait ghosts](Catching-Portrait-Ghosts.md).

## Who does what

| Ghost | Attack | Damage |
|---|---|---|
| Gold Ghost, Temper Terror | a punch, from up to 225 units away | 10 |
| Purple Puncher, Flash | an uppercut | 10 |
| Blue Twirler, Blue Blaze | a shockwave that spreads 400 units along the floor in 20 frames | 10 |
| [Ghost Guy](Ghost-Guys.md), Dancing Ghost Guy | a stab with the spear (red), or a swing all around (green and the dancers) | 10 |
| Grabbing Ghost, Mirror Ghost, Cinema Ghost | jumps on Luigi's back and holds him | 1 every 10 frames |
| Grabbing Ghost, white | the same | none |
| Garbage Can Ghost | throws [banana peels](Bananas-and-Bowling-Balls.md) | 5 for slipping on one |
| Purple Bomber | hangs from the ceiling and drops a [small bomb](Items-and-Hazards.md#bombs) | 5 |
| Ceiling Surprise | only drops down and mocks him | - |
| Mr. Bones | flies around and throws a bone while he is on screen | 5 |
| Bowling Ghost | circles Luigi and [throws a ball](Bananas-and-Bowling-Balls.md#the-bowling-ball) | 5 |
| [Speedy Spirits](Speedy-Spirits.md) | none, they run away | - |

**Mr. Bones never tires.** In the dark he threw 21 bones in 88 seconds at a Luigi who stood still, and every one
hit. The Bowling Ghost throws once, vanishes and comes back, so his balls are about 9 seconds apart.

Bumping into a ghost is separate from its attack. It costs 5 HP, and the ghost is knocked back for one second.
Only the Speedy Spirits do nothing when Luigi touches them.
What a hit does to Luigi, and how long he is safe afterwards, is on [When Luigi is hit](When-Luigi-Is-Hit.md).
How bad a crowd is, is on [Several ghosts at once](Several-Ghosts-at-Once.md).

## Being grabbed

A Grabbing Ghost holds on until a counter of 5 is used up.

- **Flick a stick.** Each new push or turn takes away 1, so five flicks are enough. The control stick and the
  C-stick both work. Holding one direction does nothing, and neither does pressing A.
- **Do nothing,** and after 30 frames the counter starts to run down by itself. In our tests Luigi was free
  after 78 frames and had lost 8 or 9 HP. With quick flicks he lost 3 to 5.
- **The white one does not care whether Luigi is blinking.** It can grab him even in his
  [safe time](When-Nothing-Can-Hurt-Luigi.md#the-ghost-that-does-not-care). The others cannot.
- **The white one never lets go by itself.** Its counter only goes down when you flick. We left Luigi
  standing for 1,749 frames, almost a minute. He was still held, and still had all his HP.

The light, fire, water and ice do nothing to a ghost while it is holding Luigi. Only one ghost can hold him at a time.

## Before and after

1. **It waits for [its moment](When-Ghosts-Come-Out.md),** appears, and floats toward him. This is the moment to use the [flashlight](Flashlight.md).
2. **It attacks.** The light does not work now. Only the two [ghosts on the ceiling](Ghosts-on-the-Ceiling.md) and
   [Mr. Bones](Mr-Bones.md) can be stunned while they attack.
3. **If it hit, it laughs. If it missed, it looks around, startled.** The light works again in both cases.
   Ghost Guys never laugh.
4. **Then it attacks again or vanishes,** depending on the ghost:

| Ghost | After a hit | After a miss |
|---|---|---|
| Gold Ghost, Purple Puncher, Blue Twirler and their fire, ice and water kinds | vanishes | attacks again |
| All that grab, Garbage Can Ghost, Bowling Ghost, Purple Bomber | vanishes | vanishes |
| Ghost Guys, Mr. Bones | attacks again | attacks again |

So it pays to dodge a Gold Ghost: it stays in the open, and you can stun it while it looks around.

**Some give up.** If 120 frames (4 seconds) pass without an attack, the Gold Ghost, Purple Puncher, Blue Twirler and
their fire, ice and water kinds have a 1 in 100 chance on every frame to vanish and start over. We found this in the code
of no other ordinary ghost.

## What was tested

In an emulator, with the USA version. Our program put Luigi in a room, let him stand still, and wrote down
every change of his HP. The punch, uppercut, shockwave, spear, small bomb, banana, bone, ball and both kinds of grab were measured
this way, and so were the flicks, the A button and doing nothing. The rest is from the code and the
settings: the fire, ice and water kinds, the table of what
follows an attack, and giving up.

**Where this comes from:** `EnAttackStrategies_GetStrategyId` (`0x800E421C`) with `mAttackPattern1`, `mHitDamage`,
`mActAfterAttackSu`, `mActAfterAttackFa` and `mDisappearFrame` in each ghost's parameter file; `mDamage` in the
attack files such as `enatkpunch.prm`; `EnAttackBase_CheckDisappear` (`0x800DDED4`), `EnAtkKage_ThrowBomb`
(`0x800E0308`), `EnAtkToritsuki_CanStartClinging` (`0x800CE27C`), `EnTopoo_CanStartSubAUnlessClinging`
(`0x800D3BB0`) and `EnGhostA_EnterKnockback`. The counter is run in
`Player_UpdateStatusTimers`, with `PlayerInput_EvalHeldCode` (`0x8008053C`) deciding what counts as a new direction.
