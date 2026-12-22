# 1. Read this first

This kit shows you how to make 3D animated shorts in the engraved ink style you saw on the page: thick black outlines, hatching in the shadows, big expressive faces, a camera that never sits still, and every character bopping on the beat.

You do not draw anything. You do not need to know how to animate. You type instructions to an AI coding assistant, it writes the code that drives Blender, and Blender makes the pictures. Your job is to be the director: have the idea, write the jokes, look at the results, and say what is wrong.

**What is in the kit**

| File | What it is for |
|---|---|
| This guide | The full method, start to finish |
| `all-prompts.txt` | Every prompt in this guide in one file, ready to copy and paste |
| `demo-clip.mp4` | A finished 22-second clip made with this method, so you know what you are aiming for |

**What this kit is not**

- It is not an app. There is no button that spits out a video.
- It is not instant. Expect your first character to take an evening and your first full video to take several days. The second video is far quicker, because the characters, the set and the code already exist.
- It is not a promise of views. It teaches you how to make the video. Whether people watch depends on your idea, your first second and some luck.

**How to use it.** Read sections 2 to 5 once. Then work through sections 6 to 18 in order, with the prompts file open next to you. Do not skip ahead to the full video. Almost every bad result comes from animating a character who was not good enough as a still picture.

# 2. How the whole thing works

![Four finished frames: the opening, a question, the machine and the punchline](img/strip.jpg)

One video goes through nine stages. The order matters more than anything else in this guide.

| Stage | What happens | You finish when |
|---|---|---|
| 1. Idea | One sentence: who wants what, and what goes wrong | A friend gets it straight away |
| 2. Characters | Build each one as a still picture | You can tell them apart as black shapes |
| 3. Set | One location, built once, reused forever | It looks good with nobody in it |
| 4. Script | Short lines, one joke each | It reads aloud in under 60 seconds |
| 5. Voices | Record every line | Every word is clear |
| 6. Beat | Pick a tempo and snap every cut to it | Cuts land on beats or half beats |
| 7. Test stills | One picture from every shot | Nothing is blocked, cropped or broken |
| 8. Render | The computer draws every frame | All the frames exist |
| 9. Finish | Captions, music, mix, export | It passes the checklist in section 20 |

**Why voices come before animation.** The mouths are driven by the sound. If you animate first and record second, the mouths will be wrong and you will render everything twice.

**Why test stills come before rendering.** A still takes seconds. A full render takes an hour or more. Catching a lamp in front of someone's face at stage 7 costs you a minute. Catching it at stage 9 costs you the evening.


# 3. Tools you need

| Tool | What it does here | Cost |
|---|---|---|
| Claude Code | Writes and runs all the code. This is your animator, sculptor and editor | Paid plan or pay as you go |
| Blender | The 3D program that works out shapes, light and shadow | Free |
| Python | The language the code is written in | Free |
| FFmpeg | Joins pictures and sound into a video file | Free |
| ElevenLabs | Character voices, laughs and sound effects | Needs a paid plan if you earn from the videos |
| FluidSynth with a General MIDI soundfont | Turns written notes into real instrument sounds | Free |
| Whisper (faster-whisper) | Listens to the voices and gives the time of every word, for captions | Free |
| TikTok, or any editor | Adding a trending sound when you post | Free |

**Other AI coding assistants.** The prompts are plain English, so another assistant that can write files and run commands should be able to follow them. This method was built and tested with Claude Code only.

**Your computer.** Any reasonably modern laptop will do, because the render uses very few light rays. For scale: the demo episode is 89 seconds long, has 2,670 frames at 1080×1920, and each frame took about 6 to 8 seconds of work on one processor core. With four running side by side that is roughly an hour and a quarter. A slower machine still works. It just takes longer.

**No computer? A phone works.** Claude Code can run on an online machine that you control from the Claude app, so the phone only shows you the results. The steps are at the end of section 4.

**What the voices cost.** All the voices and effects for the 89-second demo episode used about 1,650 ElevenLabs credits. Check that against the monthly credits in the plan you are looking at.

**The licence trap.** ElevenLabs says audio made on its free plan cannot be used commercially, even if you upgrade later. If you plan to earn anything, subscribe before you generate the voices you will publish.

# 4. Setting up, step by step

1. **Make a folder** for your show, for example `my-show`. Everything lives in here.
2. **Install Claude Code** by following the official instructions on Anthropic's website, then open it inside that folder.
3. **Paste the setup prompt below.** It installs the rest and proves it works.
4. **Look at the test picture.** If you see an outlined ball with hatching on one side, you are ready.
5. **Save your progress.** Ask Claude to put the folder under Git and commit after every good result, so you can always go back.

