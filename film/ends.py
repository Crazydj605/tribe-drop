"""does a line end like a finished sentence? pitch of the last voiced part against the line, and how it fades. python film/ends.py "film/sound/t3_*.wav" """
import sys, glob, os, numpy as np, soundfile as sf
def look(f):
    a, sr = sf.read(f); a = a if a.ndim == 1 else a[:, 0]; w = int(.04 * sr); h = int(.01 * sr); P = []; r = []; pk = np.abs(a).max()
    for i in range(0, len(a) - w, h):
        x = a[i:i + w] * np.hanning(w); r.append(np.sqrt(np.mean(x ** 2)) / pk); X = np.fft.rfft(x, 2 * w); c = np.fft.irfft(np.abs(X) ** 2)[:w]; lo, hi = sr // 420, sr // 70; k = lo + int(np.argmax(c[lo:hi])); P.append(sr / k if r[-1] > .03 and c[k] > .42 * c[0] else np.nan)
    P = np.array(P); v = np.where(~np.isnan(P))[0]
    if len(v) < 12: return None
    m = np.nanmedian(P); st = 12 * np.log2(P[v] / m); return dict(dur=len(a) / sr, med=m, end=float(np.median(st[-6:])), slope=float(np.median(st[-5:]) - np.median(st[-18:-11])), tail=float(np.mean(r[-6:]) / max(r)))
if __name__ == '__main__':
    for f in sorted(glob.glob(sys.argv[1]), key=os.path.getmtime):
        d = look(f); print(os.path.basename(f).ljust(18), 'too short to tell' if d is None else f"{d['dur']:.1f}s pitch {d['med']:.0f}  end {d['end']:+.1f} semitones  last move {d['slope']:+.1f}  cut-off loudness {d['tail']:.2f}")
