// Tools for hand-staged episodes (engine/ep/*.js). No three.js in here, so node can read the lines too.
// An episode: { id, title, desc, comment?, music, shots: [ { p: place, l: light, say: [[who, text]...], lead, tail, mood, f: c => stage } ] }
// c = { t, end, s: [start of each line], e: [end of each line], w(line, 'word') } ; stage = { cam: [[t, px,py,pz, lx,ly,lz, fov]...], a: { gronk: keys | { who, keys } }, th: [things], foes: [cats and mammoths], crowd, throne, table, label, ask, dark, slow, blur }
// keys = [[time, seconds it takes, values]...]. A person who moves in x or z walks by itself.
export const EV = []; export const ev = (t, k, o = {}) => EV.push({ t: +t.toFixed(3), k, ...o });
export const puff = (t, x, y, z, w = .5, kick = .1) => ev(t, 'puff', { x, y, z, w, kick });
const B = { eye: 'dot', mouth: 'dash', worry: 0, brow: 0, tilt: 0, lean: 0, crouch: 0, shake: 0, sweat: 0, red: 0, hair: 0, run: 0, hop: 0, lhx: -150, lhy: 250, rhx: 150, rhy: 250, prop: '', stA: 0, front: 0, ly: 0 };
const UP = { lhx: -200, lhy: -150, rhx: 200, rhy: -150 }, HEAD = { lhx: -118, lhy: -120, rhx: 118, rhy: -120 }, CHEST = { lhx: -50, lhy: 130, rhx: 60, rhy: 118 };
export const P = {
  calm: B, lid: { ...B, eye: 'lid' }, smile: { ...B, mouth: 'smile' }, wow: { ...B, eye: 'shock', mouth: 'O', brow: 1 }, huh: { ...B, eye: 'dot', mouth: 'O', brow: .8, tilt: .3 }, stare: { ...B, eye: 'shock', mouth: 'dash', brow: .3 },
  scared: { ...B, eye: 'shock', mouth: 'wave', worry: 1, brow: .6, shake: .5, ...CHEST }, scream: { ...B, eye: 'shock', mouth: 'scream', worry: 1, brow: 1.2, hair: 1, ...UP }, panic: { ...B, eye: 'shock', mouth: 'scream', worry: 1, brow: 1.2, hair: 1, ...HEAD },
  happy: { ...B, eye: 'happy', mouth: 'grin' }, cheer: { ...B, eye: 'happy', mouth: 'scream', hop: 1, ...UP }, proud: { ...B, eye: 'happy', mouth: 'smile', lhx: -110, lhy: 160, rhx: 110, rhy: 160, lean: -.1, brow: .8 }, love: { ...B, eye: 'happy', mouth: 'smile', ...CHEST, tilt: .2 },
  angry: { ...B, eye: 'angry', mouth: 'grit', worry: -1, lhx: -110, lhy: 160, rhx: 110, rhy: 160 }, yell: { ...B, eye: 'angry', mouth: 'scream', worry: -1, ...UP }, sad: { ...B, eye: 'lid', mouth: 'frown', worry: 1, brow: .3, ly: .6 }, cry: { ...B, eye: 'squeeze', mouth: 'frown', worry: 1, sweat: 1, ...CHEST },
  point: { ...B, mouth: 'O', brow: .6, rhx: 250, rhy: 40 }, pointL: { ...B, mouth: 'O', brow: .6, lhx: -250, lhy: 40 }, think: { ...B, mouth: 'dash', brow: .5, rhx: 60, rhy: -30, lhx: -50, lhy: 130, ly: -.4 }, hush: { ...B, eye: 'shock', mouth: 'dash', brow: .5, rhx: 30, rhy: -10, front: 1 }, sleep: { ...B, eye: 'shut', mouth: 'smile', tilt: .3 },
  carry: { ...B, eye: 'dot', mouth: 'smile', lhx: -90, lhy: 90, rhx: 90, rhy: 90, front: 1 }, lift: { ...B, eye: 'happy', mouth: 'grin', lhx: -110, lhy: -260, rhx: 110, rhy: -260, front: 1 }, bow: { ...B, eye: 'shut', mouth: 'smile', crouch: .55, lean: .35 }, kneel: { ...B, worry: 1, crouch: .9, mouth: 'wave', ...CHEST }, dizzy: { ...B, eye: 'squeeze', mouth: 'wave', ...HEAD }, tired: { ...B, eye: 'lid', mouth: 'frown', worry: .6, lean: .15, ly: .5 }, run: { ...B, eye: 'shock', mouth: 'scream', worry: 1, run: 1, lean: .3, lhx: -170, lhy: 40, rhx: 170, rhy: 40 }, grab: { ...B, mouth: 'O', rhx: 190, rhy: 100, lhx: 90, lhy: 110, front: 1 } };
