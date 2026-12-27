"""Voices for one episode. python lib/say.py e002 [takes] -> out/<id>/b<beat>_<line>.wav + out/<id>.voice.json. Every line is recorded alone, best of a few takes. Uses the graphics card if there is one."""
import json, os, re, sys, time, pathlib; root = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(root / 'lib'), str(root / 'film')]
if (root / 'tools/hf').exists(): os.environ.setdefault('HF_HOME', str(root / 'tools/hf')); os.environ.setdefault('HF_HUB_OFFLINE', '1')
import numpy as np, soundfile as sf
REF = {'narrator': [('t4_y1', 'One year later, nobody is hungry.'), ('t4_y10', 'Ten years later, they have a city.'), ('t4_tig', 'And the tigers never left.')], 'mox': [('t3_hungry', 'Am I hungry?')], 'pip': [('t3_battery', "What's... a battery?")], 'gronk': [('ref_gronk', 'I am the chief. This is my chair. Nobody touches my fish!')], 'luma': [('ref_luma', 'Oh, look at this! I love it. Can we keep it? Please?')], 'ai': [('t3_hello', 'Hello!'), ('t3_turn', 'Do not turn around.')]}
NUM = dict(zip('one two three four five six seven eight nine ten'.split(), '1 2 3 4 5 6 7 8 9 10'.split())); norm = lambda s: [NUM.get(w, w) for w in re.sub(r"[^a-z0-9 ]", '', s.lower().replace('-', ' ')).split()]
class W1:                                                                    # one heard word, small enough to keep
    def __init__(self, q): self.word, self.start, self.end = q.word, float(q.start), float(q.end)
def lines(ep): return {f'b{i}_{j}': (ep.get('voices', {}).get(f'b{i}_{j}') or b.get('voice', 'narrator'), t) for i, b in enumerate(ep['beats']) for j, t in enumerate(b.get('say', []))}
def trim(a, sr):
    h = sr // 100; r = np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, len(a) - h, h)]); on = np.where(r > r.max() * .03)[0]; a = a[max(0, on[0] * h - sr // 40):on[-1] * h + sr // 9].copy(); w = sr // 80; a[:w] *= np.linspace(0, 1, w); a[-w * 3:] *= np.linspace(1, 0, w * 3); return a / np.abs(a).max() * .85
def score(f, a, sr, say, who, W):
    import difflib; from ends import look
    b = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32); b = np.concatenate([b, np.zeros(8000, np.float32)]); ws = [x for s in W.transcribe(b, word_timestamps=True, initial_prompt='Gronk, Pip, Luma, Mox. ' + say)[0] for x in s.words]
    d = look(f) or dict(med=220, end=0, slope=0, tail=0); same = difflib.SequenceMatcher(None, ''.join(norm(' '.join(x.word for x in ws))), ''.join(norm(say))).ratio(); rate = len(say.split()) / (len(a) / sr); ask = say.endswith('?')
    s = (0 if same > .93 else -20 * (1.2 - same)) - (abs(12 * np.log2(max(d['med'], 60) / 220)) * .8 if who == 'narrator' else 0) - (0 if ask else max(0, d['end'] + 4) * 1.5 + max(0, d['slope'] + 1.5)) - max(0, 2.6 - rate) * 3 - max(0, rate - 5) * 2 - max(0, d['tail'] - .06) * 40; return s, same, ws
def entry(who, say, a, sr, w):
    h = sr // 60; dur = len(a) / sr; e = np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, len(a), h)]); e = np.minimum(1, np.convolve(e, [.25, .5, .25], 'same') / np.percentile(e, 93)); T = say.split(); at = (lambda i: w[min(i, len(w) - 1)]) if w else None
    ws = [[t, round(min(float(at(i).start) if w else i * dur / len(T), dur), 2), round(min(float(at(i).end) if w else (i + 1) * dur / len(T), dur), 2)] for i, t in enumerate(T)]; ch, cur = [], []
    for x in ws:
        cur.append(x); tx = ' '.join(y[0] for y in cur)
        if len(cur) == 3 or len(tx) > 10 or x is ws[-1] or x[0][-1] in ',.!?': ch.append(dict(s=tx.upper().rstrip('.,'), a=cur[0][1])); cur = []
    ch[0]['a'] = 0; return dict(who=who, dur=round(dur, 2), env=[round(float(x), 2) for x in e], words=ws, say=say, chunks=ch)
