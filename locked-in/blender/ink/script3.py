"""Episode 3 script, the Iron Maiden: (shot id, speaker, line, voice speed, pause after). Silent beats use speaker=None and pause = duration.
Shot ids match episode 2 on purpose, so the same music, beat clock and sound code can run it."""
LINES = [
 ('tease', 'PRIYA', "You can't do this. I never lose!", 1, .10), ('tease2', None, '', 1, .6), ('tease3', None, '', 1, 1.0),
 ('intro', 'MAX', "Welcome back to Locked In! Tonight's machine... the Iron Maiden!", 1, .25),
 ('dale', 'MAX', 'Big Ron survived the rack.', 1, .15), ('dale2', 'BIGRON', 'None of my trousers fit.', 1, 1.4), ('ron1', 'PRIYA', "I've already made room for the trophy.", 1, .9),
 ('q1', 'MAX', "Question one! What was inside the Iron Maiden's doors?", 1, .15), ('q1_lock', None, '', 1, 1.75), ('a1', 'MAX', 'Spikes!', 1, .30), ('a1_pri', 'PRIYA', 'Obviously.', 1, .15), ('a1_ron', 'BIGRON', 'I said coats.', 1, 1.4),
 ('q2', 'MAX', 'Question two! Which city made it famous?', 1, .15), ('q2_lock', None, '', 1, 1.6), ('a2', 'MAX', 'Nuremberg!', 1, .25), ('a2_dale', 'DALE', 'I just put sausage.', 1, 1.4),
 ('q3', 'MAX', 'Double points! How many people did it kill in the Middle Ages?', 1, .15), ('q3_lock', None, '', 1, 1.9), ('a3', 'MAX', 'None that we know of. It was probably fake!', 1, .20), ('a3_dale', 'DALE', 'I left mine blank.', 1, 1.4), ('scores', None, '', 1, 1.6),
 ('loser', 'MAX', 'Priya. You are locked in!', 1, .20), ('loser2', 'PRIYA', 'There has been a mistake.', 1, 1.0), ('strap', None, '', 1, 1.6),
 ('plug', 'MAX', 'Also, if you want to make videos like these, the tool is on my page.', 1, .3),
 ('tie', 'MAX', 'You stood inside, and they shut the spiked doors.', 1, .15), ('turn', 'MAX', 'Legend says the spikes missed your heart, so it took days.', 1, .20), ('back', 'PRIYA', 'Excuse me. Has this been cleaned?', 1, 1.3),
 ('fact', 'MAX', 'But historians think a writer invented the story in the 1790s.', 1, .15), ('joints', 'MAX', 'So nobody ever really heard it go...', 1, .30), ('pops', None, '', 1, 1.6), ('mummy', 'PRIYA', 'I want to speak to the manager!', 1, 1.1),
 ('after', 'MAX', 'Priya! How do you feel?', 1, .10), ('tilt', None, '', 1, 3.0), ('after2', 'PRIYA', 'At least I finally got some points.', 1, 2.1),
 ('next', 'MAX', 'Next time. The Guillotine, or the Breaking Wheel?', 1, .10), ('next2', 'MAX', 'Comment now, or you are next.', 1, .8),
]