```prompt SETUP
Set up this folder for making 3D animated shorts in code.

1. Check what is already installed before installing anything.
2. Create a Python virtual environment and install: bpy (Blender as a Python module), numpy, scipy, scikit-image, pycairo, OpenEXR, Pillow, soundfile, mido and faster-whisper. bpy only works with one specific Python version per Blender release, so check which one it needs and use that.
3. Make sure ffmpeg and fluidsynth are available, plus a General MIDI soundfont.
4. Create these folders: characters, set, voices, music, frames, output.
5. Prove it works: render one 1080x1920 still of a ball on a floor with a thick black outline and diagonal hatching on the shadow side. Show me the picture.

If something will not install, tell me exactly what failed and give me the simplest alternative. Do not pretend a step worked.
```

**Doing it all on a phone**

The show behind the demo clip was made in Claude Code cloud sessions. The drawing happens on Anthropic's machines, so an old phone is fine.

1. **Get a paid Claude plan** that includes Claude Code. The free plan does not include cloud sessions.
2. **Make a free GitHub account** and an empty private repository, which is an online folder with a history. This is where your show is kept.
3. **Open the Code tab in the Claude app**, connect GitHub and start a session with that repository.
4. **Paste the setup prompt above**, then carry on with the rest of this guide in the same way.
5. **If the Blender download is blocked**, open the settings of your cloud environment and add `download.blender.org` to the allowed websites. Then ask Claude to try again.
6. **End every work session with this:** "Commit and push everything I need to keep." The online machine is temporary. Anything that was not pushed can disappear.
7. **Ask for the finished video in the chat**, save it to your phone and post it.

**What is harder on a phone.** Long prompts are fiddly to edit, small mistakes are harder to spot, and a long render can be cut off if the machine goes to sleep. Ask Claude to draw in short batches and to skip frames that already exist. If you can borrow a computer for the set and character stage, do.

# 5. The style, explained

![The same style on a close-up: outlines taper, and the hatching stays on the shadow side](img/close.jpg)

If you understand why the look works, you can fix it when it goes wrong. There are seven parts.

**1. Real 3D shape, drawn surface.** The heads and bodies are proper 3D sculpts, so the camera can move around them. The colour, eyes, wrinkles and stubble are drawn onto the surface like ink on paper. This is what stops it looking like cheap plastic.

**2. Tapering outlines.** Real pen lines swell in the middle and thin out at the ends. An outline with the same thickness everywhere looks like a sticker.

**3. Hatching only in the shade.** Thin diagonal lines, about 52 degrees, roughly 8 pixels apart on a 1080-wide frame. They get thicker as the shade gets darker and bend slightly around the form. Lit areas have none. Hatching everywhere looks dirty.

**4. Flat colour.** One colour per material. No shine, no gradients, no realistic skin.

**5. One clear light.** High, in front and to one side. Two strong lights cancel the shadows, and with no shadows there is no hatching and no style.

**6. Faces with bones.** Brow ridge, eye sockets, cheekbones, a real nose, lips, a chin. Not a ball with features stuck on.

**7. Big head, small body.** The head is around a quarter of the total height. A face has to read on a phone held at arm's length.


**The render recipe.** For the technically curious, this is the trick that makes it quick. Blender is not asked for a pretty picture. It is asked for four plain maps at one sample per pixel: where each point is, which way it faces, which object it belongs to, and whether the sun reaches it. A short Python script then draws the ink from those maps. Outlines appear where the object, depth or direction changes suddenly. Hatching appears where the light does not reach.

# 6. Colour palette

Stick to a small set. Give each character one strong colour nobody else wears, so viewers can follow who is who with the sound off.

| Use | Colour | Hex |
|---|---|---|
| Ink (outlines and hatching) | Warm black | `#130F11` |
| Walls | Dark teal | `#2C5557` |
| Wall panels | Mid teal | `#396A6A` |
| Curtains and signs | Deep red | `#8F2F33` |
| Trim and lights | Old gold | `#D79B2F` |
| Paper and lettering | Cream | `#F1E7C6` |
| Wooden floor | Warm tan | `#B98D5C` |
| Dark surround | Near black | `#17131A` |

**Three rules**

- Background colours stay dull and dark. Clothes are the brightest thing on screen.
- Never use pure white or pure black. Cream and warm black look printed. Pure values look digital.
- Test in black and white. If a character vanishes into the wall, change how light or dark they are, not the hue.

**Easy character colours that sit well on teal:** brick red, mustard, plum, orange, cream. Avoid teal and dark green clothes, because they melt into the wall.

# 7. Designing your own characters

Make your own people. Do not ask for a character from someone else's channel, a film or a game. It gets videos taken down, and it means your page never has a face of its own.

