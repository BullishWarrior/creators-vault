# The Bellhop: animated 3-part series

Vertical video (1080x1920, 24 fps), about 87 s, 89 s and 71 s. Each part ends on an A/B question. It is animation, not gameplay.

- `shots.py`: the edit. Every shot with its lines, sounds, music and effects. Run it to print the timeline.
- `series.py`: draws one shot in Blender (cast, camera, acting, lip sync from the voice loudness, dance on the 120 bpm beat).
- `render.sh`: draws all shots of the given parts and skips frames that already exist.
- `mix.py`: joins the shots with voices, sounds, music, captions, title cards and the vote screen. Voices only get plain volume changes. `mix.py ... OUT.wav audio` makes just the sound.
- `cards.js`, `../faces_talk.js`: title cards and the talking faces.
- `lines.json`: every spoken line with word timings.

The voices and sounds were made with ElevenLabs and are not in this repo.
