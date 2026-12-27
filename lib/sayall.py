"""voices for many episodes with one load of the model: python lib/sayall.py e010 e011"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import say
box = []; real = say.load; ALL = {w: (w, '') for w in ('narrator', 'mox', 'pip', 'gronk', 'luma')}
def once(root, gpu, L):
    if not box: box.append(real(root, gpu, ALL))
    return box[0]
sys.modules['__main__'].W1 = say.W1; say.load = once; bad = []
for i in sys.argv[1:]: print('==', i, flush=True); say.main(i) or bad.append(i); sys.stdout.flush()
print('DONE', 'BAD ' + ' '.join(bad) if bad else 'all fine')
