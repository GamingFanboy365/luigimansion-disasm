# Items and hazards

What the things lying around do, with the numbers from the game's own parameter
files. Damage is in HP. In the USA version all damage is doubled in the
[hidden mansion](Hidden-Mansion.md).

## Things that disappear

| Item | Stays for |
|---|---|
| Poison mushroom (`mkinoko`) | 7 seconds |
| Hearts | 10 seconds |
| Bananas on the floor | 10 seconds |
| Pearls and gold diamonds | 30 seconds |

- Items blink before they go: the last 1.7 seconds for the kinds in this table.
- The vacuum ignores an item like these for its first 3 seconds.
- You can only pick an item up once it is fully visible and a second old.
- Keys, Mario's lost things, the crown and the three element jewels never
  disappear on their own.

## Poison mushrooms

Touching one makes Luigi drop up to 10 coins and shrink to 60% of his size for 10
seconds, with a short change at either end. While he is small:

- hits cost twice as many HP;
- he moves at 80% of his normal speed;
- the vacuum does not work, and neither do fire, water and ice;
- his voice and sounds are higher;
- a second mushroom does nothing. It does not make the time longer.

The mushroom itself takes no HP.

## Bombs

| Bomb | Damage | Starts to flash | Explodes |
|---|---|---|---|
| normal (`itembomb`) | 10 | at once | after 1 second |
| small (`itemboms`) | 5 | after 1 second | after 2 seconds |

Touching a bomb sets it off right away. So does fire. Water puts it out.

## Bananas

Slipping on one costs 5 HP. A banana that was thrown is harmless for its first
3 seconds.

## Fire, water and ice

The three elemental ghosts hurt when they touch you:

| Element | Damage |
|---|---|
| Fire | 20 |
| Water | 10 |
| Ice | 10 |

Sucking one in fills the tank to 100, whatever was in it before. You can carry
one kind at a time; a new one replaces the old.

| Use | Costs | A full tank lasts |
|---|---|---|
| Steady spray, trigger fully pressed | 5 a second | 20 seconds |
| One big shot (press L until it clicks) | 10 | 9 or 10 shots |

A lightly pressed trigger uses less: the cost follows how far it is pressed. More on [the element meter](The-Element-Meter.md).

Where to find these ghosts, and how to call them, is on [its own page](Fire-Water-and-Ice.md).
What each element does to ghosts is on the [ordinary ghosts](Ordinary-Ghosts.md)
page. Hearts and the coin rule are under
[vacuum and damage](Vacuum-and-Damage.md).

**Where this comes from:** the parameter files `EnFiniteKinoko`,
`EnFiniteItemHeart`, `EnFinitePearl`, `EnFiniteRDiamond`, `EnNegativeItem`,
`AEnItemBomb`, `EnBanana` and each object's `mHitDamage`;
`EnFiniteItem_UpdateLife` (`0x800D11AC`), `AEnItemBomb_UpdateActive`
(`0x80110304`), `EnBanana_OnTouchPlayer` (`0x800DF628`),
`Player_ApplyHitDamage` (`0x800B9124`), `Player_GetMoveSpeed`,
`Player_UpdateVacuumMode` (`0x800B36B8`) and messages `0x13`, `0x2E`, `0x2F` and
`0x38` of `Player_HandleMessage` (`0x800AEEA8`). Read from the code. We
timed the hearts, pearls, gold diamonds, bananas, mushroom and both bombs in an
emulator, and
tried out everything listed for the mushroom except the vacuum, the elements and
the sounds; it all matched. The cost of the elements was measured later, for the element meter's page.
