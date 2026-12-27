"""Sound of any episode from the engine's event list. python lib/mix.py e002 -> out/<id>.wav. Real CC0 recordings only, voices always on top."""
import json, subprocess, sys, pathlib, functools, numpy as np, soundfile as sf
root = pathlib.Path(__file__).resolve().parent.parent; id = sys.argv[1]; SR = 48000; E = json.load(open(root / f'out/{id}.events.json')); V = json.load(open(root / f'out/{id}.voice.json')); S = E['start']; D = E['duration']; N = int(D * SR); bed, mus, fx, vo = (np.zeros((N, 2)) for _ in range(4)); SH = E['shots']
@functools.lru_cache(None)
def raw(f, start, af): p = next(q for q in [root / 'film/sound' / (f + '.mp3'), root / '../ShortsFactory/assets/sfx' / (f + '.mp3'), root / '../ShortsFactory/assets/music/beds' / (f + '.mp3')] if q.exists()); return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-af', f'atrim=start={start},{af}', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def rec(f, start=0, sec=None, af='anull'): a = raw(f, start, af); a = a[:int(sec * SR)] if sec else a; return a / np.abs(a).max()
def put(b, a, t, g, i=.004, o=.08):
    k = int(t * SR); a = a[:max(0, N - k)].copy()
    if k < 0 or len(a) < 200: return
    x, y = min(len(a) // 2, int(i * SR) + 1), min(len(a) // 2, int(o * SR) + 1); a[:x] *= np.linspace(0, 1, x)[:, None]; a[len(a) - y:] *= np.linspace(1, 0, y)[:, None]; b[k:k + len(a)] += a * g
def on(a, q=.3): m = np.abs(a).max(1); return a[max(0, int(np.argmax(m > q)) - 60):]
rms = lambda a: a / np.sqrt(np.mean(a ** 2)); pitch = lambda r: f'asetrate={int(44100 * r)},aresample=48000'
def loop(b, f, t, z, g, i=.3, o=.3, af='anull', start=0): x = rms(rec(f, start, None, af)); x = np.tile(x, (int((z - t) * SR / len(x)) + 1, 1))[:int((z - t) * SR)]; put(b, np.tanh(x / 5) * 5, t, g, i, o)
def boing(t, g, up=1.0):                                                      # a real drum skin and wood hit, bent upwards like a spring
    x = on(rec('499537', 0, .5)); n = len(x); k = np.cumsum(np.linspace(.8, 2.1, n) * up); k = k[k < n - 1]; put(fx, np.stack([np.interp(k, np.arange(n), x[:, c]) for c in (0, 1)], 1), t, g, .002, .12)
# places
loop(bed, '587787', 0, D, .010)
for s in SH:
    if s['place'] == 'camp' and s['light'] != 'night': loop(bed, '681367', s['t'], s['end'], .012, .15, .15, start=2)
    # no crowd loop in the city: 678542 is people cheering and clapping (Dominic: 'constant cheering, makes no sense')
# drums: they stop whenever it gets tense
MOOD = dict(stare=0, open=0, danger=0, dark=0, arrive=0, breaks=0, poke=.032, smash=.036, talk=.026, hold=.035, eat=.045, lazy=.03, worship=.04, bounce=.055, ride=.055, everyone=.058, chase=.07, fight=.05, grow=.03, fly=.04, land=0, fix=0); TEMPO = dict(chase=1.35, ride=1.2, bounce=1.15, everyone=1.1, fight=1.2)
EPJ = json.load(open(root / f'episodes/{id}.json', encoding='utf8')); staged = EPJ.get('staged')
if staged and EPJ.get('music'):      # hand-staged: one real song under the whole story, it stops where the story holds its breath (mood 0)
    loop(mus, EPJ['music'], 0, D, .034, .1, .4); g = np.zeros(N); [g.__setitem__(slice(int(q['t'] * SR), int(q['end'] * SR) + 1), 1.0 if q.get('mood', 1) else 0.0) for q in SH]; g = np.convolve(g, np.ones(2400) / 2400, 'same'); mus *= g[:, None]
for s in [] if staged else SH:
    g = MOOD.get(s['move'], .03)
    if g: r = TEMPO.get(s['move'], 1.0); loop(mus, '485479', s['t'], s['end'], g, .01, .1, f'atempo={r}')
    elif s['move'] in ('stare', 'arrive', 'open', 'breaks'): loop(mus, '787636', s['t'], s['end'], .05, .1, .1)
thud = on(rec('732783', 0, 1.0)); swish = on(rec('463763'))[:int(.5 * SR)]; wood = on(rec('443293', 0, .86)); crowd = lambda s, sec: rec('239498', s, sec)
def one(e):
    t, k, g, d = e['t'], e['k'], e.get('g', 1), e.get('d', 1)
    if k == 'cut': put(mus, on(rec('486140', 0, 1.7)), t, .2, .002, .4)
    elif k == 'land': put(fx, on(rec('562198', 0, 2, pitch(.8))), t, .4, .002, .8); put(fx, thud, t, .8, .001, .5); put(fx, on(rec('703248', 0, 2)), t + .1, .25, .002, .8)
    elif k == 'boing': boing(t, .55 * g, .9 + (t * 7 % 1) * .4)
    elif k == 'gasp' or k == 'pop': put(fx, on(rec('764102', 0, 1.4)), t, .26, .01, .4)
    elif k == 'catyell': put(fx, on(rec('675443', 0, 1.0, pitch(1.7))), t, .4, .01, .4)
    elif k == 'yell': put(fx, on(rec('823503', 0, 1.2)), t, .36, .01, .25)
    elif k == 'scream': put(fx, on(rec('823503', 0, 1.0)), t, .3, .01, .4); put(fx, on(rec('764102', 0, 1.2)), t, .25, .01, .5)
    elif k == 'tap': put(fx, on(rec('334679', 0, .25)), t, .2)
    elif k == 'crash': put(fx, on(rec('511830', 0, 1.6)), t, .45); put(fx, on(rec('460246', 0, 1.2)), t, .45); put(fx, thud, t + .02, .55)
    elif k in ('swish', 'whoosh'): put(fx, swish, t, .25)
    elif k == 'break': put(fx, on(rec('334679', 0, 1.6)), t, .5, .001, .5); put(fx, wood, t, .75, .001); put(fx, on(rec('460246', 0, 1.2)), t + .03, .4)
    elif k in ('boom', 'thud'): put(fx, thud, t, (.75 if k == 'boom' else .45) * g, .001, .5); k == 'boom' and put(fx, on(rec('562198', 0, 2, pitch(.7))), t, .4 * g, .002, .8)
    elif k == 'cheer': pass                                                   # 239498 was a siren, not a crowd. No crowd sounds
    elif k == 'roll' or k == 'rattle': loop(fx, '328762', t, t + d, .05, .1, .1)
    elif k == 'crunch': put(fx, on(rec('443293', 0, .3, pitch(1.5))), t, .4, .001, .1)
    elif k == 'chime': put(fx, on(rec('764102', 0, 1.6)), t, .22, .01, .5)
    elif k == 'grunt': put(fx, on(rec('884375', 0, 1.0)), t, .2, .01, .1)
    elif k == 'powerdown': put(fx, rec('832535', 0, 1.6), t, .4, .01, .5); put(fx, thud, t + .1, .4)
    elif k == 'growl': put(fx, rec('536761', 0, 2.4), t, .3, .3, .4)
    elif k == 'roar': put(fx, on(rec('675443', 0, 1.5)), t, .95, .003, .5); put(fx, on(rec('869003', 0, 1.2)), t, .45, .005, .4)
    elif k == 'trumpet': x = on(rec('675443', 0, None, pitch(1.45))); put(fx, x[:int(1.4 * SR)], t, .7, .003, .4); put(fx, on(rec('869003', 0, 1.4, pitch(.55))), t, .7, .005, .5); put(fx, thud, t, .6, .001, .5)
    elif k == 'slow': put(fx, on(rec('675443', 0, None, pitch(.33) + ',lowpass=f=1500')), t, .26, .05, 1.2); put(fx, on(rec('823503', 0, None, pitch(.4) + ',lowpass=f=1800'))[:int((D - t) * SR)], t + .05, .13, .1, .8); loop(mus, '787636', t + .1, D, .06, .05, .1, 'atempo=.8')
NEW = dict(splash=('538143', .4, 1.4, 1), slide=('463763', .42, .5, .7), alarm=('535267', .3, None, 1), pops=('813195', .5, .5, 1), balloon=('415125', .5, .4, 1), fart=('324453', .7, 1.6, 1), fart2=('249583', .7, 1.6, 1), fart3=('446000', .7, 1.8, 1), fartbig=('187621', .8, 2.5, 1), knock=('675725', .6, 1.2, 1), glass=('221528', .55, 1.8, 1), flame=('532156', .5, 1.6, 1), gulp=('528182', .5, 1.2, 1), click=('413851', .4, .3, 1), coin=('696745', .5, 1.4, 1), vend=('785784', .4, None, 1), elephant=('885934', .55, 2.4, 1), quack=('515408', .5, .8, 1), sizzle=('353124', .3, 1.5, 1))
def two(e):
    t, k, g, d = e['t'], e['k'], e.get('g', 1), e.get('d')
    if k == 'cut': (not e.get('soft')) and put(fx, on(rec('486140', 0, 1.2)), t, .12, .002, .4)
    elif k == 'patter': [put(fx, on(rec('334679', 0, .12, pitch(.8 + .3 * (i % 3)))), t + i * .105, .10 * g, .001, .04) for i in range(int(d / .105))]
    elif k == 'vac': loop(fx, '848828', t, t + d, .06 * g, .15, .3, start=6)
    elif k in NEW: f, v, sec, r = NEW[k]; a = on(rec(f, 0, None, pitch(r) if r != 1 else 'anull'), .15); put(fx, a[:int((d or sec or 2) * SR)], t, v * g, .003, .12)
    else: one(e)
seen = set()
for e in E['ev']: k = (e['k'], round(e['t'], 1)); e['t'] < D - .05 and k not in seen and (seen.add(k), (two if staged else one)(e))
R = np.random.default_rng(1); ir = np.zeros(int(.35 * SR)); [ir.__setitem__(int(q * SR), g) for q, g in ((.017, .07), (.041, .045), (.083, .035))]; t = np.arange(len(ir)) / SR; ir += R.normal(size=len(ir)) * np.exp(-t * 18) * .0025
for k, v in V.items():
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(root / f'out/{id}/{k}.wav'), '-af', 'highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); a = a / np.sqrt(np.mean(a[np.abs(a) > .03 * np.abs(a).max()] ** 2)) * (.19 if v['who'] == 'narrator' else .16); a = np.tanh(a / .65) * .65; s = np.repeat(a[:, None], 2, 1)
    if v['who'] != 'narrator': w = np.convolve(a, ir)[:len(a)]; s[:, 0] += w; s[:, 1] += np.roll(w, 330)
    put(vo, s, S[k], 1, .003, .02)
env = np.clip(np.convolve(np.abs(vo[:, 0]), np.ones(4800) / 4800, 'same') / .05, 0, 1)[:, None]; mix = vo + bed * (1 - .5 * env) + mus * (1 - .45 * env) + fx * (1 - .72 * env); mix = np.where(np.abs(mix) > .8, np.sign(mix) * (.8 + np.tanh((np.abs(mix) - .8) / .2) * .19), mix); sf.write(root / f'out/{id}.wav', mix, SR)
db = {k: int(20 * np.log10(np.sqrt(np.mean(vo[a:b] ** 2)) / np.sqrt(np.mean((mix - vo)[a:b] ** 2) + 1e-12))) for k in V for a, b in [(int(S[k] * SR), min(N, int((S[k] + V[k]['dur']) * SR)))]}; print('voice over the rest, dB:', db); sys.exit(1 if min(db.values()) < 2 else 0)
