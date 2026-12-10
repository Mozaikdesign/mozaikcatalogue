"""Re-encrypt Mozaik catalogue pages with the site's scheme (see OKU-BENI-SIFRE.txt).
usage: MZK_PW=... python3 sifrele.py ENCRYPTED_TEMPLATE.html PLAIN.html OUT.html
       MZK_PW=... python3 sifrele.py --decrypt ENCRYPTED.html OUT_PLAIN.html
The template is the page's current encrypted file; only its IV and CT change."""
import os, re, sys, base64, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
pw = os.environ['MZK_PW'].encode()
def key(salt): return hashlib.pbkdf2_hmac('sha256', pw, base64.b64decode(salt), 600000, 32)
def parts(h):
    m = re.search(r'const SALT="([^"]+)", IV="([^"]+)", ITER=600000;\nconst CT="([^"]+)";', h)
    assert m, 'encrypted page format not found'; return m
if sys.argv[1] == '--decrypt':
    h = open(sys.argv[2], encoding='utf-8').read(); m = parts(h)
    pt = AESGCM(key(m.group(1))).decrypt(base64.b64decode(m.group(2)), base64.b64decode(m.group(3)), None)
    open(sys.argv[3], 'wb').write(pt); print('ok', len(pt)); sys.exit()
tpl, plain, out = sys.argv[1:4]
h = open(tpl, encoding='utf-8').read(); m = parts(h)
salt = m.group(1); assert salt == 'hW7fS3JqyEWiNGOE7YNbBg=='
k = key(salt)
AESGCM(k).decrypt(base64.b64decode(m.group(2)), base64.b64decode(m.group(3)), None)  # wrong password -> error here
iv = os.urandom(12); ct = AESGCM(k).encrypt(iv, open(plain, 'rb').read(), None)
new = f'const SALT="{salt}", IV="{base64.b64encode(iv).decode()}", ITER=600000;\nconst CT="{base64.b64encode(ct).decode()}";'
open(out, 'w', encoding='utf-8').write(h[:m.start()] + new + h[m.end():]); print('encrypted', out)
