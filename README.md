# Building Better Games

A practical guide to planning, building, and polishing games. This guide focuses on clear gameplay, useful UI, readable visual effects, good sound, and testing. Tool recommendations assume Roblox development, with optional tools for other workflows.

## Recommended tools

| Job | Recommended tool | What it is useful for |
| --- | --- | --- |
| Build, script, and test Roblox games | [Roblox Studio](https://create.roblox.com/) | World building, Luau scripting, UI, device emulation, play tests, and performance tools. |
| Learn Roblox APIs and platform rules | [Roblox Creator Hub](https://create.roblox.com/docs) | Official Luau, Studio, design, publishing, and safety documentation. |
| Plan UI and make screen mockups | [Figma](https://www.figma.com/) | Layouts, reusable components, clickable prototypes, and feedback before scripting the interface. |
| Make 3D models and animations | [Blender](https://www.blender.org/) | Modeling, UVs, simple animation, and exporting assets for a game engine. |
| Edit raster art and textures | [Krita](https://krita.org/) | Drawing icons, textures, paintovers, and transparent PNG assets. |
| Edit and check audio | [Audacity](https://www.audacityteam.org/) | Trimming recordings, fades, cleanup, and balancing sound assets. |
| Track code and project history | [Git](https://git-scm.com/) with [GitHub Desktop](https://desktop.github.com/) | Change history and backups for local project files. Optional for projects kept entirely in Studio. |
| Edit code outside Studio | [Visual Studio Code](https://code.visualstudio.com/) | Optional code editor. For Roblox projects, pair it with [Rojo](https://rojo.space/) only if you want a file-based workflow and know how to sync it safely with Studio. |

Use official download pages for apps and check plugin permissions before installing. Start with Studio and Creator Hub; add art and audio tools when the project needs them. A long list of tools does not make a game better by itself.

## Start with the player experience

Before building, write down:

- **The core action:** what the player does most often.
- **The goal:** what counts as success in a round or session.
- **The challenge:** what makes reaching the goal interesting.
- **The reward:** what the player earns, unlocks, or learns.
- **The audience and device:** who is playing, and whether they use keyboard, controller, or touch.

Make a small playable version of that loop first. Add extra systems only when they make the main experience clearer or more enjoyable.

## Build a readable game loop

A strong loop gives players a clear sequence of actions:

1. Show what is happening and what the player can do.
2. Let the player act with quick, predictable controls.
3. Give clear feedback when an action succeeds, fails, or is unavailable.
4. Show the result and reward.
5. Help the player understand what happens next.

Keep rules consistent. Explain new mechanics when they first matter, and make important goals visible during play.

## Design useful UI

Use Figma to sketch and review important screens before implementing them in Studio. Then build and test the real interface in Studio, because mockups cannot reveal every input, scaling, or safe-area issue.

- Put the most important information where players can find it quickly: objective, timer, score, health, and available actions.
- Give each screen a clear hierarchy: heading, main content, secondary details, then actions.
- Use consistent spacing, alignment, colors, typography, and button styles.
- Make primary actions stand out; make unavailable actions visibly different from ready ones.
- Use short labels and familiar icons. Do not rely on color alone to communicate meaning.
- Keep text readable and controls large enough to tap.
- Respect device safe areas and check narrow, short, and wide screens.
- Avoid opening several panels at once or covering controls players need during gameplay.
- Add motion to clarify a change or guide attention; keep it brief and allow reduced motion where practical.

Build one polished example of a panel, button, or card, then reuse its rules so the interface feels consistent.

## Make VFX communicate

Build simple effects in Studio first using emitters, trails, beams, highlights, lights, and tweens. Use Blender for custom meshes or animated assets when built-in parts and effects are not enough.

- Match the effect to the action: use impact for hits, a trail for movement, and a glow or pulse for something ready or important.
- Make effects readable from the player's camera distance and against the environment.
- Keep colors and shapes consistent for the same kinds of events.
- Use a clear timing pattern: anticipation, action, then a short finish.
- Keep effects brief and limit particles, lights, and screen shake when many events can happen together.
- Make sure effects do not hide opponents, objectives, UI, or accessibility cues.
- Test effects on lower-performance devices and in busy scenes.

## Use SFX and music with purpose

Use Audacity to trim and clean audio when needed, then import appropriately licensed sound into Studio and adjust playback there. For music and sound effects, use audio you made, have permission to use, or can verify is licensed for your use.

- Give important actions distinct, short sounds.
- Reserve the loudest or most unique sounds for the most important events.
- Avoid stacking repeated sounds until they become tiring; add cooldowns or vary pitch slightly.
- Keep music, ambience, effects, and UI sounds at sensible levels relative to one another.
- Let players adjust or mute audio categories when possible.
- Check that sounds trigger at the right time and are not cut off, delayed, or played twice.

## Build a world that guides players

- Make paths, landmarks, hazards, and goals easy to distinguish.
- Use lighting and color to create mood while preserving visibility.
- Add decoration where it supports the setting or helps orientation.
- Keep play spaces fair: check sightlines, collision, spawn safety, and travel time.
- Optimize scenery and effects so the game remains responsive.
- Make simple props in Studio; use Blender for custom models that add enough value to justify the extra asset workflow.

## Structure systems clearly

Keep ownership of gameplay rules on the server when using a client-server game. Clients can handle presentation and input, while the server checks important actions and updates shared results.

- Give each script or system a clear responsibility.
- Use clear names for scripts, events, attributes, and UI elements.
- Keep shared data and game rules in predictable locations.
- Validate player requests on the server, especially for rewards, purchases, damage, and scoring.
- Remove or disable replaced systems so old and new scripts do not both respond.
- Back up working versions before large changes. Git is useful for local code and assets; use Studio's collaboration and version history for Studio work.

## Test, observe, and improve

- Test the full player journey, including joining, learning controls, playing, finishing, and starting again.
- Check keyboard, controller, and touch input as relevant.
- Test UI at multiple screen sizes and safe-area settings with Studio's device emulation tools.
- Use Studio's Output, Script Analysis, and performance tools to find errors and slowdowns.
- Watch for confusing rules, dead time, repeated sounds, effects that obscure play, and moments without useful feedback.
- Fix errors and performance problems before adding more content.
- Change one major thing at a time, then compare the result with the previous version.
- Keep a short changelog with what changed and what still needs checking.

## Quick quality check

Before calling a feature done, ask:

- Can a new player tell what to do?
- Does the input feel responsive and predictable?
- Does the game clearly show what happened?
- Are UI, VFX, and SFX helping the same moment feel understandable?
- Can players see and hear important information without overload?
- Does it work on the target devices and screen sizes?
- Have the change and its edge cases been tested in the running game?

---

For a practical software setup checklist, see [INSTALL.md](INSTALL.md).
