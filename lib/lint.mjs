// node lib/lint.mjs e020  is this episode file safe to run and does it keep the rules? Written by Claude on GitHub, so it is checked before anything else runs it.
import fs from 'node:fs';
const id = process.argv[2], no = [], src = fs.readFileSync(`engine/ep/${id}.js`, 'utf8');
for (const [, f] of src.matchAll(/\bfrom\s*['"]([^'"]+)['"]/g)) if (!['../st.js', '../things.js', `./${id}.comment.js`].includes(f)) no.push('may not import ' + f);
if ((src.match(/\bimport\b/g) || []).length !== (src.match(/\bfrom\s*['"]/g) || []).length) no.push('only plain "import ... from" lines');
const bad = src.match(/\b(fetch|eval|Function|process|require|window|document|globalThis|global|self|location|XMLHttpRequest|WebSocket|Worker|constructor|__proto__|localStorage|navigator|Buffer|module|exports|setTimeout|setInterval)\b|https?:|sk-ant|\\u|\\x/); if (bad) no.push('not allowed in an episode: ' + bad[0]);
if (src.length > 60000) no.push('file too long');
if (no.length) { console.log('PROBLEMS: ' + no.join('; ')); process.exit(1); }
const { lines } = await import('../engine/st.js'), E = (await import(`../engine/ep/${id}.js`)).default, L = lines(E), n = L.reduce((a, q) => a + q.text.split(/\s+/).length, 0), last = E.shots.at(-1), real = fs.existsSync(`engine/ep/${id}.comment.js`);
if (E.id !== id) no.push('id must be ' + id);
if (!/^What if an early (tribe|chief) got [\w' -]{2,45}\?$/.test(E.title || '')) no.push('title must be: What if an early tribe got ...?');
if (!/^[\w ,.'!?-]{10,140}$/.test(E.desc || '')) no.push('desc: one plain sentence or two');
if (n < 55 || n > 103) no.push(`${n} words, wanted 60 to 95`); if (E.shots.length < 7 || E.shots.length > 13) no.push(E.shots.length + ' shots, wanted 8 to 12');
if (L.at(-1).text !== 'Comment your answer!' || L.at(-1).who !== 'narrator') no.push("the very last line must be ['n', 'Comment your answer!']"); if (!/\?$/.test(L.at(-2).text)) no.push('the line before it must be the question'); if (!/ask:/.test(String(last.f)) ) no.push('the last shot needs ask: { t, x: [..] }');
for (const q of L) { if (!q.who) no.push('unknown voice at ' + q.key); if (!/^[A-Za-z' ,.!?-]+$/.test(q.text)) no.push(`letters only in "${q.text}"`); if (q.text.split(/\s+/).length > 16) no.push(`too long: "${q.text}"`); }
if (real !== !!E.comment) no.push(real ? 'comment is missing: import it from the comment file' : 'no comment allowed: there is none'); if (real && !/comment:\s*1/.test(String(E.shots[0].f))) no.push('the first shot must show the card (comment: 1)');
if (/crowd: *'(cheer)'/.test(src) && 0) no.push('');
if (!fs.existsSync(`film/sound/${E.music}.mp3`) && !fs.existsSync(`../ShortsFactory/assets/music/beds/${E.music}.mp3`)) no.push('music must be one of the songs in STAGE.md');
console.log(no.length ? 'PROBLEMS: ' + no.join('; ') : `rules ok, ${n} words, ${E.shots.length} shots`); process.exit(no.length ? 1 : 0);
