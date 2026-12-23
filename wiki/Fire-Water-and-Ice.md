# Fire, water and ice

The three elemental ghosts are small spirits that live in flames, taps and ice. Sucked in,
they turn the vacuum into a flamethrower, a hose or a freezer. This page says where they
are and how to call them. What they do to other ghosts is on the
[ordinary ghosts](Ordinary-Ghosts.md#fire-water-and-ice) page, and the cost of using them
is on [items and hazards](Items-and-Hazards.md#fire-water-and-ice). What they do to Luigi himself is on
[Burning, soaked, frozen](Burning-Soaked-Frozen.md).

## First the medal

Without the right medal the flame is just a flame. Each medal lies in a
[chest](Chests-and-Furniture.md):

| Element | Medal | The game's name for the ghost |
|---|---|---|
| Fire | Mirror Room | `elfire` |
| Water | Kitchen | `elwater` |
| Ice | Tea Room | `elice` |

## How to call one

- **Use the vacuum on the source.** A third of a second is enough.
- **At many sources, standing close is enough.** The ghost comes by itself when Luigi is
  within 200 units. He runs that far in a third of a second.
- **One at a time.** A source sends the next ghost only after the last one is gone. There is
  no limit on how many you can fetch.
- **A lit room makes no difference.** Ordinary ghosts stay away from the light, but these
  still come.

Vacuuming also makes a fire [flare up](Fireplaces-and-Flames.md), with or without the medal.

## Where they are

| Element | Room | Source | Comes when Luigi is close |
|---|---|---|---|
| Fire | Butler's Room | candle | no |
| Fire | Mirror Room | torch | yes |
| Fire | Dining Room | two torches | yes |
| Fire | Graveyard | two torches | no |
| Fire | Sitting Room | flame on a table | no |
| Fire | Study | flame | no |
| Fire | Cold Storage | gas burner | yes |
| Fire | hallways 6, 31, 43 and 53 | flame high on the wall | no |
| Fire | place 60 (no name) | burning bowl | yes |
| Water | Kitchen | tap | yes |
| Water | Boneyard | tap | yes |
| Water | Bathroom (1F) | bath | yes |
| Water | Courtyard | fountain | no |
| Water | Sitting Room | by a shelf | yes |
| Water | Washroom (2F) | water tank | yes |
| Ice | Kitchen | fridge, once it is open | yes |
| Ice | [Boolossus's](Boolossus.md#ice) arena | one in front of each statue | yes |
| Ice | Tea Room | ice on a table | yes |
| Ice | Ceramics Studio | block of ice | yes |
| Ice | Pipe Room | barrel | yes |

- **Dry spots:** the bath in the Bathroom upstairs and 16 leaks in the Pipe Room run with
  water but send no ghost.
- **The flames in the hallways hang high.** We had to stand closer, about 110 units away.
  At two of the four we also had to tilt the nozzle.

## Turning a source off

By the code, the elements also work on the sources:

- **Water puts a flame out.** It burns again after 5 seconds, or at once if you use fire.
- **Ice freezes running water.** It stays frozen until you use fire on it. The [stream in the Pipe Room](The-Pipe-Room-Stream.md) is different:
  it stays frozen for good.

No ghost comes while the source is off.

## What was tested

In an emulator, with the USA version. We gave Luigi the medals directly and placed him in
front of each source.

- Every source in the table sent its ghost. The dry bath and 13 of the 16 leaks were tried
  and sent none.
- Without the medals nothing came anywhere, even with the vacuum running.
- With the light on, ghosts still came in the Mirror Room, Dining Room, Study, Kitchen,
  Boneyard, Bathroom (1F) and Ceramics Studio.
- The fridge sent nothing at first. After a few seconds of vacuuming in front of it, its
  ghost came. No button press was needed.

Putting out, freezing and relighting a source are read from the code.

**Where this comes from:** `generatorinfo` in `Map/map2.szp`;
`khGenElFire_ExecGenerate` (`0x8017DB58`), `khGenElIce_ExecGenerate` (`0x8017ECB0`) and
`khGenElWater_ExecGenerate` (`0x8017F760`); `EnemyGenerator_SpawnOne` (`0x800C25F0`);
`Player_RefreshPlayerData`, which reads the medals. The names of the sources follow the
furniture standing there, for example `reizo` (fridge), `torch` or `a_foun_1`.
