# Floors and walls

What you see and what Luigi bumps into are two different things. Every map has a
hidden mesh of plain triangles that says where the floors, walls and ceilings are.
The furniture and characters are handled separately. [How big the rooms are](How-Big-the-Rooms-Are.md) has its own page.

The mansion's mesh has 11,829 triangles: 3,248 floors, 8,141 walls and 440
ceilings. A triangle counts as a floor when it leans less than about 46 degrees.

## Staying fast

The mansion is divided into a grid of boxes, 256 units wide and deep and 512
high. Each box lists the triangles near it, so the game checks only a few of them.
A second list holds only the floors at or below the box, which gives a quick
answer to "what is under my feet?".

Each triangle also marks which of its edges stick out. The game ignores the other
edges, so Luigi does not catch on the seam between two flat pieces of floor.

## Walls that appear and disappear

Some triangles belong to groups that the game can switch on and off:

| Place | What changes |
|---|---|
| Guest Room | the shape of the room before and after its event |
| Storage Room | the room before and after [the wall moves](The-Storage-Room.md); the floor behind it is missing before |
| Observatory | three shapes: a closed room, then a ledge with a railing after the [telescope](Marios-Lost-Things.md), then the path to the star |
| Pipe Room | a barrier by the [stream](The-Pipe-Room-Stream.md), and one by the waterfall |

## Special floors

- **Ladders and stairs** are marked: 355 triangles in the mansion.
- **Footsteps:** each triangle has one of six sound types.
- **Ice:** 15 floor triangles in the Cold Storage and the Pipe Room. Luigi speeds up
  slowly there and [slides seven to ten times as far](When-Luigi-Stands-Still.md#the-ice)
  as on a normal floor.
- **[Upside-down tiles](Upside-Down-Tiles.md)** in the Tea Room and the Cellar are not part of the mesh. They are pieces of furniture.

## Japan and USA

Two spots in the mansion differ. The far wall of the Safari Room is 20 units
further out in Japan, and a small block at the Bottom of the Well is tall in the
USA but nearly flat in Japan.

**Details:** [format_mp.md](../docs/format_mp.md). `tools/formats/mp.py` turns the
mesh into an OBJ file.
