"""Episode 1 plan (shared by the Blender frame renderer and the overlay/edit script)."""
FPS_R = 10      # render fps (stop-motion feel); output is 30 fps (each frame held 3x)
FPS_O = 30

ROUNDS = [
    dict(n=1, dev='BULL', title='THE BRAZEN BULL', loser='PRIYA', correct=1,
         q='WHAT WAS PLACED UNDER THE BRAZEN BULL?', opts=['ICE', 'FIRE', 'WATER'], picks={'BIGRON': 1, 'DALE': 1, 'PRIYA': 0},
         reveal="A hollow bronze bull. With a fire lit underneath.", ask="What was placed under the Brazen Bull?",
         ans="Fire! Priya... get in the bull.", fact="Ancient Greece. The screams came out of its nostrils.", fact_card='ANCIENT GREECE · 6TH CENTURY BC'),
    dict(n=2, dev='STOCKS', title='THE STOCKS', loser='DALE', correct=0,
         q='WHAT DID CROWDS THROW AT PEOPLE IN THE STOCKS?', opts=['ROTTEN FOOD', 'FLOWERS', 'SNOWBALLS'], picks={'BIGRON': 0, 'DALE': 2, 'PRIYA': 0},
         reveal="Locked in public. For the whole town to see.", ask="What did crowds throw at people in the stocks?",
         ans="Rotten food! Dale... snowballs? Into the stocks.", fact="Shame was the punishment. Whole villages joined in.", fact_card='MEDIEVAL EUROPE · PUBLIC SHAMING'),
    dict(n=3, dev='MAIDEN', title='THE IRON MAIDEN', loser='BIGRON', correct=1,
         q='TRUE OR FALSE: THE IRON MAIDEN WAS WIDELY USED IN MEDIEVAL TIMES.', opts=['TRUE', 'FALSE'], picks={'BIGRON': 0, 'DALE': 1, 'PRIYA': 1},
         reveal="An iron cabinet lined with spikes. Or so they say.", ask="True or false. The Iron Maiden was widely used in medieval times.",
         ans="False! It was mostly a myth. But Ron... rules are rules.", fact="Mostly an 1800s invention. Tonight it's real.", fact_card='THE MYTH · INVENTED IN THE 1800S'),
]
NAMES = {'MAX': 'MAX', 'BIGRON': 'BIG RON', 'DALE': 'DALE', 'PRIYA': 'PRIYA'}
BLURB = {'BIGRON': "Big Ron. Confident. Usually wrong.", 'DALE': "Dale. Brought snacks. Nervous.", 'PRIYA': "Priya. Reads the footnotes."}

def build():
    shots = []
    def add(id, dur, kind, **kw): shots.append(dict(id=id, dur=dur, kind=kind, **kw))
    add('cold', 2.5, 'cold')
    add('logo', 2.5, 'logo')
    add('intro', 5.0, 'max_med', caps=[(0, 2.3, "Welcome back to LOCKED IN!", 'MAX'), (2.4, 5.0, "Where a wrong answer gets you... locked in.", 'MAX')])
    add('meet', 6.0, 'meet', caps=[(0, 2, BLURB['BIGRON'], 'MAX'), (2, 4, BLURB['DALE'], 'MAX'), (4, 6, BLURB['PRIYA'], 'MAX')])
    add('rules', 3.6, 'max_med', caps=[(0, 1.7, "Right answer? You're safe.", 'MAX'), (1.8, 3.6, "Wrong answer? Meet the machine.", 'MAX')])
    for R in ROUNDS:
        n = R['n']
        add(f'r{n}_dev', 3.2, 'device', R=R, caps=[(.3, 3.2, R['reveal'], 'MAX')])
        add(f'r{n}_q', 4.2, 'question', R=R, caps=[(.2, 4.0, R['ask'], 'MAX')])
        add(f'r{n}_lock', 3.3, 'lockin', R=R)
        add(f'r{n}_ans', 3.6, 'answer', R=R, caps=[(.2, 3.6, R['ans'], 'MAX')])
        add(f'r{n}_pun', 7.0, 'punish', R=R, caps=[(5.3, 7.0, R['fact'], 'MAX')])
    add('outro', 6.0, 'outro', caps=[(0, 3, "Three rounds. Three machines.", 'MAX'), (3.1, 6, "See you next time on LOCKED IN.", 'MAX')])
    t = 0.0
    for s in shots:
        s['t0'] = t; t += s['dur']; s['t1'] = t
        s['frames'] = int(round(s['dur'] * FPS_R))
        s['caps_abs'] = [(s['t0'] + a, s['t0'] + b, txt, who) for (a, b, txt, who) in s.get('caps', [])]
    return shots, t

SHOTS, TOTAL = build()
if __name__ == '__main__':
    print(len(SHOTS), TOTAL, sum(s['frames'] for s in SHOTS))
