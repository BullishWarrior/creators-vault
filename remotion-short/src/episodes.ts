// Story-mode series: add an episode = add an object here. Each scene picks a 3D set.
export type SceneKind = 'hut' | 'bedroom' | 'water' | 'creature';
export type Scene = {kind: SceneKind; seconds: number; lines: string[]; red?: number[]};
export type Episode = {id: string; title: string; subtitle: string; scenes: Scene[]};

export const episodes: Episode[] = [
  {
    id: 'ep1-the-bricks',
    title: 'THE TOKOLOSHE',
    subtitle: 'EPISODE 1 · THE BRICKS',
    scenes: [
      {kind: 'hut', seconds: 6, lines: ['YOUR GRANDMOTHER', 'HAS ONE RULE.', 'NEVER BREAK IT.']},
      {kind: 'bedroom', seconds: 6, lines: ['SHE RAISES YOUR BED', 'ON BRICKS.', 'EVERY NIGHT.']},
      {kind: 'water', seconds: 6, lines: ['THE WATER IN THE CUP', 'MOVES BY ITSELF.', 'RIPPLES.'], red: [2]},
      {kind: 'creature', seconds: 7, lines: ['SMALL. OLD AS THE HILLS.', 'IT CAN ONLY REACH', 'WHAT IS LOW.'], red: [2]},
    ],
  },
  {
    id: 'ep2-the-rule',
    title: 'THE TOKOLOSHE',
    subtitle: 'EPISODE 2 · THE RULE (DRAFT)',
    scenes: [
      {kind: 'hut', seconds: 6, lines: ['THE NEXT NIGHT,', 'THE BRICKS WERE GONE.']},
      {kind: 'bedroom', seconds: 6, lines: ['YOUR FEET', 'HIT THE FLOOR.', 'SOMETHING HOLDS THEM.'], red: [2]},
    ],
  },
];
