"""Episode 1 script: (shot id, speaker, line, voice speed, pause after). Silent beats use speaker=None and pause = duration."""
LINES = [
 ('tease_bull', None, '', 1, .55), ('tease_bull', 'MAX', 'There is somebody inside that bull.', 1.0, .15), ('tease_eyes', None, '', 1, 1.5),
 ('tease_trio', 'MAX', 'And it is one of these three.', 1.02, .25),
 ('intro', 'MAX', 'Welcome back, to Locked In!', 1.0, .30), ('intro2', 'MAX', 'The quiz show where last place gets locked in the machine.', 1.08, .30),
 ('meet_ron', 'MAX', 'Big Ron.', 1.0, .10), ('meet_ron', 'BIGRON', 'I eat fear for breakfast.', 1.0, .20),
 ('meet_priya', 'MAX', 'Priya.', 1.0, .10), ('meet_priya', 'PRIYA', 'I have never lost a quiz.', 1.05, .20),
 ('meet_dale', 'MAX', 'And Dale.', 1.0, .10), ('meet_dale', 'DALE', 'I thought this was a cooking show.', 1.05, .45),
 ('machine', 'MAX', "Tonight's machine. The Brazen Bull!", 1.0, .35), ('machine2', 'MAX', 'Three questions. Lowest score goes inside.', 1.08, .25),
 ('q1', 'MAX', 'Question one. What was the bull made of?', 1.08, .15), ('q1_lock', None, '', 1, 2.6), ('a1', 'MAX', 'Bronze!', 1.0, .35), ('a1_dale', 'DALE', 'I said gold.', 1.0, .30),
 ('q2', 'MAX', 'Question two. Pipes in its head turned the screams into what?', 1.10, .15), ('q2_lock', None, '', 1, 2.6), ('a2', 'MAX', "A bull's roar!", 1.0, .30), ('a2_ron', 'BIGRON', 'Absolute rubbish!', 1.0, .30),
 ('q3', 'MAX', 'Last one. Double points! Legend says, who went in first?', 1.08, .15), ('q3_lock', None, '', 1, 3.0), ('a3', 'MAX', 'The man who invented it!', 1.0, .35), ('scores', 'MAX', 'And that means, in last place...', .95, .75),
 ('loser', 'MAX', 'Dale. You are locked in.', .98, .25), ('loser2', 'DALE', 'Can I phone my mum?', 1.0, .30),
 ('door', None, '', 1, 1.9), ('fire', 'MAX', 'They locked the hatch, and lit a fire underneath.', 1.06, .15), ('inside', 'MAX', 'The bronze heated up, until it was an oven.', 1.06, .25), ('inside2', 'DALE', 'It is getting quite warm in here!', 1.1, .30),
 ('roar', 'MAX', 'And outside, all you heard was...', 1.0, .10), ('roar2', None, '', 1, 2.0), ('fact', 'MAX', 'Ancient writers swore it was real. Historians still argue.', 1.08, .25),
 ('after', 'MAX', 'Dale! How do you feel?', 1.05, .15), ('after2', 'DALE', 'Medium rare.', .92, .60),
 ('next', 'MAX', 'Next time. The Rack, or the Scold\'s Bridle?', 1.05, .15), ('next2', 'MAX', 'You choose. Comment now, or you are next.', 1.05, .55),
]
VOICE = dict(MAX=('bm_george', 1.06), BIGRON=('am_onyx', .98), DALE=('bm_daniel', 1.0), PRIYA=('bf_emma', 1.05))
PITCH = dict(MAX=1.0, BIGRON=.88, DALE=1.17, PRIYA=1.0)
