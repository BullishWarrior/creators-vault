import {SERIES} from '../src/det/Episode';
console.log(JSON.stringify(SERIES.map((e) => ({n: e.n, length: e.length, subs: e.subs, vote: e.vote.T, freeze: e.freeze, recap: e.recap ? e.recap.T : null, shots: e.shots.map((s) => [s.from, s.to])}))));
