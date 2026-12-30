# YOINKIMALS (prototype 0.2.0)

VR horror-comedy. You are a stitched toy sloth with pull-off arms, locked in a toy factory with HIM.
He yoinks your arms and wears them. Yoink them all back, then rip out his heart. You have 5 minutes.

You start in a safe room he can't enter. Learn to move, practise on wooden HIM, then pull the red handle when you're ready.
Bring gold ducks home to the Toy Bank for coins. Each win starts a harder shift.

One factory, one player, one monster. Made with Godot 4.5.1.

## Put it on your Quest 2

You need Developer Mode on, a USB cable, and a computer.

1. On the computer, install **SideQuest (Advanced Installer)** from sidequestvr.com.
2. Plug the headset in. Put it on and press **Allow** when it asks about USB debugging.
3. The dot in SideQuest's top left turns green. Click the **Install APK** button (box with a down arrow) and pick `YOINKIMALS.apk`.
4. In the headset: **App Library > filter at the top > Unknown Sources > YOINKIMALS**.
5. Say yes to the microphone. It only moves your mouth, makes loud screams attract him, and plays your voice out of an arm he stole. Nothing is recorded or sent.

Clear about 2 x 2 metres. You will be swinging your arms.

## Quest controls

| Do this | To |
|---|---|
| Slap the floor once, hand swinging behind you | Fly forward about 4 m |
| Slap again while moving | Go faster |
| Push off walls | Bounce away |
| Slam both hands down | Jump |
| Hold **grip** on rails, shelves, pipes, ladders, blocks | Climb |
| Hold **grip** on a loose arm | Pick it up. Let go while swinging to throw |
| Hold an arm against your empty shoulder | Snap it on |
| **Grip** an arm on HIM and pull hard | Yoink |
| **Grip** the heart (when he has no arms left) and pull | Win |
| **Grip** your own shoulder and pull | Take your own arm off |
| Right stick left / right | Turn 45 degrees |
| No arms: **trigger** or **A / X** | Hop. Touch any loose arm to snap it on |
| **Grip** / **trigger** / touch the **buttons or stick** | Bend outer finger / inner finger / thumb |
| Hold **B + Y** | Restart |
| Click left stick | Speed / debug numbers |

## Computer controls

`YOINKIMALS.exe`, or open this folder in Godot 4.5.1 and press play. The mouse and keyboard steer pretend controllers, so it runs the same game code as VR.

| Key | Does |
|---|---|
| WASD | Push along with your hands |
| Mouse | Look |
| Left / right mouse (hold) | Reach and grab with that hand |
| E | Pull. When holding an arm: bring it to your other shoulder |
| F | Throw |
| Space | Jump (hop with no arms) |
| R | Restart |
| V | Pretend to talk |
| H | Hide the help text |
| F1 | Debug panel: reset, spawn arms, detach / restore arms, move monster, AI on/off, collision shapes, ranges |
| F3 | FPS, frame time, draw calls, triangles, physics objects, monster state, mic |

## Rules

- He sleeps until you make noise near him or 25 seconds pass outside. When he spots you he roars for a second before he runs.
- He can't see, hear or grab you in the safe room. The timer only starts when the door opens.
- Coins: small duck 5, big duck in his lair 15, an arm he stole 8, his heart 25. Spend them on a spare arm (10), a decoy duck he chases (5) or a new color (15). Coins, color, shift and best time are saved.
- Shift 1: he has 2 stolen arms. One more each shift, up to 5, and he gets faster.
- Each arm makes him reach further and move a bit faster. Max 6.
- Caught = he takes one arm, then you get 3 seconds to run. Caught with no arms = you lose.
- Arms he wears for 40 seconds go rotten. A rotten arm makes you stronger. Wear two and you turn into him: you have 25 seconds to pull one off.
- He hears hard slaps, thrown arms and shouting. Throw an arm to distract him, but he will put it on.
- Bins, the vent and crates really block his sight. He checks hiding spots near where he lost you.
- Sitting up high does not make you safe. He shakes you down.

## Tested, and not tested

Run the checks: `tests/run_tests.sh <godot>` (71 gameplay checks) and `tests/vr_check.sh <godot>`.

| | |
|---|---|
| Two arms at start, floor push, wall push, climbing | passes automatic test |
| Catch takes one arm, one-arm movement, no-arm hopping | passes automatic test |
| Pick up, throw, snap on, yoink from monster | passes automatic test |
| Reach grows per arm, heart, win, lose, restart | passes automatic test |
| Safe room, practice, door, bank, shop, decoy, one-slap movement | passes automatic test |
| Sight, hiding, hearing, bait, searching, shaking you down | passes automatic test |
| Five minutes of random input without breaking | passes automatic test |
| Starts in VR, tracks head and hands | passes on a **simulated** headset |
| APK installs, runs, hits 72 FPS on a real Quest 2 | **NOT TESTED** |
| Arm-swing feel, hand angle, motion comfort, difficulty | **NOT TESTED by a person** |
| Real microphone, sound volume and sound balance | **NOT TESTED** |

## Known limits

- Single player. The round, arm and monster code is separate from the player code so more players can be added, but there is no networking.
- Quest speed is unknown. The view draws roughly 190,000 triangles in about 50 draw calls per frame.
- The mirror shows only you, not the monster or the room.

## Tuning

Every gameplay number is in `src/core/tuning.gd`: `PUSH_BOOST` and `MAX_LAUNCH` for how far pushes throw you, `CHASE_SPEED` for how scary he is.

## Folders

`src/core` game rules, input, sound. `src/player` movement and grabbing. `src/monster` the AI. `src/systems` arms and voice. `src/factory` the room. `src/ui` debug. `tools` scripts that generate every model (`node build_characters.mjs`, `node build_factory.mjs`). Models are original. Photos of old factories were used only as visual reference and are not included. Sounds made with ElevenLabs.

Build the APK: `godot --headless --install-android-build-template --export-debug Quest build/YOINKIMALS.apk`