**Fill this in for each character before you prompt anything.**

| Question | Example answer |
|---|---|
| Name and job in the show | Gloria, the dinner lady who judges everyone |
| Head shape in one word | Pear |
| Body shape in one word | Barrel |
| The one thing you would draw in a caricature | Enormous glasses |
| Their colour | Mustard |
| What they always want | To go home |
| What they always do wrong | Tells the truth |
| How they talk in three words | Flat, tired, blunt |

**The shape test.** Imagine the cast as solid black shapes in a row. If you cannot tell who is who, change the heads and shoulders, not the clothes. One wide, one tall and thin, one round and one sharp is a reliable group of four.

**The contrast test.** Comedy comes from people who should not be in the same room. Pair loud with quiet, proud with nervous, clever with confident-but-wrong.

**How many?** Two is enough for a sketch. Four is the most a phone screen can hold.

# 8. The master style prompt

This is the most important prompt in the kit. Paste it at the start of every new project and keep it in a file called `STYLE.md`, so you can tell Claude to re-read it whenever the look drifts.

```prompt MASTER STYLE
You are the character sculptor, set builder, animator and technical director for my 3D animated short-form series. Read this whole brief before writing any code. Save it as STYLE.md and re-read it before each new character, set or shot.

FORMAT
- Vertical 1080x1920, 30 frames per second.
- Everything is built in code with Blender's Python module. No downloaded character models and no AI-generated images.

THE LOOK: engraved ink on real 3D forms
- Real sculpted volume, but the surface is drawn, like an old engraving printed in colour.
- Outlines: warm black #130F11, 3 to 4 pixels wide on a 1080-wide frame. Lines swell in the middle and taper at the ends. Outer silhouettes are heavier than inner lines.
- Shading: flat base colour. Shade is shown with thin diagonal hatching at about 52 degrees, about 8 pixels apart, only on the shadow side. Lines get thicker as the shade gets darker and bend slightly around the form. Lit areas stay clean.
- One main light from high front left. Soft fill only. Cast shadows are allowed and are filled with hatching.
- No gloss, no gradients, no realistic skin texture, no plastic look, no glow.
- Subtle paper grain over the final frame.

FACES
- Sculpt real structure: brow ridge, eye sockets, cheekbones, nose with a bridge, nostrils and tip, upper and lower lips, chin, jaw, ears.
- Eyes sit inside the sockets with upper and lower lids, a cream white, a coloured iris, a dark pupil and one small highlight. They must be readable on a phone.
- Add a few drawn details that suit the character's age: forehead lines, eye bags, stubble, freckles. Few and deliberate.
- Appealing caricature, never creepy. If a face looks uncanny, the usual causes are eyes too wide open, teeth too detailed, or skin too detailed. Fix those first.

BODIES
- The head is about a quarter of the total height.
- Fully clothed. Clothes have collars, cuffs, pockets, buttons and seams, plus a few drawn folds at the elbows and waist.
- Hands have separate fingers and can make: relaxed, fist, open, pointing.

HOW TO BUILD
- Sculpt heads, bodies and clothes as signed-distance shapes blended together, then turn them into smooth meshes. Do not stack visible primitive shapes.
- Draw face and fabric details as vector strokes projected onto the mesh.
- From Blender, render only position, normal, object index and direct light passes at 1 sample. Then draw flat colour, hatching and outlines in numpy.
- Cache every mesh so animation frames are fast.
- Expressions and poses are settings on the character, never separate models.

HOW TO WORK WITH ME
- Show me stills before animating anything.
- After every render, look at the picture yourself and list what is wrong with it before you show me. Fix the worst problem first.
- Never tell me something is finished if you have not looked at it.
- When I give feedback, change only what I asked about and leave the rest alone.
- Commit after every version I approve.

Do not build anything yet. Reply with a short summary of the style in your own words and any questions that would change the result.
```

**Why the last line is there.** It makes the assistant prove it understood before it spends an hour building the wrong thing. If the summary misses hatching or tapering lines, correct it now.

# 9. The character prompt

Use this once per character. Fill in the brackets from your worksheet in section 7.

```prompt BUILD A CHARACTER
Read STYLE.md first. Build one new character.

NAME: [name]
ROLE: [job in the show]
AGE AND BUILD: [age, body shape]
HEAD SHAPE: [one word, plus where it is widest]
FACE: [eyes, brows, nose, mouth, chin]
CARICATURE FEATURE: [the one thing people will remember]
HAIR: [shape and colour, built as solid chunky forms with drawn strands]
SKIN: [hex]   HAIR: [hex]   MAIN CLOTHES: [hex]   SECOND COLOUR: [hex]
CLOTHES: [items, with collar, cuffs, pockets, fastenings]
DEFAULT MOOD: [the face they make when nobody is looking]

Deliver one picture with four views: front, three-quarter, side, and a close-up of the face. Neutral pose, plain background.

Before showing me, check: do the eyes sit in sockets? Is there a jaw and a chin? Does the neck join the body? Do the hands have fingers? Is the hatching only in the shade? Would I recognise this person as a black silhouette? Fix anything that fails.
```

