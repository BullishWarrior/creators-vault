import json,sys
from pathlib import Path
p=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))
a,b=p['opening_state'],p['closing_state']
c=p['character']
e=p['events_seconds']
s=p['plot']
def require(condition,message):
    if not condition: raise ValueError(message)
require(7<=c['height_cm']/c['head_cm']<=8,'Check adult head scale')
require(0<c['knee_cm']<c['hip_cm']<c['height_cm'],'Check joints')
old=a['known_slots']
new=s['reveal_order_this_episode']
require(len(new)==1 and new[0] not in old,'Earn exactly one fresh slot')
require(sorted(b['known_slots'])==sorted(old+new),'Carry forward all clues')
require(all(1<=n<=len(s['private_answer']) for n in old+new),'Unknown slot')
require(not b['masked'],'Mask must stay off')
if a['masked']:
    require(0<=e['mask_pull']<e['mask_clear']<e['challenge_start'],'Clear mask first')
require(len(e['word_reveals'])==1 and 0<=e['challenge_start']<e['word_reveals'][0]<p['duration_seconds'],'Check reveal time')
print('Day',p['day'], ' '.join(w if i in b['known_slots'] else '___' for i,w in enumerate(s['private_answer'],1)))
