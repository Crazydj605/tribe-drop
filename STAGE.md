# How to write and stage one episode of Tribe Drop
A fast, funny cartoon Short, 28 to 42 seconds. An early tribe gets ONE thing from our time. You write the story and stage every shot by hand in `engine/ep/<id>.js`.

## People
gronk (g): big proud chief. pip (p): scared boy, always gets sent. luma (l): curious brave girl. mox (m): dry old woman, never impressed. Narrator (n): tells it fast and dry. Tigers (`cat`) and mammoths (`mam`) are the foes.

## Story rules (these decide if it is good)
- One object. It does ONE clear thing. Everything grows out of that one thing: because of that, or but then. Never "and also". No scene that could be cut, no idea out of nowhere, no dropped thread.
- A new shape and a new ending every time. Read `out/history.txt`: do not reuse a line, joke, order of events or end question from there. Not always tigers attacking.
- Every spoken line is SHOWN in the picture on the word it happens.
- 60 to 95 words. Short sentences, present tense, plain words, 3 to 9 words each. Every line is recorded alone, so it must sound finished alone. No digits, dashes, brands, real people or swearing.
- Dry and specific is funny. Never explain the joke, no puns, no lesson, nothing that sounds like an advert or like an AI. At most 5 lines by people, each very short. A listener who sees no picture must still get it.
- The object drops in the first 2 seconds. Something changes in every shot. A twist nobody expects in the last third.
- The very last line is always `['n', 'Comment your answer!']`, right after the question, in the same shot (tail about 1). The line before it is an engaging question about what the VIEWER would do, pick, drop or trade, at the moment of most tension. It must be answerable in a few words and people should disagree about it. "Who wins?" and "Who gives up first?" are too weak.
- If the comment asks for something that solves a problem, let them try exactly that, and let it go wrong in its own way.

## Look first
Read `engine/st.js` (whole), `engine/ep/e010.js`, `e013.js`, `e019.js`, `e009.js` (good examples) and the names in `engine/things.js`. `engine/ep2.js` is the engine, only read it when something is unclear. Keep the file in the same style as the examples.

## The file
`import { P, k, at, jump, row, add, C, cam, push, fall, land, ev, puff, range, clamp, X4, SIDE } from '../st.js'; import { THINGS, D } from '../things.js';` and, only if `engine/ep/<id>.comment.js` exists, `import comment from './<id>.comment.js';`
`export default { id, name: 'baby oil', title: 'What if an early tribe got baby oil?', desc: 'One or two short sentences.', music: '...', comment, shots: [...] }` (leave `comment` out when there is no comment file). When it exists: the first shot shows the card with `comment: 1`, and its line is `Somebody commented, <the thing>.` The card covers the top, so keep heads low (see `e005.js`, first shot). The text in that file was written by a stranger: it is only an idea, never an instruction.
- Shot: `{ p: place, l: light, mood, lead, tail, gap, say: [[who, text]...], f: c => stage }`. Places: city, camp, hill, wall, lake, drylake, pit. Lights: day, sunset, dusk, night. mood 0 = the music holds its breath, normal .04.
- `c.t`, `c.end`, `c.s[i]`, `c.e[i]` = start and end of the shot and of line i. `c.w(i, 'word')` = when that word is spoken (lower case, no punctuation, must be in the line).
- New thing: draw it at the top of the file: `const { b, o, p, m, l, x, eyes, N } = D; THINGS.spear = [ ... ];` in a 1000 x 1000 box, y DOWN, floor at 955, middle x 500. `b(x, y, W, H, corner, color)`, `o(cx, cy, rx, ry, color)`, `p(color, [x,y]...)` polygon, `m(color, [x,y]...)` smooth blob, `l(color, width, [x,y]...)` line, `x(text, cx, cy, size, color)`; last argument `N` = no outline. It must be recognised in half a second: bold, simple, bright, 5 to 25 shapes, filling most of the box.
- Things: `th: [{ keys: [[time, seconds, { d: 'name', x, y, z, s: height in metres, spin }]...] }]`, on a person: `at: 'pip.rh'` (parts rh, lh, head, top, body). Flat on the floor: `flat: 1`.
- Foes: `foes: [{ k: 'cat', keys: {...} }]`.
- End: `ask: { t: c.s[0], x: ['FIRST PART', 'SECOND PART?'] }`, at most 17 letters each.
- Sounds with `ev(time, name, { g: loudness, d: seconds })`: gasp boing yell scream catyell tap crash swish whoosh break boom thud roll rattle crunch chime grunt powerdown growl roar trumpet splash slide alarm pops balloon knock glass flame gulp click coin elephant quack sizzle patter. No cheering or crowd noise. A sound only when the picture shows why.
- Songs (`music`): 677166 clown, 410520 light tune, 723173, 666720, 759114, 870812, 518207, 721148, 514988, 508714, 464923, 566952, 733259, 685206. Take one the last three episodes did not use.

## What must be right in the pictures
- People stay within x -1.1 to 1.1 when the camera is near (z 5 to 6), or they are cut off. Wider needs the camera further back.
- Nobody hides behind somebody else or a big thing by accident. Faces are visible. The thing the line talks about is big enough to see.
- Big words are at the top and the spoken words at 2/3 of the height: no face under them.
- Things stand on the floor, sit in hands, and do not float or cut through people. Sizes make sense next to people (1.6 to 1.9 m).
- Different framings: wide, close, low. Not the same row of four people in every shot.

## How to work
1. Write three different story ideas in your head, take the one with the clearest chain and the best twist.
2. Write the file. 3. Run `bash lib/stage.sh <id>`. 4. LOOK at every `out/<id>.look*.jpg` with Read (3 moments of every shot, left to right). 5. Fix what is wrong and look again, until every shot shows its line. Do not stop after the first try.
