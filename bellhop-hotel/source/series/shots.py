"""The edit of the 3-part video series: every shot, its lines and its sounds. Shared by the renderer (series.py) and the mixer (mix.py)."""
import json,os,math
LINES=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/lines.json')); FPS=24
def L(i,gap=.25): return('say',i,gap)
def F(n,t,v=1,**k): return('fx',n,t,v,k)
# name, frames per second it is drawn at, items, seconds after the last line (or total length if tail<0), room tone, music, screen effects
def S(n,fps,items,tail=.35,amb='hotel',music=None,**fxs): return dict(name=n,fps=fps,items=items,tail=tail,amb=amb,music=music,fx=fxs)
CARD=lambda k,t: S(f'card{k}',0,[F('boom',0,.9),F('bell',.12,.9)],-1.7,None,card=(k,t))
PARTS={
1:[S('p1_hook',24,[L('00_0',.55)],.75,music=('dance',.55,900),push=(1,1.10)),
   CARD(1,'THE MIRROR'),
   S('p1_town',12,[L('02_0',.4)],.3,'town',('piano',.5,None),push=(1,1.05)),
   S('p1_where',12,[L('06_0',.1)],.25,'town',push=(1.03,1.06)),
   S('p1_afford',12,[L('07_0',.05)],.35,'town',push=(1,1.07)),
   S('p1_leave',12,[L('08_0',.1),L('08_1',.45)],.3,'town',push=(1,1.08)),
   S('p1_car',24,[F('boom',0,.35)],-2.4,'night',('piano',.35,None)),
   S('p1_vesper',12,[F('bell',.05,.8),L('05_0',.7)],.3,push=(1,1.12)),
   S('p1_where2',12,[L('03_0',.1)],.25),
   S('p1_resting',12,[L('11_0',.3)],.55,push=(1.05,1.16)),
   S('p1_surprise',12,[L('04_0',.15),L('09_0',.12)],.3),
   S('p1_painting',12,[L('10_0',.35),F('boom',2.55,.4)],.9,push=(1,1.08)),
   S('p1_nights',12,[F('bell',.2,.45),F('bell',1.35,.45),F('bell',2.5,.55),F('riser',2.6,.35),L('06_1',.3)],.5,push=(1,1.05),nights=(.25,1.4,2.55)),
   S('p1_mirror',24,[F('flicker',.95,.7),F('riser',1.2,.5)],-5.2,music=('dance',.95,None),push=(1,1.16)),
   S('p1_neck',24,[F('neck',.7,1.5),F('growl',3.2,.6),F('bell',4.7,1.1),F('vanish',3.75,1)],-6.0,push=(1,1.07)),
   S('p1_scream',24,[F('scream',.05,1.25),F('boom',0,.8)],-1.5,shake=1),
   S('p1_run',24,[F('kidrun',.0,1.4),F('scream',-1.35,.35)],-1.6,shake=.4),
   S('p1_daddy',12,[L('01_0',.05),L('07_1',.2)],.3,push=(1,1.05)),
   S('p1_dancing',12,[L('10_1',.2),F('bell',1.9,.55)],1.5,push=(1,1.10)),
   S('p1_vote',12,[L('06_2',.3)],1.6,music=('dance',.42,700),vote=(1,'06_2',7),push=(1,1.06))],
2:[S('p2_hook',24,[L('12_0',.35),F('swell',-.2,.75,fi=.6),F('whoosh',1.35,.35),F('neck',3.6,1.1)],.85),
   CARD(2,'HE DANCES FIRST'),
   S('p2_dream',24,[L('10_2',.3),F('rustle',2.2,.3,pan=-.2),F('rustle',3.8,.25)],.3),
   S('p2_good',24,[L('15_0',.05),F('rustle',.95,.3)],.3),
   S('p2_wearing',24,[L('12_1',.15),F('dread',0,.5,fi=1,d=3),F('heavystep',.55,.5),F('heavystep',1.75,.65)],.3),
   S('p2_red',24,[L('10_3',.25),F('riser',-1.5,.7),F('heart',.2,.8,d=4.4,fi=1)],.55),
   S('p2_behind',24,[F('sting',-.30,.95),F('boom',0,.7),F('flicker',.05,.5),F('gasp',-.25,.55),L('09_1',1.0),F('heart',1.6,.7,d=4,fi=.8),F('neck',1.0,.7),F('neck',3.4,.9),F('breath',1.9,.35,d=3)],.6),
   S('p2_locked',24,[F('rattle',0,1.2,d=1.6,fo=.3),F('rattle',2.55,1.4),F('boom',2.95,.6),L('16_0',.5)],.35),
   S('p2_vesper',24,[L('11_1',.4),F('candle',0,.5,d=5.4,fi=.5,fo=.3),F('dread',.3,.35,d=5,fi=2,fo=.6)],.2),
   S('p2_story',24,[L('11_2',.1),F('candle',0,.4,d=1.9),F('gramo',1.75,1.15,s=.9,d=2.95,fi=.15,fo=.25),F('stopm',4.45,.45),F('belly',4.75,1.1),F('jaw',4.9,.9),F('candle',6.45,.4,d=1.7),F('dance',8.08,.75,s=.45,d=1.75,fo=.15),F('dread',6.4,.6,s=7,d=5,fi=1.5,fo=.4),F('boom',9.86,.7)],.35,cuts=[('p2_past',1.88,4.60),('p2_hungry',4.60,6.42),('p2_always',8.12,9.84)]),
   S('p2_ifhe',24,[L('12_2',.1),F('heart',0,.45,d=2.3)],.25),
   S('p2_dinner',24,[L('11_3',.15),F('candle',0,.5,d=4.2,fo=.05),F('dread',0,.6,s=9,d=5.4,fi=.6),F('boom',1.35,.55),F('puff',4.15,.9),F('vanish',4.2,.35)],.55),
   S('p2_pieces',24,[L('11_4',.1),F('magic',.4,.8),F('clank',.5,.25),F('clank',.7,.25),F('clank',.9,.25),F('clank',1.1,.25),F('clank',1.3,.25),F('assemble',3.25,1.0),F('bigbell',4.38,.8),F('whoosh',4.0,.5),F('elevator',5.2,.45)],.5),
   S('p2_theo',24,[L('12_3',.2),F('walk',0,.95,d=4.8),F('hum',0,.35,d=4.8,fi=.5)],.3),
   S('p2_selfie',24,[L('15_1',.15),F('live',.1,.55),F('live',1.6,.35,s=2)],.35,music=('dance',.5,1500),live=1,off=10),
   S('p2_run',24,[L('13_0',.05),F('sprint',-.6,1.2),F('breath',.4,.4),F('riser',.2,.5)],.1,music=('dance',.35,900)),
   S('p2_kind',24,[L('15_2',.2),F('live',.4,.3)],.2,music=('dance',.9,None),live=2),
   S('p2_face',24,[F('stopm',0,1.0),F('heart',.45,1.2,d=1.4),F('dread',.4,.8,s=12,d=1.5,fi=.3)],-1.75),
   S('p2_stop',24,[F('neck',-.05,1.0,d=.7,fo=.1),F('crack',.5,1.3),F('clunk',.55,1.0,pan=-.1),F('clunk',.85,1.1),F('clunk',1.15,1.2),F('clunk',1.45,1.4),F('jaw',.65,1.2),F('dread',0,.8,s=13,d=2.1),F('live',.1,.35)],-2.0,live=3),
   S('p2_eat',24,[F('lunge',-.15,1.35,d=1.05,fo=.03),F('heavyrun',-.2,1.1,d=1.1,fo=.03),F('scream2',.18,.55,d=.68,fo=.03),F('bite',.72,1.3),F('boom',.80,1.1),F('drop',1.15,1.2)],-2.2,black=.88,ended=1.0),
   S('p2_vote',24,[L('12_4',.7),L('12_5',.9),F('hum',0,.4,d=11.5,fi=.6),F('breath',1.0,.5),F('dread',2.4,.45,d=9,fi=3,fo=.5),F('beep',.05,.30),F('beep',1.05,.3),F('beep',2.05,.3),F('beep',3.05,.2),F('beep',4.05,.2),F('flicker',7.9,.6),F('tick',8.1,.8,d=3.6,fo=.2)],2.2,music=('dance',.16,700),vote=(2,'12_5',7))],
3:[S('p3_hook',24,[L('14_0',.25),F('slam',.33,.75),F('clank',.78,.8),F('clank',1.23,.8),F('slam',1.68,.7),F('assemble',1.95,.25,d=.5),F('slam',2.33,1),F('bell',2.36,.75),F('magic',2.4,.4,d=1.6,fo=.5),F('dread',3.4,.6,s=5,d=3.8,fi=1.2,fo=.2),F('clunk',4.73,.55),F('clunk',5.10,.7),F('clunk',5.46,.85),F('clunk',5.80,1),F('growl',6.05,.7)],.6),
   CARD(3,'LAST DANCE'),
   S('p3_ring',24,[L('16_1',.2),F('dread',0,.35,s=2,d=3.2,fi=.6),F('rustle',.05,.3)],.2),
   S('p3_all',24,[L('17_0',.05),F('rustle',2.75,.3)],.25),
   S('p3_yeah',24,[L('16_2',.35),F('heart',.9,.7,d=1.9,fi=.3)],.75,music=('piano',.7,None)),
   S('p3_bell',24,[F('whoosh',.02,.5),F('bigbell',.50,1.35),F('slam',.49,.8),F('shock',.54,1),F('gasp',.62,.45),F('flicker',.7,.6,d=.9),F('clunk',1.44,1)],-2.2),
   S('p3_come',24,[F('heavyrun',0,1.0,s=.4),F('lunge',.1,.6,d=1.8),F('clunk',.2,.6),F('clunk',.62,.7),F('clunk',1.05,.8),F('clunk',1.45,.9)],-1.9,music=('chase',.8,None)),
   S('p3_chase',24,[F('heavyrun',0,1.3),F('sprint',0,.55),F('kidrun',.1,.6),F('breath',0,.35),F('growl',.9,1)],-2.4,music=('chase',.85,None)),
   S('p3_slow',24,[L('13_1',.05),F('mash',-.7,.8),F('mash',.15,.7,s=.6),F('dial',.95,.6),F('heavystep',2.9,.35)],.15,music=('chase',.5,None),cuts=[('p3_dial',.98,1.90)]),
   S('p3_wont',24,[L('16_3',.15),F('heart',.2,.6,d=3.6,fi=.4),F('heavystep',1.0,.3),F('heavystep',2.0,.3),F('swell',2.2,.55,fi=.5,d=2.1)],.25,music=('dance',.4,900),off=10),
   S('p3_what',24,[L('17_1',.03),F('rustle',.6,.4)],.1,music=('dance',.4,900)),
   S('p3_go',24,[L('16_4',.1),F('tap',.2,.5,d=4.4),F('whoosh',.05,.4),F('kidrun',2.35,.8),F('magic',0,.15)],1.6,music=('dance',.95,None)),
   S('p3_go2',24,[F('whoosh',-.05,.4),F('tap',0,.55,s=2.2,d=2.5),F('heavystep',.5,.45),F('heavystep',1.5,.45),F('growl',1.1,.35)],-2.5,music=('dance',.95,None)),
   S('p3_lift',24,[F('ding',.35,.6),F('elevator',.95,1.3,d=3.4,fo=.1),L('18_0',.5)],1.25,music=('dance',.6,900)),
   S('p3_after',24,[F('clunk',-.02,.6),F('stopm',.0,.5,d=.6),F('bite',.60,1.0),F('jaw',.55,.4),F('gasp',.75,.55),F('flicker',.65,.5,d=.7),F('liftin',.9,.7,s=1.2,fi=.4,fo=.4)],-3.0,music=None),
   S('p3_street',24,[F('stonewalk',0,.8,d=2.4)],-2.4,'night',music=('piano',.6,None)),
   S('p3_home',24,[L('14_1',.2),F('stonewalk',0,.7,s=2.2,d=1.8,fo=.4),L('17_2',.45),F('dread',3.6,.7,s=6,d=2.9,fi=.8,fo=.4),F('musicbox',4.3,.35,d=1.5,fo=.3)],.45,'night',music=('piano',.45,None),cuts=[('p3_window',4.42,5.50)]),
   S('p3_door',24,[F('doorcreak',-.1,1.4,d=.62,fo=.05),F('doorcreak',-.12,1.4,d=.62,fo=.05),F('flicker',.44,.6,d=.2),F('clunk',.60,.8),F('swell',.1,.35,d=1.6,fi=.4),L('18_1',.95),F('kidrun',1.05,.6,d=1.2,fo=.3)],.45,'night'),
   S('p3_bags',24,[L('16_5',.35),F('dread',0,.5,s=4,d=4.4,fi=.8),F('neck',.4,.5,d=1.6,fo=.4),F('crack',3.10,.9),F('bell',3.52,.9)],1.0,'night'),
   S('p3_stop',24,[L('14_2',.2),F('heart',0,.34,d=4,fi=.4),F('clunk',2.93,.4),F('clunk',3.06,.4),F('clunk',3.19,.6),F('clunk',3.42,.85)],.5,'night'),
   S('p3_vote',24,[L('14_3',.3),F('tap',.4,.35,d=4.6),F('tick',3.95,.45,d=3.3,fo=.2)],2.2,'night',music=('dance',.30,800),vote=(3,'14_3',0)),
   S('p3_end',24,[F('stopm',-.02,.6),F('crack',.36,.9),F('crack',.71,1),F('crack',1.01,1.1),F('flicker',.95,.5,d=.4),F('clunk',1.29,1),F('chuckle',1.42,.9),F('sting',2.30,.7),F('bigbell',2.32,1.2)],-2.75,'night',black=2.34),
   S('endcard',0,[F('boom',0,.8)],-2.4,None,card=(0,'TO BE CONTINUED'))],
4:[S('lg_dance',24,[F('squeaks',.155+.5*i,(1,.75,.4)[i%3],s=(.78,1.48,1.78)[i%3],d=.24,pan=.25) for i in range(8)],-4.25,music=('dance',1,None)),
   S('lg_fall',24,[F('squeaks',.155,.75,s=1.48,d=.24,pan=.25),F('whoosh',.50,.6),F('burst',1.22,1.2,s=1.32,d=2.2,fo=.6),F('boom',1.25,.8),F('puff',1.27,.5),F('duck',2.12,.9,pan=-.1)],-2.75,music=('dance',1,None),musicend=1.25),
   S('lg_freeze',24,[F('hum',0,.35),F('crack',.95,.55,pan=-.3),F('crack',1.7,.65,pan=-.3),F('crack',2.62,1,pan=-.3),F('sting',2.66,.55)],-3.25,None),
   S('lg_zip',24,[F('whimper',.10,.7),F('clunk',.98,.45),F('zip',1.0,1.2,s=.33),F('tap',2.72,.4),F('squeaks',3.26,.5,s=1.48,d=.24)],-4.1666,None),
   S('lg_pick',24,[F('heavystep',.28,1.1),F('heavystep',.60,1.15),F('heavystep',.93,1.2),F('heavystep',1.25,1.3),F('rattle',1.88,.8,d=.5),F('gasp',2.0,.45),F('chuckle',2.2,.8)],-3.1666,None),
   S('lg_carry',24,[F('heavystep',.20+.435*i,1.1-.13*i) for i in range(7)]+[F('whimper',.35,.55),F('clunk',.75,.7),F('clunk',1.35,.75),F('clunk',1.95,.8),F('clunk',2.45,.9)],-3.0,None),
   S('lg_end',24,[F('bite',.12,1.3),F('duck',.32,.6),F('whoosh',.90,.35),F('tap',1.70,.9),F('bigbell',2.46,1.2)],-2.8333,None,black=2.5)],
9:[S('lg_sheet',24,[],-1,None),S('gary_hotel',24,[],-2,None)]}
def timeline(p):
    """-> [(shot, start, length, lines=[(id,t0,t1)] , fx=[(name,t,vol)])], every start on the 24 fps grid (12 for the slower shots)"""
    T=0; out=[]; prev=None; gs=off=0
    for s in PARTS[p]:
        t=0; ls=[]; fx=[]
        for i in s['items']:
            if i[0]=='say': t+=i[2]; d=LINES[i[1]]['dur']; ls.append((i[1],t,t+d)); t+=d
            else: fx.append(i[1:])
        n=-s['tail'] if s['tail']<0 else t+s['tail']; n=math.ceil(n*12-1e-6)/12; m=s['music'] and s['music'][0]
        if m!=prev: gs=T; off=s['fx'].get('off',0)
        prev=m; out.append(dict(shot=s,t0=T,len=n,lines=ls,fx=fx,beat=2*(T-gs+off),mpos=T-gs+off)); T+=n # beat = place in the music, 120 bpm
    return out
if __name__=='__main__':
    N=0
    for p in PARTS:
        tl=timeline(p); print('PART',p,round(tl[-1]['t0']+tl[-1]['len'],1),'s')
        for e in tl: n=round(e['len']*e['shot']['fps']); N+=n; print('  ',e['shot']['name'],round(e['t0'],2),round(e['len'],2),n)
    print('frames',N)
