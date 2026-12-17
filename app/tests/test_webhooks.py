import base64, hashlib, time
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from app.webhook_security import verify_webhook

def test_valid_signature():
    priv = rsa.generate_private_key(65537, 2048)
    pub_pem = priv.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()

    ts = str(int(time.time()))
    url = "https://api.example.com/webhooks/manus"
    body = b'{"event_type":"task_stopped"}'
    body_hash = hashlib.sha256(body).hexdigest()
    sig_content = f"{ts}.{url}.{body_hash}".encode()
    sig = priv.sign(sig_content, padding.PKCS1v15(), hashes.SHA256())
    sig_b64 = base64.b64encode(sig).decode()

    assert verify_webhook(pub_pem, url, body, sig_b64, ts)

def test_expired_timestamp():
    assert not verify_webhook("-----BEGIN PUBLIC KEY-----\n...",
        "https://example.com", b"{}", "dummysig", "1000000000")
