"""The day of Tribe Drop, all on GitHub.
python lib/tribe.py plan      reads the comments of the last video and writes the next episode (prints id=... for the workflow, or nothing to do)
python lib/tribe.py post e003 uploads it: with a posting time, or private while Dominic still says yes to each one on Telegram
python lib/tribe.py answers   looks for his yes or no
data/state.json is the memory: the last video, how it ended, what was used."""
import datetime as dt, json, os, pathlib, re, sys, urllib.parse, urllib.request
from zoneinfo import ZoneInfo
root = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(root), str(root / 'lib')]; import write as w
SF = root / 'data/state.json'; NY = ZoneInfo('America/New_York'); TIMES = ((11, 0), (19, 0)); now = lambda: dt.datetime.now(NY)
load = lambda: json.loads(SF.read_text(encoding='utf8')); save = lambda s: SF.write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding='utf8')
def tell(text, video=None):
    t, c = (os.environ.get(k, '').strip() for k in ('GREG_TG_TOKEN', 'GREG_TG_CHAT'))
    if not t or not c: return print('telegram is not set up:', text)
    for one in c.split(','):
        try:
            import requests; u = f'https://api.telegram.org/bot{t}/'; r = requests.post(u + 'sendVideo', data=dict(chat_id=one, caption=text, supports_streaming='true'), files=dict(video=open(video, 'rb')), timeout=180) if video else requests.post(u + 'sendMessage', data=dict(chat_id=one, text=text), timeout=40); print('telegram', r.status_code)
        except Exception as e: print('telegram did not work:', type(e).__name__)
def out(**k):
    f = os.environ.get('GITHUB_OUTPUT'); [print(f'{a}={b}') for a, b in k.items()]; f and open(f, 'a').write(''.join(f'{a}={b}\n' for a, b in k.items()))
def comments(yt, vid, me):
    """best first. Our own comments and replies do not count."""
    C = []; page = None
    for _ in range(3):
        r = yt.commentThreads().list(part='snippet', videoId=vid, maxResults=100, order='relevance', textFormat='plainText', pageToken=page).execute()
        for x in r.get('items', []): s = x['snippet']['topLevelComment']['snippet']; (s.get('authorChannelId') or {}).get('value') != me and C.append(dict(user=s['authorDisplayName'][:26], text=re.sub(r'\s+', ' ', s['textOriginal']).strip(), likes=int(s['likeCount']), at=s['publishedAt']))
        page = r.get('nextPageToken')
        if not page: break
    C.sort(key=lambda c: (-c['likes'], c['at']))
    if C: C[0]['top'] = True
    return [c for c in C if w.usable(c['text']) and not w.BAD.search(c['user'])][:6]
def spare(id, s):
    for f in sorted((root / 'spare').glob('*.json')):
        E = json.loads(f.read_text(encoding='utf8'))
        if E['object']['name'] in s['used'] or E['beats'][-1]['danger'] == s['start']['danger']: continue
        for b in E['beats']: b.get('place') == 'camp' and b.update(place=s['start']['place'])           # stay where the last one ended
        E['beats'][1].pop('light', None); return w.episode(id, s['start'], dict(kind='none'), E['object'], E['beats'])
def plan():
    s = load(); L = s.get('last'); go = lambda why: (print('nothing to make:', why), out(id=''))
    if s.get('pause'): return go('paused')
    if s.get('waiting'): return go('a video is still waiting for a yes on Telegram')
    if not L: return go('the first video is not out yet')
    due = dt.datetime.fromisoformat(L['at'])
    if due > now(): return go('the last video is not public yet')
    nxt = (slot(s) - now()).total_seconds() / 3600
    if nxt > 6.5 and not os.environ.get('FORCE'): return go(f'the next posting time is {nxt:.0f} hours away')      # as many comments as possible
    if (now() - due).total_seconds() < 5 * 3600 and not os.environ.get('FORCE'): return go('the last video needs more time for comments')
    x = slot(s); key = f"{x:%Y-%m-%d} {'am' if x.hour < 18 else 'pm'}"; done = s.get('goes', {}).get(key, 0)
    if done >= 3 and not os.environ.get('FORCE'): return go('three tries for this time are enough')      # day.yml looks every half hour
    s['goes'] = {key: done + 1}; save(s)
    from youtube import service, CHANNEL; id = f"e{s['n'] + 1:03d}"; f = root / f'episodes/{id}.json'
    if f.exists():                                                            # written before, but making it failed: try the same one again, no second Claude request
        s.setdefault('tries', {})[id] = s.get('tries', {}).get(id, 0) + 1
        if s['tries'][id] < 3: save(s); return out(id=id)
        s['used'].append(json.loads(f.read_text(encoding='utf8'))['object']['name']); s['tries'][id] = 0; save(s); f.unlink(); print('failed three times, writing a new one')
    try: C = comments(service(), L['youtube'], CHANNEL)
    except Exception as e: print('could not read comments:', type(e).__name__, str(e)[:200]); tell('Tribe Drop: I could not read the comments, so I made nothing. I will try again next time.'); return go('no comments access')
    print(len(C), 'usable comments'); E = None
    if C:
        try: E = w.write(id, s['start'], C, s['used'])
        except Exception as e: print(type(e).__name__, str(e)[:300]); tell('Tribe Drop: Claude did not answer (limit reached or the key ran out). Nothing is made this time.'); return go('claude did not answer')      # there ARE comments: never say that nobody commented
        if not E: tell('Tribe Drop: none of the comments could be turned into a video this time.'); return go('no comment worked')
    else: E = spare(id, s)
    if not E: tell('Tribe Drop: no comments and no spare videos left. Open Claude and say "write more Tribe Drop spares".'); return go('no spares left')
    f.write_text(json.dumps(E, indent=1, ensure_ascii=False), encoding='utf8'); print(E['title']); out(id=id)