/** one key: k(time, 'pose', {more values}, seconds) */
export const k = (t, pose, o = {}, d = .22) => [t, d, { ...(pose ? P[pose] : {}), ...o }];
/** the first key of a person: at(x, 'pose', {z, ...}) */
export const at = (x, pose = 'calm', o = {}) => [-1, 0, { x, z: .4, ...P[pose], ...o }];
/** hop in the air when something happens */
export const jump = (t, h = .2, o = {}) => [[t, .1, { y: h, ...o }], [t + .13, .13, { y: 0 }]];
/** everybody in one pose: row('calm', {z}) */
export const X4 = { gronk: -.98, pip: -.34, luma: .34, mox: .98 }, SIDE = { gronk: -1.08, pip: -.66, luma: .68, mox: 1.08 };
export const row = (pose, o = {}, x = X4, each) => Object.fromEntries(Object.keys(x).map((n, i) => [n, [at(x[n], n === 'mox' && ['wow', 'scared', 'scream', 'huh'].includes(pose) ? 'lid' : pose, { ...o, ...each?.(n, i) })]]));
export const add = (A, n, ...keys) => { for (const q of [].concat(n)) A[q].push(...keys.map(x => [...x])); return A; };
// cameras: each gives [px,py,pz, lx,ly,lz, fov]
export const C = { wide: [0, 1.5, 7.2, 0, 1.45, 0, 47], mid: [0, 1.35, 5.7, 0, 1.0, 0, 45], low: [0, .7, 5.6, 0, 1.5, 0, 50], far: [0, 2.6, 10, 0, 1.8, 0, 47], top: [0, 5.2, 5.6, 0, .3, 0, 46], close: (x, y = 1.25, z = .4, d = 3.1) => [x + .12, y + .08, z + d, x, y, z, 40], two: (x, y = 1.0, d = 4.3) => [x, y + .25, d, x, y, 0, 42] };
/** camera path: cam([t, C.wide], [t2, C.mid]) */
export const cam = (...q) => q.map(([t, c, o]) => [t, ...c.map((v, i) => v + (o?.[i] || 0))]);
/** slow push in on one framing from the start to the end of the shot */
export const push = (c, f, amt = .93) => [[c.t, ...f], [c.end, ...f.slice(0, 3).map((v, i) => f[3 + i] + (v - f[3 + i]) * amt), ...f.slice(3)]];
/** something falls from the sky and lands at time t */
export const fall = (t, x, y, z, h = 8, d = .45, spin = 1.2) => [[-1, 0, { x: x + .9, y: y + h, z, spin, hide: 1 }], [t - d, 0, { hide: 0 }], [t - d, d, { x, y, spin: 0, lin: 1 }], [t, .06, { sq: .7 }], [t + .06, .3, { sq: 1 }]];
export const land = (t, x = 0, z = .4, big = .22) => { ev(t, 'land'); puff(t, x, .15, z, .7, big); ev(t, 'flash', { g: .6 }); };
export const range = (a, b, s, f) => { const o = []; for (let q = a, i = 0; q < b; q += s, i++) o.push(f(q, i)); return o; };
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
/** all lines of an episode, in order, with their key */
export const lines = E => E.shots.flatMap((s, i) => (s.say || []).map(([who, text], j) => ({ key: `b${i}_${j}`, who: { n: 'narrator', g: 'gronk', p: 'pip', l: 'luma', m: 'mox', ai: 'ai' }[who], text })));
