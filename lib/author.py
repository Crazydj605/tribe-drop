"""python lib/author.py e020 "stone spears"   Claude writes and stages one episode, looks at it, a second Claude who never saw it judges it, then it is fixed. Only the thing's name gets in, no comment, no other keys."""
import json, os, pathlib, re, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent; id, thing = sys.argv[1], sys.argv[2]; assert re.fullmatch(r'e\d{3,5}', id) and re.fullmatch(r"[A-Za-z' -]{2,45}", thing)
env = {k: v for k, v in os.environ.items() if k in ('PATH', 'HOME', 'LANG', 'NO_GPU', 'CLAUDE_CODE_OAUTH_TOKEN')}; F = f'engine/ep/{id}.js'; TIDY = ['--strict-mcp-config', '--setting-sources', '', '--disable-slash-commands', '--output-format', 'json']
def claude(prompt, *args, minutes=40):
    r = subprocess.run(['claude', '-p', '--model', os.environ.get('MODEL') or 'opus', *TIDY, *args], input=prompt, capture_output=True, text=True, cwd=root, env=env, timeout=minutes * 60)
    try: j = json.loads(r.stdout)
    except Exception: sys.exit('claude did not answer: ' + (r.stdout + r.stderr)[-400:])
    u = j.get('usage', {}); print('claude', j.get('subtype'), j.get('num_turns'), 'turns', u.get('output_tokens'), 'tokens out', round(j.get('duration_ms', 0) / 60000, 1), 'min', flush=True)
    if j.get('is_error') and j.get('subtype') == 'success': sys.exit('claude: ' + str(j.get('result'))[:300])
    return j
ok = lambda: subprocess.run(['bash', 'lib/stage.sh', id], cwd=root, env={k: v for k, v in env.items() if 'CLAUDE' not in k}, capture_output=True, text=True)
H = []
for f in sorted((root / 'episodes').glob('e*.json'))[-16:]:
    e = json.loads(f.read_text(encoding='utf8')); H.append(f"{e['title']} (music {e.get('music')})\n  " + ' / '.join(s for b in e.get('beats', []) for s in b.get('say', [])))
(root / 'out').mkdir(exist_ok=True); (root / 'out/history.txt').write_text('\n'.join(H), encoding='utf8')
work = ['--max-turns', '70', '--tools', 'Read,Glob,Grep,Write,Edit,Bash', '--allowedTools', 'Read', 'Glob', 'Grep', f'Write({F})', f'Edit({F})', f'Bash(bash lib/stage.sh {id})']
real = (root / f'engine/ep/{id}.comment.js').exists()
a = claude(f'Read STAGE.md and follow it. Make episode {id}: an early tribe gets "{thing}". ' + (f'It comes from a real comment, engine/ep/{id}.comment.js exists.' if real else 'There is no comment for it, so no comment card and nobody "commented".') + f' You may only write {F} and only run exactly: bash lib/stage.sh {id}', *work)
s = ok(); print(s.stdout[-600:], s.stderr[-300:])
for n in range(2):
    looks = sorted(p.name for p in (root / 'out').glob(f'{id}.look*.jpg')); lines = subprocess.run(['node', '-e', f"import('./engine/st.js').then(async s=>console.log(s.lines((await import('./{F}')).default).map(q=>q.key+' '+q.who+': '+q.text).join('\\n')))"], cwd=root, env={'PATH': env['PATH']}, capture_output=True, text=True).stdout if s.returncode == 0 else ''
    if s.returncode == 0:
        j = claude('You are a picky 16 year old scrolling YouTube Shorts and an animation director in one. You never saw this cartoon. Look at these pictures with Read: ' + ', '.join('out/' + q for q in looks) + '. They show 3 moments of every shot in order, 6 pictures in a row, 2 rows a file (timing of the big words may be a little off, that is fine). The spoken lines (b<shot>_<line>):\n' + lines + '\nSay what is WRONG, most important first, at most 8 points, each with the shot number: story jumps or lines you do not get, jokes that fall flat or sound like an AI wrote them, a line whose action is not visible, cut off or hidden people, things floating or too small to recognise, faces under words, shots that look the same, an end question that nobody would answer. Also compare with out/history.txt: too close to an old one? Be honest and concrete. If it is really good, answer only: GOOD', '--max-turns', '25', '--tools', 'Read', '--allowedTools', 'Read', '--no-session-persistence', minutes=12); say = str(j.get('result', ''))[:6000]; print('--- second look:', say, flush=True)
        if say.strip().strip('.*').upper() == 'GOOD': break
        ask = 'Somebody who never saw it looked at your episode and said:\n' + say + '\nFix what is right about this, story first, also if it means rewriting shots. Then stage it and look again at every picture.'
    else: ask = f'bash lib/stage.sh {id} does not pass: {(s.stdout + s.stderr)[-900:]}\nFix it, then look at every picture.'
    a = claude(ask, '--resume', a['session_id'], *work); s = ok(); print(s.stdout[-600:], s.stderr[-300:])
sys.exit(0 if s.returncode == 0 else 1)
