---
name: jewel-director
description: Make serial animated confession mysteries in which a fictional adult culprit hides a pet or valuables and gradually reveals the location across multiple vertical shorts. Use for new episodes, changes to the suspect or plot, voice direction, animation code and rendering.
---

# One ordeal, one confession, one word per episode

Read direction.md, pilot.md and episode.json before production. Follow the illustrated example for style. The user's jewel-day1.mp4 is a failed draft. Do not revive its talking safe, parrot, quiz rounds, bobblehead proportions or automatic clues.

## The series contract

The audience is looking for something stolen. The same culprit knows exactly where it is. Each video shows a different fictional ordeal selected by viewers, compressed through jumps in time. The culprit begins smug, tries to beat the premise, briefly succeeds, then his own mistake turns it against him. He finally gives up ONE new word of the location in his own voice. Only then does the paper update. End on two concrete choices for tomorrow's ordeal. Keep torture implied off screen and use impossible cartoon premises, facial acting and sound. No real methods or graphic injuries. If a pet is missing, keep it safe and reunite it with its owner in the finale.

The first episode must show the break-in, theft of multiple jewels, capture by a cut, and complete removal of the robber mask before the ordeal. Thereafter keep him unmasked. Use second-person narration. Make the user feel like the unseen person in the room through foreground hands, eyelines, page turns and reactions. The narrator cannot supply an unearned word. No visual pointing at the answer, accidental subtitles or revealing thumbnails.

## Continuity workflow

Copy the JSON into a new episode folder. Merge plain-language edits. A character change updates the scale sheet, clothes, voice, face, and all angles. A plot change rebuilds the stolen object, hidden location, clues, finale, inserts and dialogue. Keep the answer private in production files. Number slots from one. Save the actual audience vote or leave it null. Never invent a poll result. With no vote, draft both openings or use a clearly labelled provisional choice.

For a sequel carry closing_state into opening_state, increment day, remove both mask events, choose one unused slot and update closing_state. Replace the first eight seconds with a quick recap showing the lost item, prior words and chosen room. Reset the elapsed-time clock. Change the premise, visual explanation, counterplay, confession and choices. Preserve room geography when returning to the original set. Run python check.py episode.json in the working copy. Adapt the sample campaign in pilot.md. On the last word remove the vote and show the recovery in the same episode.

## Produce the film

Write a working cue sheet with every spoken line, camera, action, effect and state transition. Record separate voices first. Retime the shots and captions to their actual waveform. Keep clearance before the ordeal and confession before the paper update. For video requests build and run the animation in the available environment. Use Blender Python with orthographic cameras, flat materials and ink contours, or deterministic Canvas 2D drawFrame(frame, episode). Separate character rig, rooms, effects, sound, captions and timeline. Use a fixed texture seed. For script requests return the cue sheet only.

Render proofs of front and side standing, seated, mask halfway and fully clear, room wide, diagram, confession and board. Compare against direction.md at phone size. Reject disconnected hands, floating shoes, clipped props, instant mask swaps, a static talking head, or a full-body height outside 7–8 heads. Check the timeline with sound once and muted once. Verify only one new word is heard as a clue and printed. Export 1080 × 1920, 30 fps, 2100 frames for the pilot. Example with zero-based frames and matched audio

    ffmpeg -framerate 30 -i frames/%05d.png -i mix.wav -c:v libx264 -pix_fmt yuv420p -c:a aac -movflags +faststart episode.mp4

Check actual duration, audio stream and last frame. Deliver rendered MP4, editable source, timed subtitles and private continuation JSON separately. If unable to render, provide runnable source and exact commands and state what remains untested. Never publish automatically.
