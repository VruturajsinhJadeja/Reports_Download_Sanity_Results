import base64
import time
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5


PUBLIC_KEY_B64 = (
    "MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCvEbxPHVMhvoI4JVU0twKmV6+D0glCpxrAiN7+sp88xUvhA+IIrirRCGiq+v5rpG3VMJv3N5+Nxm/2JZwwMlw04tdCOoLdsp4iLc+UNq0iTZ5P2W/U7QhsQNDsA+qzPtZC28AUm1mfkNYu+FEkec5vkRxHk4Co7gd5RjGGlzSLmQIDAQAB"
)


def encrypt(plaintext: str, public_key_b64: str = PUBLIC_KEY_B64) -> str:
    key_der = base64.b64decode(public_key_b64)
    key = RSA.import_key(key_der)
    cipher = PKCS1_v1_5.new(key)
    encrypted = cipher.encrypt(plaintext.encode("utf-8"))
    return base64.b64encode(encrypted).decode("utf-8")


def text(password: str) -> str:
    payload = f"{int(time.time() * 1000)}:{password}"
    return encrypt(payload, PUBLIC_KEY_B64)


