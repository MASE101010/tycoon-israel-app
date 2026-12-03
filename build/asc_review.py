"""Answer an App Review "information needed" request (App Store Connect API):
replaces the reviewer notes and attaches a screen recording to the App Review Information section.
Env: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8, ATTACHMENT (path of the video file)."""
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


notes = open(os.path.join(ROOT, 'store', 'review-notes.txt'), encoding='utf8').read().strip()
assert len(notes) <= 4000, len(notes)
app_id = call('GET', f'/apps?filter[bundleId]={BUNDLE}')['data'][0]['id']
vers = call('GET', f'/apps/{app_id}/appStoreVersions?filter[platform]=IOS&limit=10')['data']
ver = next(v for v in vers if v['attributes']['appStoreState'] not in ('READY_FOR_SALE', 'REPLACED_WITH_NEW_VERSION'))
print('version', ver['attributes']['versionString'], ver['attributes']['appStoreState'], flush=True)
det = call('GET', f"/appStoreVersions/{ver['id']}/appStoreReviewDetail")['data']
call('PATCH', f"/appStoreReviewDetails/{det['id']}", {'data': {'type': 'appStoreReviewDetails', 'id': det['id'], 'attributes': {'notes': notes}}})
print('notes updated', len(notes), flush=True)

path = os.environ.get('ATTACHMENT')
if path:
    data = open(path, 'rb').read()
    name = os.path.basename(path)
    for old in call('GET', f"/appStoreReviewDetails/{det['id']}/appStoreReviewAttachments")['data']:
        if old['attributes'].get('fileName') == name:
            call('DELETE', f"/appStoreReviewAttachments/{old['id']}")
    att = call('POST', '/appStoreReviewAttachments', {'data': {'type': 'appStoreReviewAttachments',
               'attributes': {'fileName': name, 'fileSize': len(data)},
               'relationships': {'appStoreReviewDetail': {'data': {'type': 'appStoreReviewDetails', 'id': det['id']}}}}})['data']
    for op in att['attributes']['uploadOperations']:
        h = {x['name']: x['value'] for x in op.get('requestHeaders', [])}
        r = requests.request(op['method'], op['url'], headers=h, data=data[op['offset']:op['offset'] + op['length']], timeout=300)
        if r.status_code not in (200, 201, 204):
            raise SystemExit(f'upload part -> {r.status_code} {r.text[:300]}')
    call('PATCH', f"/appStoreReviewAttachments/{att['id']}", {'data': {'type': 'appStoreReviewAttachments', 'id': att['id'],
         'attributes': {'uploaded': True, 'sourceFileChecksum': hashlib.md5(data).hexdigest()}}})
    for i in range(20):
        st = call('GET', f"/appStoreReviewAttachments/{att['id']}")['data']['attributes'].get('assetDeliveryState', {})
        print('attachment', name, st.get('state'), flush=True)
        if st.get('state') in ('COMPLETE', 'FAILED'):
            break
        time.sleep(5)
    if st.get('state') != 'COMPLETE':
        raise SystemExit('attachment not accepted: ' + json.dumps(st))
