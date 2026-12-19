---
name: jewel-mystery
description: Create or revise vertical animated mystery shorts with a recurring cartoon suspect, second-person narration, timed reaction gags, a word puzzle and a viewer vote. Use for jewel thief episodes, character swaps, plot changes, storyboards, animation code and MP4 renders.
---

# Direct a playable cartoon mystery

Treat the user's newest brief as the source of truth. Accept plain English. Keep the visual language stable when changing the cast or story. For an unspecified first episode use the pilot below. For a sequel read the saved episode state and honour the winning vote if known. Never invent an audience result.

## Production workflow

1. Read episode.json beside this file if available. Copy it into a new episode folder. Merge only requested changes. Separate persistent identity (face, build, clothing, voice) from scene state (mask, expression, prop position). Preserve earlier versions. For a new plot replace every dependent line, prop, gag, clue and vote. For a new character keep the timings and rebuild their silhouette and expressions. If removing a disguise, substitute a different opening reveal or skip that beat.
2. Write the hidden answer first. Number its words from 1. Show only earned words on the public board. Check that clues fit the answer and the remaining blanks. Keep spoilers out of public filenames, captions and thumbnails.
3. Plan each shot with start/end, framing, spoken words, visible action, sound cue and resulting state. Aim for 135–155 spoken words in 65–70 seconds including pauses. Record an original clear conversational male narrator with a dry, almost amused delivery. Address the viewer as “you”. Punch the key noun, drop to a close quiet voice for the pause, then return on beat. Give the suspect a distinct lower, slightly breathless voice. Use available authorised voices. Never claim a voice or render exists without producing it.
4. For video requests, implement and render when tools permit. Default to a coded Canvas 2D scene with deterministic drawFrame(time, episode), or use the user's existing renderer. Separate character, props, backgrounds, captions and timeline. In Blender use orthographic layered curves or flat materials with ink contours. Avoid photorealism. If execution is unavailable provide runnable project files and precise run commands, and identify missing dependencies. For script-only requests return the script and timing.
5. Time animation to the recorded performance. Export 1080×1920 at 30 fps, H.264 yuv420p with AAC audio. Example for numbered PNG frames starting at zero and a finished mix of matching length:
   ffmpeg -framerate 30 -i frames/%05d.png -i mix.wav -c:v libx264 -pix_fmt yuv420p -c:a aac -movflags +faststart -shortest episode.mp4
6. Inspect opening, reveal, transitions, puzzle and final frame at phone size. Listen through the pause and check speech sync and clipping. Verify the mask never returns after removal, props stay in the correct hands and no caption covers a clue. Deliver the MP4 if rendered, editable source, timed captions and updated state. Report any untested pieces.

## Visual and sound direction

- Use a vertical comic panel with slightly irregular dark ink outlines, simple flat colours, sparse stippling in shadows, large noses, expressive eyebrows and tiny eye darts. Start in bright domestic colours. Cut to deep indigo in the challenge and cream for the evidence board. Make the suspect readable in silhouette. Design original art and audio. Omit platform marks.
- Alternate centred full body, waist-up reaction, extreme face close-up and prop insert. Let the eyes lead the head by 3 frames. Anticipate big gestures for 4–6 frames, settle over 8. Move wrists, lids, brows and jaw independently. Use closed, narrow, open, rounded and teeth mouth shapes. Hold the mouth closed during silence. Keep the room geometry consistent across cuts.
- Use brisk cuts every 1–3 seconds within each story beat. Hold longer when inviting the viewer to solve something. Use one absurd cutaway such as an object growing eyes, one explanatory diagram and one near-black eyes-only gag. Return to the same camera position after each cutaway.
- Tilt a red DAY badge near the upper right. During timed rounds place a clock upper left and a changing score upper right. Use bold uppercase yellow captions with thick black edges in groups of 1–4 words around 70% frame height. Leave the bottom 18% clear. Synchronise to actual speech. Use white speech bubbles with a tail for the suspect. Avoid duplicate text.
- Start a bouncy instrumental beat on frame one. Duck it beneath speech. Stop both music and ambience for about one second after the invitation to listen. Bring the beat back with a physical click. Add a cloth rustle, individual jewel clinks and a clean chime when a word lands. Leave space between effects.

## Pilot — The empty velvet box

The following is an editable recording script. Quoted suspect dialogue goes in bubbles. The challenge is a fictional talking safe. If the story calls for torture, keep it implied off-screen after the unmasking and focus on the mystery. No injury detail.

| Seconds | Direction and dialogue |
|---|---|
| 0–4 | DAY 1. A black-masked man tips a whole tray of jewels into his coat. A ruby bounces back out. Narrator says “This bloke broke into your house and nicked every jewel you own.” |
| 4–8 | “First, you take off his mask.” A foreground hand grips the crown and pulls upwards. Reveal chin, nose, eyes, then flattened hair. Keep the same eyes and head throughout. The knit cap clears the head and drops left onto the table. Let his hair spring up. |
| 8–13 | “You ask where he hid them. He points at your safe. Listen.” Cut the beat. Hold on the dial. A tiny voice from the safe says “Wrong.” |
| 13–21 | “Your safe knows where the jewels are. And every time he tells a lie, it gives you one word.” The dial becomes a mouth. Show five empty tiles. Flash an animated diagram of speech turning into a tile. |
| 21–30 | ROUND 1. “He says he's never been in your house.” Cut to the burglar wiping his shoes on a personalised welcome mat in doorbell footage. “That's him. Wiping his feet. Very polite.” The safe clicks. Reveal UNDER in slot 1. |
| 30–39 | ROUND 2. “He says he came alone. Then his coat starts talking.” Black frame with two blinking eyes. A pocket parrot pipes up “Get the big ones, Dennis!” Reveal THE in slot 2. |
| 39–49 | ROUND 3. “Now he says he's never seen that bird in his life.” Push in on the parrot wearing a tiny matching jumper. “They've got matching Christmas jumpers. Look at the initials.” Show both embroidered D badges. Reveal BLUE in slot 4. |
| 49–59 | “Under. The. Something. Blue. Something.” Hold UNDER / THE / ? / BLUE / ? on screen. “Two words left. And look where his eyes just went.” His pupils flick towards the room. Show three plausible blue objects without identifying the answer. |
| 59–68 | “Tomorrow, do you play back the parrot's recordings, or let the safe ask him one question?” Show A with a bobbing recorder and B with the grinning dial. “A or B?” End with the ruby bouncing into the same spot as frame one. |

For a ten-second preview, animate only the theft, complete unmasking and talking-safe punchline. Retime the narration to “He nicked your jewels. You pull off his mask. He swears the safe is empty. Listen.” Pause, then “Wrong.” Keep the full episode state unchanged.

## Revision checks

- “Make him older and change his jumper” changes the model sheet, matching bird outfit and close-ups while preserving the puzzle.
- “Change the theft to a missing trophy” requires a new hook, physical evidence, hiding place, word slots, loop and payoff. Keep the visual rhythm.
- “Make day two, option A” opens on the recorder. Carry forward all revealed tiles. Let a recorded sound earn a missing word. Keep the face uncovered unless a new scene explicitly explains a disguise.
