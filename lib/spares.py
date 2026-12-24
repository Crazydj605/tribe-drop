"""python lib/spares.py toaster="a toaster" ...   writes backup episodes for days without comments (one Claude request each, by hand only)"""
import json, re, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import write as w
from concurrent.futures import ThreadPoolExecutor
FIX = dict(squash='It lands right on top of the problem.', bounce='And just like that, the problem is gone.', scare='Whatever that was, it runs away.', love='The danger takes one look and falls in love.')
def one(a):
    k, name = a.split('='); start = dict(danger='army', place='camp', light='dusk'); more = ''
    for go in range(3):
        try:
            E = w.ask(json.dumps({'danger at the start': 'unknown, never name it and never mention tigers, mammoths or another tribe before the last two beats', 'last danger must be one of': ['tigers', 'mammoths', 'giant', 'swarm'], 'comments': [{'n': 0, 'text': name}]}) + more); obj, B = w.clean(E, 'army'); B[0]['say'] = [FIX[B[0]['how']]]; early = ' '.join(s for b in B[:-2] for s in b['say'])
            if re.search('tiger|mammoth', early, re.I): raise ValueError('names an animal too early')
            f = w.root / f'spare/{k}.json'; f.write_text(json.dumps(dict(object=obj, beats=B), indent=1), encoding='utf8'); return f"{obj['name']}: " + ' / '.join(f"[{b['move']}] {' '.join(b['say'])}" for b in B)
        except (ValueError, KeyError, TypeError) as e: more = f'\nYour last answer was refused: {str(e)[:300]}. Fix that.'; print(k, e)
    return k + ' FAILED'
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as p: [print(x, '\n') for x in p.map(one, sys.argv[1:])]
