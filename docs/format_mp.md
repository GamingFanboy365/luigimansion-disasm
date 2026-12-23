# Collision format (`col.mp`)

Decoder: [`tools/formats/mp.py`](../tools/formats/mp.py) (`info`, `obj`, `floor`,
`check`). The asset extractor writes every collision file as an OBJ mesh.

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are for the USA version.

Each map archive `Map/mapN.szp` holds one `col.mp`: the invisible floors, walls
and ceilings of the map, as triangles. All 14 parse, with 18,449 triangles in
total. The drawn room models are separate files and are not used for collision.

## Layout

Big endian; offsets count from the start of the file.

| Offset | Type | Meaning |
|---|---|---|
| +00 | f32[3] | size of a grid cell: 256, 512, 256 (`map8`: 256, 512, 512) |
| +0C | f32[3] | grid origin |
| +18 | f32[3] | grid extent |
| +24 | u32 | vertices, f32[3] each |
| +28 | u32 | unit vectors, f32[3] each (normals and edge normals) |
| +2C | u32 | polygons, 0x18 bytes each |
| +30 | u32 | polygon lists: u16 numbers, each list ends with `FFFF`; list 0 is empty |
| +34 | u32 | search tree (only `map8` has one) |
| +38 | u32 | grid cells, two u32 each |
| +3C | u32 | trailer |

**Grid.** The number of cells per axis is `int(extent / cell) + 1`, and a cell's
number is `x + dimX * (y + dimY * z)`. Its two words are indices into the polygon
lists: first all polygons near the cell, then only the floors. The floor list
also holds the floors below the cell. The first list also takes polygons up to
about 98 units outside the cell.

### Polygon

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16[3] | vertices v0, v1, v2 |
| +06 | u16 | normal |
| +08 | u16[3] | outward normals of the edges v0-v1, v2-v0 and v1-v2 |
| +0E | u16 | floors only: a copy of one of the edge normals; 0 otherwise |
| +10 | f32 | distance of the third edge from v0 along its normal |
| +14 | u16 | group mask |
| +16 | u16 | convex edges, bits 0 to 2 in the order above |

- A point `p` in the plane is inside the triangle when `dot(p - v0, edge normal)`
  is at most 0, 0 and the distance at +10.
- A polygon is a **floor** when its normal's y is above 0.7 (`804D2D44`), a
  **ceiling** when it is below -0.7, and a **wall** otherwise.
- A convex bit is set when the surface bends outward at that edge.
  `MapColQuery_SphereVsTriangleEdges` skips edges whose bit is clear, so a
  character does not catch on the seam between two flat triangles. A few edges
  (tens among thousands) do not follow this rule.

## Groups: walls that come and go

`MapCol_Instance` +8 holds the active group bits. A polygon counts only when its
mask shares a bit with them. `8000` is always on. `MapCol_SetMaskBit` and
`MapCol_ClearMaskBit` switch the others; `GameWorld_InitMapColGroups` sets them
up from the script flags when the mansion loads.

| Mask | Triangles | Place in the mansion (map 2) | Active |
|---|---|---|---|
| `8000` | 10,923 | everything else | always |
| `0001` / `0002` | 74 / 70 | room 28, Guest Room | before / after event 25 (flag `12`) |
| `0004` / `0008` | 68 / 76 | room 14, Storage Room | before / after event 35 (flag `29`) |
| `0040` | 82 | Observatory, closed room | before flag `31` |
| `0010` | 165 | Observatory with the railed ledge; its floor already covers the star field | after flag `31`, until `32` |
| `0020` | 355 | Observatory and the star path, walled in on both sides | after flag `32` |
| `0080` | 12 | by the river in room 66, Pipe Room | until flag `40` |
| `0100` | 4 | by the cascade near room 66 | until flag `3F` |

## Surface tables

Polygon number N belongs to row N of two JMP tables in the same archive:

| Table | Column | Meaning |
|---|---|---|
| `polygoninfo` | `hashigo` ("ladder") | ladders and stairs: 355 polygons in the mansion |
| | `poly_material` | 1 on 15 floor polygons around the Cold Storage and the Pipe Room; see below |
| | `ignore_pointer` | not traced |
| `soundpolygoninfo` | `sound_material` | which footstep sounds to use, 0 to 5 |
| | `sound_echo_switch` | not traced |

`poly_material` 1 sets the player byte +134D (`Player_UpdateFrameStatus`). With
it set, `Player_GetMoveSpeed`, `Player_UpdateMoveVelocity` and
`Player_UpdateBodyRotation` use other constants. The same polygons carry
`sound_material` 5. It is ice: in an emulator Luigi slid 180 to 275 units on these
polygons after the stick was released, against about 26 on a normal floor.

`mp.py obj FILE OUT --info polygoninfo` gives the ladder polygons their own
material. `map8` has an older `polygoninfo` with other columns and no
`soundpolygoninfo`.

## Where the game reads it

| Address | Function | Role |
|---|---|---|
| `800BBD54` | `MapCol_GetGridCell` | position to grid cell |
| `800BBBE0` | `MapCol_GetCellPolyList` | polygon list of a cell |
| `800BBC44` | `MapCol_GetCellFloorPolyList` | floor list of a cell |
| `8005E550` | `MapColTri_LoadFromPolygon` | unpacks one polygon |
| `800BCF38` | `MapColQuery_CheckLine` | line against the map, for shots and the camera |
| `800BD560` | `MapColQuery_LineVsPolygon` | line against one polygon |
| `800BDB0C` | `MapColQuery_SphereVsTriangleEdges` | sphere against the convex edges |
| `80037550` | `GameWorld_InitMapColGroups` | switches the groups when the mansion loads |

## Parts no code reads

- **The tree at +34** of `map8`: 1,195 nodes of 16 bytes {u16 normal, u16 0, f32
  distance, u32 polygon list, s16 child, s16 child}. Its 598 leaves reach all 792
  polygons. It looks like an earlier way to search the map; the other files have
  the grid only.
- **The floor vector at +0E** is loaded by `MapColTri_LoadFromPolygon`, but its
  only caller, `MapCol_GetCeilingHeight`, does not use it.
- **The trailer at +3C** is lines of `FF FF 0A` padded with `@`. Its meaning is
  unknown.

## How it was checked

`mp.py check` recomputes every polygon's normal, edge normals, distance and floor
vector from its vertices and tests the grid lists. It finds no problem in the 14
USA files or the 14 Japanese ones, and reports files damaged on purpose. The game's
own result has not been compared point by point in an emulator.

## Japan and USA

13 of the 14 files are identical. `map2` differs in 101 triangles, in two rooms;
see [version_differences.md](version_differences.md).
