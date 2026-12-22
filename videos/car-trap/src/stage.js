// Who and what is on the 3D stage in each scene. Positions use the same pixel grid as the cards.
import {ramp} from './kit.jsx';
const P = (x, y, mood='neutral', o={}) => ({type:'person', kind:'marcus', x, y, mood, ...o});
const Dale = (x, y, mood, o={}) => P(x, y, mood, {kind:'dale', ...o});
const Fin = (x, y, mood, o={}) => P(x, y, mood, {kind:'fin', ...o});
const Car = (x, y, s=1, o={}) => ({type:'car', x, y, s, ...o});

export const STAGE = {
  hook: (c,t) => ({env:'lot', actors:[Car(ramp(t,c(5),c(6),1300,1900), 780, 1.2), P(420, 790, t<c(2)?'happy':t<c(5)?'shock':'happy')]}),
  arrive: (c,t) => ({env:'lot', actors: t<c(4)
    ? [Car(1250, 800, 1.1, {color:'#8a93a6'}), P(520, 820, 'sad')]
    : [Car(1150, 800, 1.2), P(ramp(t,c(4),c(4)+1.5,150,430), 820, 'happy'), ...(t>=c(6) ? [Dale(ramp(t,c(6),c(6)+1.2,2100,1660), 820, 'smug', {talk:t>=c(7)})] : [])]}),
  question: (c,t) => ({env:'#3d4d78', actors: t<c(5) ? [P(430, 830, t<c(3)?'happy':'neutral', {talk:t>=c(2)&&t<c(3)}), Dale(1500, 830, 'smug')] : []}),
  office: (c,t) => ({env:'office', desk:true, actors:[P(420, 800, 'sad'), Fin(1650, 800, 'happy')]}),
  addons: (c,t) => ({env:'#f4d9a6', actors:[P(260, 830, t<c(6)?'neutral':'shock', {s:0.95}), Fin(1670, 830, 'smug', {s:0.95})]}),
  rate: (c,t) => ({env:'#cfe0ff', actors: t<c(3) ? [P(960, 880, 'neutral', {s:0.8})] : [Dale(960, 930, 'smug', {s:0.6}), P(1590, 930, t<c(8)?'neutral':'sad', {s:0.6})]}),
  term: (c,t) => ({env:'office', actors:[P(330, 820, t>=c(9)?'happy':'neutral'), Dale(1600, 820, t>=c(8)?'happy':'neutral')]}),
  yoyo: (c,t) => ({env:'#e7d6ff', actors: t<c(7)
    ? [P(520, 850, t<c(2)?'happy':t<c(5)?'shock':'sad'), ...(t<c(2) ? [Car(ramp(t,c(1),c(2),900,1500), 850)] : [])]
    : [P(340, 850, 'neutral', {talk:t>=c(8)&&t<c(9)})]}),
  math: (c,t) => ({env:'#33426a', actors:[P(1550, 860, t<c(6)?'neutral':'shock')]}),
  underwater: (c,t) => ({env:'#d8f0ff', actors:[Car(1420, 850), P(420, 850, t<c(2)?'happy':'shock')]}),
  better: (c,t) => ({env:'#c9efd9', actors:[P(t<c(10)?1580:280, 860, 'happy', {s:t<c(10)?1:0.85})]}),
  words: (c,t) => {
    const w = (a,b) => t>=c(a) && t<c(b);
    const marcus = [[2,3],[3,4],[5,6],[6,7],[7,8],[8,9],[9,10],[11,12]].some(([a,b]) => w(a,b));
    const other = t>=c(7)&&t<c(11) ? Fin : Dale;
    return {env:'office', actors:[P(460, 830, 'happy', {talk:marcus}), other(1460, 830, t>=c(11)?'sad':'neutral', {talk:w(1,2)||w(4,5)})]};
  },
  already: () => ({env:'#ffe2cc', actors:[P(1600, 860, 'neutral')]}),
  outro: (c,t) => ({env:'#3d4d78', actors:[P(420, 850, t<c(4)?'happy':'shock'), ...(t>=c(4) ? [Dale(1620, 850, 'smug', {since:c(4)})] : [])]}),
};