def load(root, gpu, L):
    import torch; from qwen_tts import Qwen3TTSModel; from faster_whisper import WhisperModel
    snap = root / 'tools/hf/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots'; path = str(next(snap.iterdir())) if snap.exists() else 'Qwen/Qwen3-TTS-12Hz-1.7B-Base'
    m = Qwen3TTSModel.from_pretrained(path, device_map='cuda:0' if gpu else 'cpu', dtype=torch.bfloat16 if gpu else torch.float32, attn_implementation='sdpa'); W = WhisperModel('small.en', device='cpu', compute_type='int8'); P = {}
    for who in {w for w, _ in L.values()}:
        bits = [];
        for k, _ in REF[who]: a, sr = sf.read(root / f'film/sound/{k}.wav'); bits += [a, np.zeros(int(sr * .35))]
        P[who] = m.create_voice_clone_prompt((np.concatenate(bits), sr), ' '.join(t for _, t in REF[who]))
    return m, W, P
def main(id, takes=4):
    import torch
    ep = json.load(open(root / f'episodes/{id}.json', encoding='utf8')); L = lines(ep); out = root / 'out' / id; out.mkdir(parents=True, exist_ok=True); gpu = torch.cuda.is_available(); t0 = time.time(); bank = root / 'out/lines'; bank.mkdir(exist_ok=True); import hashlib, pickle; key = lambda k: bank / (hashlib.sha1('|'.join(L[k]).encode()).hexdigest()[:16] + '.pkl'); best = {k: pickle.load(open(key(k), 'rb')) for k in L if key(k).exists()}      # a line that was already said well is used again
    if len(best) < len(L): m, W, P = load(root, gpu, L)
    for n in range(takes):
        todo = [k for k in L if k not in best or (best[k][0] < -4 and not key(k).exists())]           # good enough: no more takes
        for i in range(0, len(todo), 4 if gpu else 2):
            q = todo[i:i + (4 if gpu else 2)]; torch.manual_seed(900 + n)
            for who in dict.fromkeys(L[k][0] for k in q):
                g = [k for k in q if L[k][0] == who]; w, sr = m.generate_voice_clone(text=[L[k][1] for k in g], language=['English'] * len(g), voice_clone_prompt=P[who] * len(g), max_new_tokens=90)
                for k, x in zip(g, w):
                    x = trim(np.asarray(x, float), sr); f = str(out / f'{k}.{n}.wav'); sf.write(f, x, sr); s, same, ws = score(f, x, sr, L[k][1], who, W)
                    if k not in best or s > best[k][0]: best[k] = (s, same, ws, x, sr)
    V = {}
    for k, (who, say) in L.items(): s, same, ws, x, sr = best[k]; same > .93 and pickle.dump((s, same, [W1(q) for q in ws], x, sr), open(key(k), 'wb')); sf.write(out / f'{k}.wav', x, sr); V[k] = entry(who, say, x, sr, ws); print(f'{k:6} {who:8} {s:6.1f} heard {same:.2f} {len(x) / sr:.1f}s {say}')
    json.dump(V, open(root / f'out/{id}.voice.json', 'w')); bad = [k for k in L if best[k][1] < .8]; print('voices', round(time.time() - t0), 's', 'BAD ' + str(bad) if bad else 'all clear'); return not bad
if __name__ == '__main__': sys.exit(0 if main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4) else 1)
