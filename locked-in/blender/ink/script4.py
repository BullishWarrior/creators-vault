"""Episode 4 script, the Guillotine: (shot id, speaker, line, voice speed, pause after). The host loses this one.
Shot ids match the earlier episodes on purpose, so the same music and beat clock can run it."""
LINES = [
 ('tease', 'MAX', 'This is not in my contract!', 1, .10), ('tease2', None, '', 1, .6), ('tease3', None, '', 1, .8),
 ('intro', 'MAX', "Welcome back to Locked In! Tonight's machine... the Guillotine!", 1, .25),
 ('dale', 'MAX', 'Priya survived the Iron Maiden.', 1, .15), ('dale2', 'PRIYA', "I whistle when it's windy.", 1, 1.3), ('ron1', 'DALE', 'I brought a scarf.', 1, 1.2),
 ('q1', 'MAX', "Question one! What was the guillotine's nickname?", 1, .15), ('q1_lock', None, '', 1, 1.75), ('a1', 'MAX', 'The National Razor!', 1, .20), ('a1_ron', 'BIGRON', 'I said Big Choppy.', 1, 1.4),
 ('q2', 'MAX', 'Question two! The man who built the first one normally made what?', 1, .15), ('q2_lock', None, '', 1, 1.6), ('a2', 'MAX', 'Harpsichords!', 1, .25), ('a2_dale', 'DALE', 'I put sausage. Again.', 1, 1.4),
 ('q3', 'MAX', 'Double points! When did France last use it?', 1, .15), ('q3_lock', None, '', 1, 1.9), ('a3', 'MAX', '1977! The same year as Star Wars!', 1, .20), ('scores', None, '', 1, 1.6),
 ('tieline', 'MAX', "It's a three way tie?", 1, .25), ('loser', 'PRIYA', 'Rule nine. In a tie, the host goes in.', 1, .5), ('loser2', 'MAX', 'Who wrote that rule?!', 1, .10), ('did', 'DALE', 'I did.', 1, 1.3), ('strap', None, '', 1, 1.6),
 ('plug', 'MAX', 'Also, if you want to make videos like these, the tool is on my page.', 1, .3),
 ('tie', 'DALE', 'They locked your neck in place, and hoisted the blade up high.', 1, .15), ('turn', 'DALE', 'It was meant to be the kind option. Quick and painless.', 1, .15), ('back', 'MAX', 'Careful! This hair took two hours!', 1, 1.2),
 ('fact', 'DALE', "And Doctor Guillotin didn't even invent it. He just got the name.", 1, .15), ('joints', 'DALE', 'Then somebody let go of the rope...', 1, .30), ('pops', None, '', 1, 1.6), ('mummy', 'MAX', 'MY HAIR!', 1, 1.2),
 ('after', 'PRIYA', 'Max! How do you feel?', 1, .10), ('tilt', None, '', 1, 1.4), ('after2', 'MAX', 'Just a little off the top.', 1, 1.8), ('after3', 'BIGRON', 'Finders keepers.', 1, 1.8),
 ('next', 'MAX', 'Next time. The Breaking Wheel, or the Catapult?', 1, .10), ('next2', 'MAX', 'Comment now, or you are next.', 1, .8),
]