**Six ready-made people to practise on.** These are original starting points. Change them until they are yours.

```prompt SIX STARTER CHARACTERS
GLORIA. Dinner lady, 60s, barrel body. Pear-shaped head, widest at the jaw. Heavy-lidded eyes behind enormous square glasses, small flat mouth, soft double chin. Tight grey curls. Mustard tabard over a cream blouse. Default mood: unimpressed.

MR. PIKE. Head teacher, 50s, very tall and narrow. Long rectangular head, widest at the forehead. Tiny eyes set close together, one permanently raised brow, long thin nose, no visible lips. Side parting that does not cover enough. Plum suit, cream waistcoat. Default mood: disappointed.

TINY TONE. Bouncer, 30s, huge shoulders and very short legs. Square head with no visible neck. Small worried eyes, flat broken nose, kind mouth. Shaved head. Black bomber jacket, orange T-shirt. Default mood: about to cry.

NAN DOT. Grandmother, 80s, tiny and round. Head like a walnut, widest at the cheeks. Bright sharp eyes, huge ears, cheeky grin. White candyfloss hair. Brick red cardigan with big buttons. Default mood: plotting.

KEV. Delivery driver, 20s, lanky with bad posture. Egg-shaped head, widest at the top. Sleepy eyes, big nose, front teeth just showing. Messy blond hair under a cap. Orange hi-vis vest, grey hoodie. Default mood: lost.

DOCTOR VANE. Suspicious doctor, 40s, slim. Triangular head with sharp cheekbones and a pointed chin. Wide pale eyes, thin arched brows, a smile that is slightly too calm. Black hair in a tight bun. Cream lab coat, deep red gloves. Default mood: far too happy to see you.
```

**How to give feedback that works**

| Weak | Strong |
|---|---|
| Make it better | The jaw is too soft. Make it 20% wider and add a clear corner under the ear |
| He looks weird | His eyes are open too wide. Lower the top lids so they touch the iris |
| More detail | Add two forehead lines and light stubble. Nothing on the cheeks |
| I don't like it | Keep the hair and jacket. Rebuild the nose: longer, with a bump in the bridge |

Name the part, say what is wrong, and say how much. Then change one or two things at a time.

# 10. Expressions

Most of the acting happens in the brows, lids and mouth. Build one set and use it on everybody.

```prompt EXPRESSION SET
Read STYLE.md. Give [NAME] an expression system driven by a few numbers: eyelid opening, brow height, brow angle, eye direction, mouth curve, mouth opening, teeth showing, head turn, head nod and head tilt.

Build these named expressions: neutral, talk, grin, smug, sly, proud, happy, wow, shock, worry, sad, pain, angry, grump, dead (blank stare), scream.

Rules:
- Every expression must be obvious with the mouth covered.
- Every expression must be obvious at 200 pixels tall.
- The mouth opens according to the loudness of the voice recording, on top of whatever expression is active.
- Moving from one expression to the next takes 0.12 to 0.2 seconds, with a tiny overshoot.
- Characters blink every 2 to 5 seconds, but never during a scream or a punchline.

Show me all of them on one sheet, labelled. Tell me which two look most alike and make them more different.
```

**Choosing the right face**

| Moment | Use | Not |
|---|---|---|
| Just before bad news | Sly or grin | Angry, which gives it away |
| Just after bad news | Dead, held for a full second | Scream straight away |
| A joke line | Neutral or proud | Laughing at their own joke |
| Reacting to someone else's joke | Slow turn of the head, then grump | No reaction at all |

The funniest face is often the blankest one. When a line does not land, try taking the expression away before adding more.

# 11. Poses and body language

A character who talks with their arms by their sides looks broken. Give every line a pose.

```prompt POSE SET
Read STYLE.md. Build arm and body poses that work for every character: rest, hands on hips, arms crossed, chin on fist, pointing at camera, pointing sideways, presenting with an open hand, both arms wide, shrug, hands on cheeks, buzzer press, holding a microphone, arm raised.

Rules:
- Elbows bend the right way. Hands never pass through the body, clothes or furniture.
- Weight sits on one leg unless the character is frightened.
- Arms arrive in a pose in about 0.2 seconds, overshoot slightly, then settle.
- Nobody is ever completely still. Add slow breathing and a small weight shift.

Show me one sheet per character. Circle any place where parts pass through each other, then fix it.
```

