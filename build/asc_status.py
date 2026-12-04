"""Print the App Store status of every version and of the latest review submissions (read only)."""
import os, sys, time, json, hashlib
import jwt, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p8 import normalize

BUNDLE = 'com.sapirproductions.tycoon'
API = 'https://api.appstoreconnect.apple.com/v1'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def token():
    now = int(time.time())
    return jwt.encode({'iss': os.environ['ASC_ISSUER_ID'], 'iat': now, 'exp': now + 1100, 'aud': 'appstoreconnect-v1'},
                      normalize(os.environ['ASC_KEY_P8']), algorithm='ES256', headers={'kid': os.environ['ASC_KEY_ID'], 'typ': 'JWT'})


def call(method, path, body=None, ok=(200, 201, 204)):
    r = requests.request(method, API + path, headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json'},
                         data=json.dumps(body) if body else None, timeout=60)
    if r.status_code not in ok:
        raise SystemExit(f'{method} {path} -> {r.status_code}\n{r.text[:1500]}')
    return r.json() if r.text else {}


app_id = call('GET', f'/apps?filter[bundleId]={BUNDLE}')['data'][0]['id']
for v in call('GET', f'/apps/{app_id}/appStoreVersions?filter[platform]=IOS&limit=10')['data']:
    a = v['attributes']
    print('VERSION', a['versionString'], a.get('appStoreState'), a.get('appVersionState'), a.get('releaseType'), a.get('createdDate'), flush=True)
for r in call('GET', f'/reviewSubmissions?filter[app]={app_id}&limit=10')['data']:
    a = r['attributes']
    print('SUBMISSION', a.get('state'), a.get('submittedDate'), r['id'], flush=True)
