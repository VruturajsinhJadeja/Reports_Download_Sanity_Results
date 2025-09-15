import requests
from cryptom import text as crypt_text


def fetch_auth_token(base_url: str, lob: str, username: str, password: str, unlimited_expiry: bool = True) -> str:
    url = f"{base_url.rstrip('/')}/signin?lob={lob}&expiry=unlimited"
    payload = {
        "loginId": username,
        "password": crypt_text(password.strip()),
        "lob": lob,
        "unlimitedExpiry": bool(unlimited_expiry),
    }
    resp = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
    resp.raise_for_status()
    data = resp.json()
    return data["token"]


