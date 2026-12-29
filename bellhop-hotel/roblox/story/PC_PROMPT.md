Paste everything below into Claude on the PC, in the chat connected to Roblox Studio.

---

Add my 3-part story to my Roblox horror game. Do every step you can without me and test it in Studio.

**Get the files:** repo `BullishWarrior/creators-vault`, branch `claude/loving-heisenberg-7wwghy`, folder `bellhop-hotel`. The story is in `roblox/story/`, the characters are in `export/Cast.glb`.

**First**
1. Save a backup copy of my place (File > Save to File). Work in the copy. Don't publish.
2. Look at my game: the hotel, the monster, his chase and dance, hiding, bell pieces, UI and sprinting. Tell me in a short list what already exists.

**Install**
- ReplicatedStorage: ModuleScript `StoryConfig`
- ServerStorage: ModuleScripts `BuildTown`, `AssembleCast`, `CastLayout`
- ServerScriptService: Script `StoryServer`
- StarterPlayerScripts: LocalScript `StoryClient`
- Import `export/Cast.glb` (keep the meshes separate), name it `Cast` in Workspace, then run `require(game.ServerStorage.AssembleCast)()` once. It should make `ServerStorage.StoryCast` with 6 characters.
- Put a copy of my monster in ServerStorage and set `MonsterName` in `StoryConfig`. Fill in `Anim` and `Sound` with the ids my game already uses. Don't use copyrighted songs.

**Make it fit my game**
- `StoryServer` expects `Workspace.Hotel` made by `AssembleHotel`, with the CollectionService tags `Hotel_door`, `Hotel_hide`, `Hotel_pickup`, `Hotel_goal` and `HotelLight`. If my hotel is different, add the tags and fix the positions in `StoryConfig.Spots` and `Patrol`.
- My game must have only ONE monster AI, ONE hiding system, ONE sprint script and ONE bell-piece system running. Where mine and the story's do the same job, keep the better one, connect it and turn the other off. Tell me which you picked.

**Test, using screenshots you actually look at**
- Set `StartPart` to 1, 2 and 3 and play each part to the end. Put it back to 1 after.
- Try both choices in all three votes, and let the monster catch you until the lives run out.
- Mirror scene: his face must show in the mirror. When Poppy turns around his back is to her, then only his neck turns toward her. If his neck twists the wrong way, fix the axis in `StoryClient`.
- Check that every cutscene camera shows the right thing and isn't inside a wall, that characters face the right way with their feet on the floor, and that he doesn't get stuck on doors.
- Test with 2 players, and once with the phone emulator.

Fix what's broken. Then tell me what works, what you changed, and what's still weak. Don't say something works unless you saw it work.