def slot(s, wait=20):
    t = now() + dt.timedelta(minutes=wait); d = t.date(); last = dt.datetime.fromisoformat(s['last']['at']) if s.get('last') else None
    for h, m in TIMES:                                                        # GitHub started too late (2026-12-25: 5 hours): up to 4 hours after the time it still goes out the same day
        x = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=NY)
        if x < t < x + dt.timedelta(hours=4) and last and last < x - dt.timedelta(hours=1): return t.replace(second=0, microsecond=0)
    for k in range(3):
        for h, m in TIMES:
            x = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=NY) + dt.timedelta(days=k)
            if x > t: return x
def post(id):
    s = load(); E = json.loads((root / f'episodes/{id}.json').read_text(encoding='utf8'))
    if E.get('test') or not re.fullmatch(r'e\d{3,5}', id) or '@test' in str((E.get('comment') or {}).get('user')): sys.exit(id + ' is a test and may never be posted')
    if s.get('pause'): sys.exit('paused')
    if id in s['sent']: return print('was already uploaded')
    from youtube import service; from googleapiclient.http import MediaFileUpload; ask = s['ask'] > 0; at = None if ask else slot(s); st = {'privacyStatus': 'private', 'selfDeclaredMadeForKids': False}; at and st.update(publishAt=at.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    d = 'We drop things from the future on an early tribe. It never goes well.\nWhat should fall next? The top comment decides the next video.\n\n#shorts #animation #cartoon'
    r = service().videos().insert(part='snippet,status', body={'snippet': {'title': E['title'], 'description': d, 'categoryId': '23'}, 'status': st}, media_body=MediaFileUpload(str(root / f'out/{id}.mp4'), mimetype='video/mp4', resumable=True)).execute()
    s['sent'][id] = r['id']; s['n'] = int(id[1:]); s['used'].append(E['object']['name']) if E.get('object') else None; s['start'] = w.after(E) if E.get('beats') else s['start']
    if ask: s['waiting'] = dict(id=id, youtube=r['id'], before=load())
    else: s['last'] = dict(id=id, youtube=r['id'], at=at.isoformat())
    save(s)
    if ask: tell(f'Tribe Drop {id}: {E["title"]}\nNothing is posted yet. Reply  yes {id}  to post it, or  no {id}  to throw it out.', str(root / f'out/{id}.mp4'))
    else: tell(f'Tribe Drop {id} goes out {at:%a %I:%M %p}: {E["title"]}')
def answers():
    s = load(); W = s.get('waiting')
    if not W: return print('nothing is waiting')
    q = urllib.request.Request(os.environ['TREND_URL'].rstrip('/') + '/tribe', headers={'authorization': 'Bearer ' + os.environ['TREND_KEY'], 'user-agent': 'tribe'}); a = json.load(urllib.request.urlopen(q, timeout=30)).get(W['id'])
    if not a: return print('no answer yet for', W['id'])
    from youtube import service; yt = service()
    if a == 'yes':
        at = slot(s, 5); yt.videos().update(part='status', body={'id': W['youtube'], 'status': {'privacyStatus': 'private', 'publishAt': at.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'selfDeclaredMadeForKids': False}}).execute(); s['last'] = dict(id=W['id'], youtube=W['youtube'], at=at.isoformat()); s['ask'] = max(0, s['ask'] - 1); s['waiting'] = None; save(s); tell(f"{W['id']} goes out {at:%a %I:%M %p}." + ('' if s['ask'] else ' From now on they go out without asking.'))
    else:                                                                     # thrown out: the story goes back, the object may be used again; it stays private on YouTube
        b = W['before']; keep = {**b, 'waiting': None, 'sent': s['sent'], 'n': s['n']}; save(keep); tell(f"{W['id']} is out. It stays private. I make a new one from the same comments next time.")
def check():
    """does everything answer? Posts nothing."""
    from youtube import service, CHANNEL; yt = service(); v = yt.playlistItems().list(part='contentDetails', playlistId='UU' + CHANNEL[2:], maxResults=5).execute()['items']; n = 0
    for x in v:
        try: n += len(yt.commentThreads().list(part='snippet', videoId=x['contentDetails']['videoId'], maxResults=20).execute().get('items', []))
        except Exception as e: print('comments on one video:', type(e).__name__, str(e)[-160:])
    print('youtube ok, looked at', len(v), 'videos and', n, 'comments')
    C = [dict(user='@test', text='give them an umbrella', likes=3, top=True)]; E = w.write('e999', dict(danger='tigers', place='city', light='night'), C, []); print('claude ok:', E['title'], len(E['object']['shapes']), 'shapes') if E else sys.exit('claude gave nothing usable')
if __name__ == '__main__': c = sys.argv[1]; post(sys.argv[2]) if c == 'post' else tell(' '.join(sys.argv[2:])) if c == 'tell' else dict(plan=plan, answers=answers, check=check)[c]()
