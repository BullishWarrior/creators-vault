"""Episode 2 script, the Rack: (shot id, speaker, line, voice speed, pause after). Silent beats use speaker=None and pause = duration."""
LINES = [
 ('tease', 'BIGRON', "Is that all you've got?!", 1, .10), ('tease2', None, '', 1, .55), ('tease3', 'BIGRON', 'AAARGH!', 1, .05),
 ('intro', 'MAX', "Welcome back to Locked In! Tonight's machine... the Rack!", 1, .25),
 ('dale', 'MAX', 'Dale survived the bull.', 1, .15), ('dale2', 'DALE', 'I still smell like bacon.', 1, 1.3), ('ron1', 'BIGRON', "I'm not losing to a piece of toast.", 1, 1.2),
 ('q1', 'MAX', "Question one! What was the Tower of London's rack nicknamed?", 1, .15), ('q1_lock', None, '', 1, 1.75), ('a1', 'MAX', "The Duke of Exeter's daughter!", 1, .15), ('a1_pri', 'PRIYA', 'Obviously.', 1, .15), ('a1_ron', 'BIGRON', 'I said Big Stretchy.', 1, 1.3),
 ('q2', 'MAX', 'Question two! Who was probably racked in 1605?', 1, .15), ('q2_lock', None, '', 1, 1.6), ('a2', 'MAX', 'Guy Fawkes!', 1, .20), ('a2_dale', 'DALE', 'I put Father Christmas. I panicked.', 1, 1.35),
 ('q3', 'MAX', 'Double points! What gave way first?', 1, .15), ('q3_lock', None, '', 1, 1.9), ('a3', 'MAX', 'Your joints!', 1, .30), ('scores', None, '', 1, 1.5),
 ('loser', 'MAX', 'Big Ron. You are locked in!', 1, .20), ('loser2', 'BIGRON', 'Do your worst, pretty boy.', 1, 1.1), ('strap', None, '', 1, 1.5),
 ('plug', 'MAX', 'Also, if you want to make videos like these, the tool is on my page.', 1, .5),
 ('tie', 'MAX', 'They tied your wrists to one end, and your ankles to the other.', 1, .15), ('turn', 'MAX', 'Every turn of the handle pulled you longer.', 1, .20), ('back', 'BIGRON', 'Actually, this is really helping my back.', 1, 1.25),
 ('fact', 'MAX', 'They say some people confessed just from looking at it.', 1, .15), ('joints', 'MAX', 'Until your joints went...', 1, .30), ('pops', None, '', 1, 1.6), ('mummy', 'BIGRON', 'MUMMY!', 1, .9),
 ('after', 'MAX', 'Ron! How do you feel?', 1, .10), ('tilt', None, '', 1, 1.5), ('after2', 'BIGRON', 'I can see my house from here.', 1, 2.3),
 ('next', 'MAX', "Next time. The Scold's Bridle, or the Iron Maiden?", 1, .10), ('next2', 'MAX', 'Comment now, or you are next.', 1, .8),
]
