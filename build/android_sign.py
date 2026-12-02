"""Android upload key for cloud builds, with no secret to manage by hand.
The first run creates an upload keystore with a random password and stores both in store/signing/android-upload.enc,
encrypted with a key derived from the App Store Connect API key secret (the same idea as the iOS certificate).
Later runs decrypt it. Writes android/upload.jks and android/keystore.properties for Gradle.
If the file is ever lost, Google Play lets the account owner reset the upload key (Play App Signing)."""
import base64, hashlib, json, os, secrets, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p8 import normalize
from cryptography.fernet import Fernet

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENC = os.path.join(ROOT, 'store', 'signing', 'android-upload.enc')
JKS = os.path.join(ROOT, 'android', 'upload.jks')
ALIAS = 'upload'


def fernet():
    k = hashlib.sha256(('tycoon-android-upload|' + normalize(os.environ['ASC_KEY_P8'])).encode()).digest()
    return Fernet(base64.urlsafe_b64encode(k))


def main():
    new = False
    if os.path.exists(ENC):
        d = json.loads(fernet().decrypt(open(ENC, 'rb').read()))
        open(JKS, 'wb').write(base64.b64decode(d['jks']))
        pw = d['password']
    else:
        pw = secrets.token_urlsafe(24)
        if os.path.exists(JKS):
            os.remove(JKS)
        subprocess.run(['keytool', '-genkeypair', '-keystore', JKS, '-storetype', 'PKCS12', '-keyalg', 'RSA', '-keysize', '2048',
                        '-validity', '10000', '-alias', ALIAS, '-storepass', pw, '-keypass', pw,
                        '-dname', 'CN=Tycoon Israel, O=Sapir Productions Ltd, C=IL'], check=True, stdout=subprocess.DEVNULL)
        os.makedirs(os.path.dirname(ENC), exist_ok=True)
        blob = json.dumps({'jks': base64.b64encode(open(JKS, 'rb').read()).decode(), 'password': pw, 'alias': ALIAS})
        open(ENC, 'wb').write(fernet().encrypt(blob.encode()))
        new = True
    with open(os.path.join(ROOT, 'android', 'keystore.properties'), 'w') as f:
        f.write(f'storeFile=upload.jks\nstorePassword={pw}\nkeyAlias={ALIAS}\nkeyPassword={pw}\n')
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        open(out, 'a').write(f'new_key={"true" if new else "false"}\n')
    print('upload key:', 'created' if new else 'reused')


main()
