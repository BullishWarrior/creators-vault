# The Bellhop: hotel horror kit

An original Roblox horror map, monster and prop kit made in Blender. 1 Blender unit = 1 stud.

| Piece | Details |
| --- | --- |
| Map | 35 rooms and halls, about 224 x 212 studs, laid out as a figure-eight loop |
| Bellhop | 9.3 studs tall, about 12,400 triangles, skinned skeleton, opening bell jaw |
| Animations | Idle, Walk, Chase, Dance (the fly swat, a 0.8 second loop), GetLow (6.4 second loop), Freestyle (16 second loop: swat, sky reach, spin, OK sign, fist pumps, kicks, get low), Catch, Bow (30 fps) |
| Props | 60 models, reused 557 times |

## Status
- **Checked here:** every room except the sealed secret room can be reached by a player and by the Bellhop, no furniture blocks a door, and the assembly script places everything correctly in a simulated Roblox.
- **Not checked:** nothing has been imported into Roblox Studio yet. Texture import, the animated rig and performance on phones need testing there.
- **Story:** `roblox/story/` has a playable three-part story (scripts, dialogue, votes, monster AI). It runs from start to end in a simulated Roblox, not yet in Studio.
- **Not made yet:** sounds and menus.

## Put it in Roblox Studio
1. Open a new, empty Baseplate and delete the baseplate and its spawn.
2. Import `export/HotelShell.glb` and `export/HotelProps.glb` with **File > Import 3D**. Keep the pieces separate (do not merge meshes). They should appear in Workspace as `HotelShell` and `HotelProps`; rename them if not.
3. In ServerStorage add two ModuleScripts: `HotelLayout` and `AssembleHotel`. Paste in the matching files from `roblox/`.
4. In the command bar run: `require(game.ServerStorage.AssembleHotel)()`
5. A finished `Hotel` model appears. The script corrects import scale and rotation by itself.
6. Import `export/bellhop/Bellhop.fbx`, then import each `Anim_*.fbx` as an animation for that rig. He should be 9.3 studs tall.

## Tags for scripts (CollectionService)
`Hotel_door`, `Hotel_locked`, `Hotel_search` (drawers), `Hotel_hide`, `Hotel_pickup`, `Hotel_goal` (bell pedestal), `HotelLight` (switch off for the blackout). Doors already pivot on their hinge.

## Story
Three parts, each ending with a vote that changes what happens next. All words, places and numbers are in `roblox/story/StoryConfig.lua`.

| Part | What happens | Vote |
| --- | --- | --- |
| 1. The Mirror | The factory shuts, the family moves into the hotel. On night 4 Poppy sees the Bellhop dancing in the mirror. | Look in the mirror (clue, he hears better) or stay in bed (extra life) |
| 2. He Dances First | He listens to them talk, every way out is locked, Ms. Vesper explains. Find 2 bell pieces. Theo gets eaten. | Go back for the camera (see him through walls, he is faster) or leave it (he hears less) |
| 3. Last Dance | Find the other 3 pieces and ring the bell. Dad dances to hold him back. The rest reach the lift. | Go inside or get back in the car (two cliffhangers) |

He always dances for 3 seconds before he eats: break his line of sight or get away in time.

To install it, follow `roblox/story/PC_PROMPT.md`. Characters: `export/Cast.glb`, rebuilt with `python characters.py export - 0 0 0 ../textures/faces`.

## Planned game loop
1. Leave the elevator and find five pieces of the Master Bell: Base (Room 103), Clapper (Room 110), Spring (Laundry), Button (Kitchen), Dome (Boiler Room).
2. The Bellhop hears running and doors. Hide in wardrobes, under beds or in laundry carts.
3. Rebuild the bell in the lobby. It rings, the power dies and he gets faster.
4. Get back to the working elevator before it leaves.
5. A rare catch makes him dance instead. The rarest gives a key to the secret room.

## Rebuild
Needs Python 3.13 and `pip install bpy`. In `source/`: `python hotel.py build`, `python bellhop.py build`, `python export.py`.
