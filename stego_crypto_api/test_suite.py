"""
Comprehensive Test Suite for FastAPI StegoCrypto Suite
"""

import io
from PIL import Image
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_rsa_keygen_and_hybrid_crypto():
    keys = client.post("/api/crypto/generate-rsa-keys", json={"key_size": 2048}).json()
    assert "public_key_pem" in keys
    assert "private_key_pem" in keys

    plain = "SentinelSpread Test Message"
    enc = client.post("/api/crypto/encrypt-hybrid", json={"plaintext": plain, "public_key_pem": keys["public_key_pem"]}).json()
    dec = client.post("/api/crypto/decrypt-hybrid", json={"payload": enc, "private_key_pem": keys["private_key_pem"]}).json()
    assert dec["plaintext"] == plain

def test_signatures():
    keys = client.post("/api/crypto/generate-rsa-keys", json={"key_size": 2048}).json()
    msg = "Integrity Payload Check"
    sig = client.post("/api/crypto/sign", json={"message": msg, "private_key_pem": keys["private_key_pem"]}).json()
    ver = client.post("/api/crypto/verify", json={"message": msg, "signature_b64": sig["signature_b64"], "public_key_pem": keys["public_key_pem"]}).json()
    assert ver["valid"] is True

def test_aes_password():
    plain = "AES Password Secret"
    pwd = "TopSecretPassword123"
    enc = client.post("/api/crypto/encrypt-aes", json={"plaintext": plain, "password": pwd}).json()
    dec = client.post("/api/crypto/decrypt-aes", json={"ciphertext_payload": enc["ciphertext_payload"], "password": pwd}).json()
    assert dec["plaintext"] == plain


def _make_test_image_b64(width=100, height=100):
    import base64
    img = Image.new("RGBA", (width, height), color=(120, 150, 200, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")


def test_image_stego_with_password():
    img_b64 = _make_test_image_b64(120, 120)
    secret = "Confidential image stego payload for SentinelSpread"
    pwd = "ImageSecretKey2026"

    # Embed with password
    embed_res = client.post("/api/stego/embed", json={
        "image_b64": img_b64,
        "payload_text": secret,
        "password": pwd
    })
    assert embed_res.status_code == 200
    stego_b64 = embed_res.json()["stego_image_b64"]
    assert embed_res.json()["encrypted"] is True

    # Extract with correct password
    ext_ok = client.post("/api/stego/extract", json={
        "stego_image_b64": stego_b64,
        "password": pwd
    })
    assert ext_ok.status_code == 200
    assert ext_ok.json()["extracted_text"] == secret
    assert ext_ok.json()["encrypted"] is True

    # Extract with wrong password -> should fail
    ext_wrong = client.post("/api/stego/extract", json={
        "stego_image_b64": stego_b64,
        "password": "WrongPasswordXYZ"
    })
    assert ext_wrong.status_code == 400
    assert "Incorrect password" in ext_wrong.json()["detail"]

    # Extract without password -> should fail
    ext_no_pwd = client.post("/api/stego/extract", json={
        "stego_image_b64": stego_b64
    })
    assert ext_no_pwd.status_code == 400
    assert "password-protected" in ext_no_pwd.json()["detail"]


def test_image_stego_without_password():
    img_b64 = _make_test_image_b64(100, 100)
    secret = "Open unencrypted image payload"

    # Embed without password
    embed_res = client.post("/api/stego/embed", json={
        "image_b64": img_b64,
        "payload_text": secret
    })
    assert embed_res.status_code == 200
    stego_b64 = embed_res.json()["stego_image_b64"]
    assert embed_res.json()["encrypted"] is False

    # Extract without password
    ext_res = client.post("/api/stego/extract", json={
        "stego_image_b64": stego_b64
    })
    assert ext_res.status_code == 200
    assert ext_res.json()["extracted_text"] == secret
    assert ext_res.json()["encrypted"] is False

