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
2:[S('p2_hook',12,[L('12_0',.35),F('riser',.8,.5)],.5,push=(1,1.12)),
   CARD(2,'HE DANCES FIRST'),
   S('p2_dream',12,[L('10_2',.3)],.25,push=(1,1.06)),
   S('p2_good',12,[L('15_0',.05)],.25),
   S('p2_wearing',12,[L('12_1',.15)],.3,push=(1,1.07)),
   S('p2_red',12,[L('10_3',.25)],.5,push=(1,1.12)),
   S('p2_behind',12,[F('boom',0,1),F('bell',.1,1),L('09_1',1.0)],.5,push=(1,1.06)),
   S('p2_locked',12,[F('rattle',0,1.3),L('16_0',.5)],.3,shake=.35),
   S('p2_vesper',12,[L('11_1',.4)],.1,push=(1,1.08)),
   S('p2_story',12,[L('11_2',.1)],.25,cuts=[('p2_past',.2,4.45)],push=(1,1.12)),
   S('p2_ifhe',12,[L('12_2',.1)],.2),
   S('p2_dinner',12,[L('11_3',.15)],.25,push=(1,1.14)),
   S('p2_pieces',12,[L('11_4',.1)],.3,push=(1,1.06)),
   S('p2_theo',12,[L('12_3',.2)],.2,push=(1,1.05)),
   S('p2_selfie',24,[L('15_1',.15)],.3,music=('dance',.5,1500),rec=1,off=10),
   S('p2_run',12,[L('13_0',.05)],.1,shake=.5,music=('dance',.35,900)),
   S('p2_kind',24,[L('15_2',.2)],.15,music=('dance',.9,None),push=(1,1.08)),
   S('p2_stop',24,[F('neck',.1,1.5),F('growl',.35,.9)],-1.5,push=(1,1.10)),
   S('p2_eat',24,[F('growl',0,1.2),F('bite',.18,1.1),F('boom',.55,1)],-1.5,shake=1.2,black=.62),
   S('p2_vote',12,[L('12_4',.7),L('12_5',.9)],1.6,music=('dance',.14,600),vote=(2,'12_5',7))],
3:[S('p3_hook',12,[F('clank',.75,.9),F('clank',1.75,.9),F('clank',2.75,.9),F('clank',3.75,.9),F('clank',4.75,.9),L('14_0',.25)],.5,push=(1,1.08)),
   CARD(3,'LAST DANCE'),
   S('p3_ring',12,[L('16_1',.2)],.2,push=(1,1.06)),
   S('p3_all',12,[L('17_0',.05)],.25),
   S('p3_yeah',12,[L('16_2',.45)],.7,music=('piano',.7,None),push=(1,1.10)),
   S('p3_bell',24,[F('bigbell',.55,1.35),F('boom',.55,.9),F('flicker',1.5,.8)],-2.7,shake=.3),
   S('p3_chase',24,[F('heavyrun',0,1.5),F('growl',.9,1)],-2.4,music=('chase',.8,None),shake=.5),
   S('p3_slow',12,[L('13_1',.05)],.15,music=('chase',.5,None),shake=.25),
   S('p3_wont',12,[L('16_3',.15)],.25,music=('dance',.4,900),off=10,push=(1,1.09)),
   S('p3_what',12,[L('17_1',.03)],.1,music=('dance',.4,900)),
   S('p3_go',24,[L('16_4',.1)],1.7,music=('dance',.8,None),push=(1,1.07)),
   S('p3_lift',24,[F('elevator',.6,1.6),L('18_0',.7),F('bite',4.15,.35)],2.4,music=('dance',.5,900),musicend=3.9),
   S('p3_home',12,[L('14_1',.5),L('17_2',.35)],.3,'night',push=(1,1.05)),
   S('p3_door',12,[F('rattle',-.2,.0),L('18_1',.9)],.5,'night',push=(1,1.10)),
   S('p3_bags',12,[L('16_5',.35),F('bell',3.5,.9)],.9,'night',push=(1,1.16)),
   S('p3_stop',12,[L('14_2',.2)],.4,'night',push=(1,1.09)),
   S('p3_vote',12,[L('14_3',.3)],1.6,'night',music=('dance',.25,800),vote=(3,'14_3',0),push=(1,1.04)),
   S('p3_end',24,[F('neck',0,1.5),F('growl',.3,1),F('bigbell',1.25,1.35)],-1.6,'night',shake=.3,black=1.25),
   S('endcard',0,[F('boom',0,.8)],-2.2,None,card=(0,'TO BE CONTINUED'))]}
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