**One pose per thought.** Change pose when the idea changes, not on every word. A normal line needs one or two poses.

# 12. Building the set

![A set reads best with one big sign, a curved wall and a clear centre](img/set.jpg)

Build one good location and use it for every episode. Viewers start to recognise it, and you never pay for it again.

```prompt BUILD THE SET
Read STYLE.md. Build one location: [describe it in one sentence].

- A curved or angled back wall, so the camera can move without seeing the edge of the world.
- Three layers of depth: something close to the camera, the performance area, and the back wall.
- One large sign or landmark that says what the show is, readable from any shot.
- Repeating trim, such as panels, bulbs, tiles or pipes, so moving shots feel fast.
- Floor markings that lead the eye to the centre.
- Muted dark colours from the palette. Characters must be the brightest thing in frame.
- Nothing hanging or standing where the camera will travel. Lights and rigging must not cast stripes over faces.

Show me five empty stills: wide, low angle, high angle, left side, right side. Then put one character in the centre and show me those five again.
```

**Good locations for a short series:** a game show, a school office, a takeaway counter, a courtroom, a lift, a hospital waiting room, a spaceship kitchen, a driving test car. Pick somewhere that forces people to stay and talk to each other.


# 13. Props that do something

One prop that moves is worth ten that sit there. It gives the camera a reason to cut and the audience a reason to wait.

```prompt BUILD A WORKING PROP
Read STYLE.md. Build this prop: [describe it].

- It must visibly work. List its moving parts and what drives each one.
- Give me one number from 0 to 1 that takes it from start to finish, so I can animate it to the beat.
- Add three stages the viewer can see: ready, working, too far.
- If a character touches it, their hands must meet it exactly, in every stage.
- Keep it cartoonish: no blood and no injury detail. The joke is the reaction.

Show me stills at 0, 0.25, 0.5, 0.75 and 1.
```

**Keep it silly.** Platforms limit graphic content, and comedy does not need it. Someone stretched like toffee is funny. Someone hurt realistically is a removed video.

# 14. Writing the script

**The shape that works in under a minute**

| Time | Beat | What it does |
|---|---|---|
| 0 to 2 s | The worst moment, already happening | Stops the thumb |
| 2 to 6 s | Where we are and who wants what | Answers "what is this?" |
| 6 to 30 s | Three quick turns, each one worse | Builds |
| 30 to 45 s | The thing we were promised | Pays off |
| 45 to 50 s | One calm line that undercuts it | The biggest laugh |
| Last 3 s | A question with two answers | Comments |

**Line rules**

- Eight words or fewer for most lines. If you breathe in the middle, cut it in half.
- One joke per line, with the funny word last.
- Characters do not explain jokes and do not know they are funny.
- After a big line, leave 0.6 to 1.2 seconds of reaction. That silence is where people laugh.

```prompt WRITE THE SCRIPT
Write a [30 to 50] second script for my series.

CAST: [names, with what each one wants and how each one talks]
PLACE: [the set]
TODAY: [one sentence: who wants what, and what goes wrong]

Rules:
- The first line happens in the middle of the worst moment. No greeting and no introduction.
- Most lines are 8 words or fewer. The funny word goes last.
- Each character must sound different with the names covered.
- Three turns, each worse than the last.
- The final joke is quiet and calm after something loud.
- End with a question that has exactly two answers.
- Any real-world fact must be true. Give me the source. If you are not sure, leave it out.

Give me a table: number, shot name, who speaks, exact words, expression, pose, camera, pause after the line. Then tell me honestly which three lines are weakest and offer a better version of each.
```

**Test it out loud.** Read it to someone without explaining. Note where they smile and where they look away. Cut whatever is in the second list.

# 15. Voices

Use ElevenLabs, or record friends and family, which is free and often funnier.

**Casting.** Close your eyes and play the voices back to back. If two are hard to tell apart, change one. Aim for different ages, pitches and speeds.

**Writing for the voice.** Version 4 of the ElevenLabs speech model understands directions in square brackets.

```prompt VOICE DIRECTION EXAMPLES
[deadpan] [tired] I have worked here for thirty years.

[long pause]

[whispers] Nobody has ever come back for a refund.

[long pause]

[panicking] [shouting] Who touched the lever?!

[long pause]

[cheerfully] Anyway! Who is next?
```

**Tips that save money**

- Put all of one character's lines in one generation, with `[long pause]` between them, then cut them apart. It is cheaper to manage and the voice stays consistent.
- Generate two takes and use the better version of each line.
- Spell numbers and odd names the way they sound.
- Do not generate again because it is slow. Wait. Every request is charged.

