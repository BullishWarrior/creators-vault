# YOINKIMALS (prototype 0.3.1)

VR horror-comedy. You are a stitched toy sloth with pull-off arms. **Arms are your life. Don't lose them all.**

You spawn in a lobby with three pedestals. Pull the arm off one to play:

| Pedestal | What you do | How you win |
|---|---|---|
| **BE HIM** | You are the monster. Rip the arms off three sloths | Take all 6 in 2 minutes |
| ...every other time | He hunts **you** instead | Still have an arm after 2 minutes, or rip his arms off and pull out his heart |
| **ARM FIGHT** | You against three sloths. Rip their arms off | Be the last with an arm, or have the most after 90 seconds |
| **DON'T DROP** | Cross the platforms or the bars. A grinder follows you | Touch the green lamp. Touch the floor and you lose |

Lose your last arm and you get a few seconds (8, then 6, then 4) to hop onto another one.

The other players are bots. There is no online play yet. Made with Godot 4.5.1.

## Put it on your Quest 2

You need Developer Mode on, a USB cable, and a computer.

1. On the computer, install **SideQuest (Advanced Installer)** from sidequestvr.com.
2. Plug the headset in. Put it on and press **Allow** when it asks about USB debugging.
3. The dot in SideQuest's top left turns green. Click the **Install APK** button (box with a down arrow) and pick `YOINKIMALS.apk`.
4. In the headset: **App Library > filter at the top > Unknown Sources > YOINKIMALS**.
5. Say yes to the microphone. It only moves your mouth, makes him hear loud screams, and plays your voice out of an arm he stole. Nothing is recorded or sent.

Clear about 2 x 2 metres. You will be swinging your arms.

## Quest controls

| Do this | To |
|---|---|
| **Left stick** | Walk where you look (switch it off on the desk) |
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
| Right stick left / right | Turn (change how on the desk) |
| No arms: **trigger** or **A / X** | Hop. Touch any loose arm to snap it on |
| **Grip** / **trigger** / touch the **buttons or stick** | Bend outer finger / inner finger / thumb |
| Hold **B + Y** | Back to the lobby |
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
| R | Back to the lobby |
| V | Pretend to talk |
| H | Hide the help text |
| F1 | Debug panel: reset, spawn arms, detach / restore arms, move monster, AI on/off, collision shapes, ranges |
| F3 | FPS, frame time, draw calls, triangles, physics objects, monster state, mic |

## In the lobby

- **Wooden dummy**: practise the yoink. His arm grows back.
- **Settings desk** (right wall): stick walking, turning, hand height, big jumps, volume, spooky noise, mic, his speed, controller buzz, all normal.
- **Color levers** (by the mirror): red, green and blue, 0 to 9 each. Your color is a 3 digit code. Arms you take from others keep their color.
- **Free toys**: a spare arm or a quacking duck. Throw things in the honk box.

## Rules

- He hunts you: he sleeps for the first 5 seconds. Every 30 seconds he smells where you are. He hears hard slaps, thrown arms and shouting.
- Each arm he wears makes him reach further. Caught = he takes one arm, then you get 3 seconds to run.
- Bins, the vent and crates really block his sight. Sitting up high does not make you safe. He shakes you down.
- Arm fight: nobody can touch you for 5 seconds, and only one bot goes for you at a time. Loose arms pop after 10 seconds.
- Coins, the shop, shifts and rotten arms are switched off for now. Old coins stay saved.

## Tested, and not tested

Run the checks: `tests/run_tests.sh <godot>` (147 gameplay checks) and `tests/vr_check.sh <godot>`.

| | |
|---|---|
| Moving, stick walking, climbing, losing and snapping on arms, sight, hearing, searching | passes automatic test |
| All four games: start, win, lose, draw, back to the lobby | passes automatic test |
| Bots stay on the map, fight, flee, race, never cheat arms into the game | passes automatic test |
| Every jump in DON'T DROP can be made | passes automatic test |
| Desk buttons, color levers, saved settings | passes automatic test |
| Random input for minutes without breaking | passes automatic test |
| Starts in VR, tracks head and hands | passes on a **simulated** headset |
| APK installs, runs, hits 72 FPS on a real Quest 2 | **NOT TESTED** for this version (0.2.0 ran at 90 on one Quest 2) |
| Arm-swing feel, hand angle, motion comfort (being HIM, the crossing), difficulty | **NOT TESTED by a person** |
| Real microphone, sound volume and sound balance | **NOT TESTED** |

## Known limits

- Rare crash: in hours of sped-up test play the engine's sound thread crashed three times. It never happened at normal speed in 340,000 sounds. The game now never cuts a sound short, which should make it rarer still.
- Single player with bots. There is no networking, so no lobby switching or muting players yet.
- The busiest view draws roughly 190,000 triangles in about 50 draw calls per frame.
- The mirror shows only you, not the monster or the room.

## Tuning

Every gameplay number is in `src/core/tuning.gd`: `PUSH_BOOST` and `MAX_LAUNCH` for how far pushes throw you, `CHASE_SPEED` for how scary he is.

## Folders

`src/core` game rules, input, sound. `src/player` movement and grabbing. `src/monster` the AI. `src/systems` arms and voice. `src/factory` the room. `src/ui` debug. `tools` scripts that generate every model (`node build_characters.mjs`, `node build_factory.mjs`). Models are original. Photos of old factories were used only as visual reference and are not included. Sounds made with ElevenLabs.

Build the APK: `godot --headless --install-android-build-template --export-debug Quest build/YOINKIMALS.apk`
