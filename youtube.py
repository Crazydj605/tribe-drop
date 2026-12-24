"""python youtube.py login | check   Tribe Drop's channel (the old Bounce Riot one, locked by its id so a new name does not matter). Uploads, and reads comments."""
import os, pathlib, sys
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
root = pathlib.Path(__file__).parent; TOKEN = root / 'google-token.json'; SCOPES = ['https://www.googleapis.com/auth/youtube', 'https://www.googleapis.com/auth/youtube.force-ssl']; CHANNEL = (root / 'film/channel.txt').read_text().strip()
def service(login=False):
    if os.environ.get('GOOGLE_TOKEN') and not TOKEN.exists(): TOKEN.write_text(os.environ['GOOGLE_TOKEN'])
    if login:
        from google_auth_oauthlib.flow import InstalledAppFlow
        cred = InstalledAppFlow.from_client_secrets_file(str(root / 'google-client.json'), SCOPES).run_local_server(port=0, prompt='consent select_account', timeout_seconds=1800, success_message='Tribe Drop connected. You can close this tab.')
    elif TOKEN.exists(): cred = Credentials.from_authorized_user_file(str(TOKEN))
    else: raise SystemExit('not signed in: run  python youtube.py login')
    if not cred.valid: cred.refresh(Request())
    yt = build('youtube', 'v3', credentials=cred, cache_discovery=False); mine = yt.channels().list(part='id,snippet', mine=True).execute().get('items', [])
    if [m['id'] for m in mine] != [CHANNEL]: raise SystemExit(f"WRONG CHANNEL: {[m['snippet']['title'] for m in mine]}. Nothing saved. Try again and pick Tribe Drop.")
    if SCOPES[1] not in (cred.scopes or []): raise SystemExit('Comments were not allowed. Try again and tick every box.')
    TOKEN.write_text(cred.to_json()); print('connected to', mine[0]['snippet']['title']); return yt
if __name__ == '__main__': service(login=sys.argv[1:2] == ['login'])