```prompt PREPARE THE VOICES
I have put the voice recordings in the voices folder. For each script line:

1. Find the line in the recording and cut it out cleanly, without clipping the first or last sound.
2. Shorten silences inside a line to 0.2 seconds or less.
3. Match loudness across all characters.
4. Transcribe every cut line and compare it with the script. List any mismatch.
5. Save the start time of every word for the captions.
6. Save the loudness 30 times a second to drive the mouth.

Write it all into one timing.json file that every later step reads. Tell me the total length.
```

# 16. Music and the bop

This is the part most people skip, and it changes how the whole video feels.

**The idea.** Choose one tempo. Everything obeys it: head bops, cuts, props, text and music. The viewer does not notice the grid. They just feel that the video has rhythm.

**Beat maths.** Seconds per beat = 60 ÷ BPM.

| BPM | One beat | Half beat | Feels like |
|---|---|---|---|
| 100 | 0.60 s | 0.30 s | Relaxed, cheeky |
| 120 | 0.50 s | 0.25 s | Steady, easy to edit |
| 150 | 0.40 s | 0.20 s | Fast, bouncy. The demo uses this |
| 170 | 0.35 s | 0.18 s | Frantic |

120 and 150 BPM are the easiest at 30 fps, because a beat is an exact number of frames: 15 and 12.

```prompt PUT EVERYTHING ON THE BEAT
Use [150] BPM for the whole video, starting at exactly 0:00. Make one shared clock that every part of the code reads.

- Every shot starts on a beat or a half beat. Stretch the pauses between lines to make this true. Never speed up or cut a voice to do it.
- Every character bops their head on every beat: down on the beat, up between beats, tilting left and right on alternate beats. About 20 degrees of nod. Big enough to see on a phone, small enough that faces stay readable.
- The bop continues while they talk, listen or suffer.
- Props move only on beats.
- Everything freezes for one or two beats just before the biggest joke, and the music stops with it. Then both come back together.

Render 8 stills across two beats so I can check the movement before you animate the whole thing.
```

```prompt WRITE THE MUSIC
Write an original instrumental track as MIDI notes in code and play it with a free soundfont. Read the tempo and shot times from timing.json.

- Kick on every beat, clap on beats 2 and 4, bouncing bass line.
- One catchy four-bar hook using 5 or 6 notes, played by [marimba and muted brass].
- Four energy levels: tense (kick and ticking only), dark, normal, and full with the hook. Choose the level per shot.
- A small stab on every cut that reveals something.
- Total silence during the freeze, then a big return.
- Do not copy or imitate any existing song.

Afterwards, measure where the beats fall in the finished audio and confirm they line up with the head bops.
```

**Trending sounds.** You cannot legally bake a chart song into your file, but you can add one inside TikTok when you post. Because your video is on a fixed tempo, a song at the same tempo, or half of it, will fit. Line up its first strong beat with your first bop and turn it down low under the voices. If you have a business account, you are normally limited to TikTok's commercial music library.

# 17. Camera and shots

![Hiding the punchline: the camera starts at the waist, then climbs](img/tall.jpg)

**The camera never stops.** Even a close-up drifts slightly. Combined with the bop, that keeps the picture alive while someone is just talking.

| Shot | Use it for | Starting lens |
|---|---|---|
| Fast pull-out from the face | The opening shock, the scream | 40 mm |
| Slow push-in | A character admitting something | 45 mm |
| Side-to-side drift | Normal dialogue | 45 mm |
| Low angle | The host, or anyone in charge | 48 mm |
| Wide with everybody | Questions, reveals, reactions | 33 mm |
| Tilt up | Showing how big something is | 40 mm |

```prompt CAMERA PLAN
Read STYLE.md, the script and timing.json. Plan one camera move per shot.

- The camera is always moving. Even close-ups drift.
- Two shots in a row never use the same size or the same direction of movement.
- Average shot length is 1.5 to 2.5 seconds. Any shot longer than 4 seconds needs a second move inside it.
- Faces sit in the middle half of the screen. Keep the top 10% and bottom 20% free of anything important, because app buttons cover them.
- Nothing may pass between the camera and a speaking face.
- Do not reveal a joke early. If the punchline is visual, keep it out of frame until its beat.

Render one still from the start, middle and end of every shot and put them on a single sheet. Look at the sheet yourself and list every shot that is blocked, too small, too dark or gives something away. Fix those, then show me.
```


# 18. Rendering

```prompt RENDER THE VIDEO
Render the full video at 1080x1920, 30 fps.

- Before starting, render 5 frames from different shots, time them, and tell me the honest total.
- Split the work across my processor cores, one process per core, and leave the computer usable.
- Save every frame as its own file and skip frames that already exist, so it can stop and restart safely.
- Render every second frame first, across the whole video. That gives us a 15 fps draft at the halfway point. Then fill in the rest.
- When the draft is ready, put the voices and music on it and send it to me. Do not wait for the full render.
- At the end, check that every frame exists and none are blank.
```

**Why the half-speed draft matters.** You get to watch the whole video when only half the work is done. If a shot is wrong, you find out while there is still time to fix it cheaply.

**If you change something halfway through,** delete only the frames of the shots you changed. The rest are still good.

# 19. Captions, graphics and sound mix

```prompt CAPTIONS AND GRAPHICS
Add graphics in a separate step on top of the finished frames, so text changes never need a new render.

- Captions show 2 to 4 words at a time, in capitals, timed to the real spoken words. White with a thick dark outline. The key word in each group is yellow.
- Captions sit about 70 to 75% of the way down the frame and never cover a mouth.
- Each caption pops in over about 0.13 seconds with a small overshoot.
- An arrow with a name tag points at whoever matters in the shot. It bounces on the beat. It must never cover a face.
- Only the loudest lines get extra-large text and a shake.
- One or two frames of cream flash on the biggest hits. No more than that, and never several flashes in a row.

Show me one still from every shot with the graphics on, and check that no text runs off the screen.
```

```prompt FINAL SOUND MIX
Mix the voices, music, laughter and effects.

- Voices are always the clearest thing. Lower the music by about 6 to 8 dB while someone speaks and bring it straight back.
- The music should be loud enough between lines that the bop makes sense.
- Laughter starts just after the last word of the joke and never covers the next line.
- Add a short effect to every cut, impact and prop movement, quieter than the voices.
- Final loudness about -14 LUFS, with no clipping.

Then transcribe the finished mix and compare it with the script. If the transcription gets a line wrong, that line is too quiet or the music is too loud. Fix it and check again.
```

**That last step is the best trick in this section.** You know the script by heart, so you will always think it is clear. A transcriber does not know it. If the machine cannot understand a line through the music, neither can someone on a bus.

# 20. The checklist before you post

**Picture**

- Paused at any point, the frame looks deliberate
- No hands through bodies, no floating feet, no missing faces
- Nothing blocks the person speaking
- No text runs off the edge or sits under the app's buttons
- The joke is not shown before its beat

**Sound**

- Every word is clear on a phone speaker at half volume
- The music is audible between lines
- No clicks, no dead silence you did not plan

**Story**

- Something is wrong in the first second
- A stranger understands it with the sound off
- You have cut the weakest line
- It ends with a question

```prompt BRUTAL REVIEW
Act as a stranger scrolling on their phone who owes me nothing. Look at a frame from every second of the finished video and read the script.

Tell me:
1. The exact second you would swipe away, and why.
2. The three weakest moments.
3. What is confusing if you have never seen this series.
4. One thing to cut and one thing to move earlier.

No compliments. If something is fine, leave it out.
```

# 21. Posting and improving

- **Post a short clip first,** 15 to 25 seconds, starting on the best moment. A new page has not earned a minute of anyone's time yet.
- **Title:** what happens, in plain words, with the surprise included. "He lost the quiz so we made him taller" beats "Episode 2".
- **Label it as AI-generated** in the post settings if it uses AI voices.
- **Pin a comment** with a two-option question.
- **Reply to early comments,** ideally with ideas you will actually use.
- **Read the retention graph, not the view count.** The second where the line drops is the second to fix.

| What the graph shows | What it usually means | What to change |
|---|---|---|
| Big drop in the first 2 seconds | The opening is unclear or slow | Start later in the story |
| Slow slide all the way | Every part is a bit long | Shorten the pauses, cut one turn |
| Sudden drop in the middle | One scene is dull | Cut it, or move the payoff earlier |
| A spike | People rewatched it | Make that your next opening |

Change one thing per video. If you change five, you will not know which one worked.

# 22. When it goes wrong

| Problem | Usual cause | Say this |
|---|---|---|
| Looks like plastic | Shiny material or soft shading | "Remove all gloss and gradients. Flat colour and hatching only." |
| Looks uncanny | Eyes too wide, teeth too detailed | "Lower the top lids to touch the iris. Draw the teeth as one simple shape." |
| Looks dirty | Hatching in lit areas | "No hatching where light reaches. Clean up specks." |
| Outlines flicker | Line depends on tiny depth changes | "Raise the depth threshold and remove isolated specks." |
| Hatching crawls over the body | Pattern is fixed to the screen | "Anchor the hatching to each character so it moves with them." |
| Hands go through things | Pose built without the furniture | "Check this pose with the furniture in place and move the hand to the surface." |
| Mouth does not match | Voice changed after timing was made | "Rebuild timing.json from the current voice files." |
| Style drifts over time | Long chats lose detail | "Re-read STYLE.md, compare this still with the approved one and list the differences." |
| Everything takes too long | Meshes rebuilt every frame | "Cache every mesh that does not change shape." |
| It says done but it is not | It did not look | "Open the picture, describe what you see, then tell me if it is done." |

# 23. Small prompts worth keeping

```prompt QUICK FIXES
STILLS FIRST: Before you animate that, show me one still from the start, middle and end.

ONE CHANGE: Change only [thing]. Keep everything else identical. Show before and after side by side.

THREE OPTIONS: Give me three clearly different versions of [thing], labelled A, B and C. Do not make them subtle.

PHONE TEST: Shrink this to 270 pixels wide and tell me what you can no longer read.

SILHOUETTE TEST: Fill every character with solid black. Tell me which two are hardest to tell apart.

BIGGER: That movement is too small for a phone. Make it 50% bigger and show me both.

SAVE POINT: Commit this version and call it [name], so we can come back to it.

GO BACK: Return [file or character] to the version called [name]. Leave the rest alone.

HONEST TIME: Time a small sample, then tell me how long the whole thing will take.

HAND OVER: Write a one-page summary of this project, its files, its rules and what is left to do, so a new chat can continue it.
```

# 24. Your first seven days

| Day | Do this | Finish with |
|---|---|---|
| 1 | Setup and the test ball. Fill in two character worksheets | One working render |
| 2 | Build character one. Only stills | A four-view sheet you like |
| 3 | Build character two, then the expressions | An expression sheet for both |
| 4 | Build a simple set. Write a 15-second script | Five set stills and a script |
| 5 | Voices, timing, beat, camera stills | One sheet with every shot |
| 6 | Render overnight. Music and captions | A finished draft |
| 7 | Checklist, brutal review, one round of fixes, post | A video on your page |

**Make the first one 15 seconds long, with two characters and one joke.** People who start with a two-minute epic usually never finish it.

# 25. A worked example

This is the beat sheet of the demo clip in this kit. Watch it once, then watch it again with this table.

| Time | Picture | Sound | Why it is there |
|---|---|---|---|
| 0:00 | Host dances while the prisoner stretches behind him | "Every turn of the handle pulled you longer" | A calm voice over a silly picture |
| 0:03 | Close on Big Ron, enjoying it | "Actually, this is really helping my back" | The opposite of what you expect |
| 0:07 | Host dances lower, wheel turns on the beat | "They say some people confessed just from looking at it" | A fact that builds dread |
| 0:10 | Host freezes | "Until your joints went…" and the music stops | The freeze warns you something is coming |
| 0:12 | Three fast cuts, three pops | Pop, pop, pop | Speed after stillness |
| 0:14 | Camera flies backwards | "MUMMY!" | The loudest moment |
| 0:16 | Camera climbs his body to find his head | "Ron! How do you feel?" | The picture is the joke, so nobody explains it |
| 0:19 | His face, then a wide shot | "I can see my house from here" | Quiet line, biggest laugh |

Notice the order: calm, silly, tense, frozen, loud, quiet. You can reuse that shape with any story.

# 26. Rights and staying out of trouble

This is practical advice, not legal advice.

- **Characters:** use your own. Do not copy another creator's cast, and do not make fun of real private people.
- **Voices:** use library voices your plan allows, or people who said yes. Never clone someone without permission.
- **Music:** original, properly licensed, or added inside the app from its own library.
- **Facts:** check them. If historians are unsure, let the character say "they say" or "probably".
- **AI label:** turn it on when you use AI voices or images.
- **Selling something in the video:** switch on the commercial content disclosure setting.
- **This kit:** make as many videos as you like with it and keep everything you earn. Please do not resell or share the guide itself.

# 27. Words you will meet

| Word | Meaning |
|---|---|
| Render | The computer drawing the final pictures |
| Frame | One picture. There are 30 in every second |
| Still | One frame made as a test |
| Mesh | The surface of a 3D shape |
| Signed-distance shape | A way to describe forms in maths so they blend like clay |
| Pass | One layer of information from the renderer, such as direction or shadow |
| Hatching | Shading made from thin lines |
| Lens | How wide or tight the camera sees. A small number is wide |
| BPM | Beats per minute, the speed of the music |
| LUFS | A measure of how loud something sounds to people |
| Soundfont | A file of recorded instruments |
| Commit | A save point you can return to |

**One last thing.** Your first video will not look like the demo, and that is normal. The demo came after a long line of characters that were thrown away. Finish something small, post it, look at where people left, and make the next one better.
