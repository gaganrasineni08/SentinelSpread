"""
Image LSB Steganography Engine Module
------------------------------------
Embeds and extracts binary text data into/from PNG/JPEG images via 1-bit LSB replacement across RGBA channels.
Supports optional AES-256-GCM encryption with PBKDF2 key derivation for password-protected steganography.
"""

import io
import struct
import os
import hashlib
from typing import Tuple, Dict, Any, Optional
from PIL import Image
import numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

MAGIC_HEADER = b"IMGSTG"       # Unencrypted payload
MAGIC_HEADER_ENC = b"IMGSTE"   # AES-256-GCM password-encrypted payload


class StegoExtractResult(tuple):
    """2-tuple (raw_bytes, text) with .encrypted boolean property for full backward compatibility."""
    def __new__(cls, raw_bytes: bytes, text: str, encrypted: bool = False):
        return super().__new__(cls, (raw_bytes, text))

    def __init__(self, raw_bytes: bytes, text: str, encrypted: bool = False):
        self.encrypted = encrypted


def calculate_capacity_bytes(width: int, height: int, channels: int = 4) -> int:
    """Calculate total maximum embedding payload capacity in bytes."""
    total_pixels = width * height * channels
    # Subtract 10 bytes for header (6 bytes magic + 4 bytes length)
    header_bits = 10 * 8
    capacity_bits = total_pixels - header_bits
    return max(0, capacity_bits // 8)


def embed_data(image_bytes: bytes, payload_text: str, password: Optional[str] = None) -> Dict[str, Any]:
    """
    Embed string payload into image byte stream using LSB steganography.
    If password is provided, payload is encrypted using AES-256-GCM with a PBKDF2-derived key.
    """
    img = Image.open(io.BytesIO(image_bytes)).convert('RGBA')
    width, height = img.size
    img_array = np.array(img, dtype=np.uint8)
    
    payload_raw = payload_text.encode('utf-8')
    
    if password and len(password.strip()) > 0:
        salt = os.urandom(16)
        key = hashlib.pbkdf2_hmac('sha256', password.strip().encode('utf-8'), salt, 100_000, dklen=32)
        nonce = os.urandom(12)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, payload_raw, None)
        enc_payload = salt + nonce + ciphertext
        header = MAGIC_HEADER_ENC + struct.pack(">I", len(enc_payload))
        full_data = header + enc_payload
        is_encrypted = True
    else:
        header = MAGIC_HEADER + struct.pack(">I", len(payload_raw))
        full_data = header + payload_raw
        is_encrypted = False
    
    # Convert bytes to bit array
    bits = []
    for b in full_data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
            
    total_bits = len(bits)
    total_samples = img_array.size
    
    if total_bits > total_samples:
        raise ValueError(f"Payload exceeds image capacity! Required bits: {total_bits}, Available: {total_samples}")
        
    flat_array = img_array.flatten().copy()
    for i in range(total_bits):
        # 0xFE, not ~1: ~1 is the Python int -2, which NumPy 2 refuses to cast to uint8
        flat_array[i] = (flat_array[i] & 0xFE) | bits[i]
        
    stego_array = flat_array.reshape(img_array.shape)
    stego_img = Image.fromarray(stego_array, 'RGBA')
    
    out_io = io.BytesIO()
    stego_img.save(out_io, format='PNG')
    stego_bytes = out_io.getvalue()
    
    return {
        "stego_image_bytes": stego_bytes,
        "bits_used": total_bits,
        "capacity_bytes": total_samples // 8,
        "width": width,
        "height": height,
        "encrypted": is_encrypted
    }


def extract_data(image_bytes: bytes, password: Optional[str] = None) -> StegoExtractResult:
    """
    Extract embedded payload from stego image bytes.
    If the image is password-protected, the matching password must be provided to decrypt.
    """
    img = Image.open(io.BytesIO(image_bytes)).convert('RGBA')
    flat_array = np.array(img, dtype=np.uint8).flatten()
    
    # Read first 80 LSB bits (10 bytes: 6 magic + 4 len)
    if len(flat_array) < 80:
        raise ValueError("Image data too small to contain valid stego header.")

    header_bits = [int(flat_array[i] & 1) for i in range(80)]
    header_bytes = []
    for i in range(0, 80, 8):
        byte_val = 0
        for bit in header_bits[i:i+8]:
            byte_val = (byte_val << 1) | bit
        header_bytes.append(byte_val)
    header = bytes(header_bytes)
    
    magic = header[:6]
    if magic not in (MAGIC_HEADER, MAGIC_HEADER_ENC):
        raise ValueError("Invalid stego header! Magic signature not found.")
        
    payload_len = struct.unpack(">I", header[6:10])[0]
    total_bits_needed = payload_len * 8
    
    start_idx = 80
    end_idx = start_idx + total_bits_needed
    
    if end_idx > len(flat_array):
        raise ValueError("Corrupted stego file: payload length exceeds image pixel data.")
        
    payload_bits = [int(flat_array[i] & 1) for i in range(start_idx, end_idx)]
    out_bytes = []
    for i in range(0, len(payload_bits), 8):
        byte_val = 0
        for bit in payload_bits[i:i+8]:
            byte_val = (byte_val << 1) | bit
        out_bytes.append(byte_val)
        
    raw_payload = bytes(out_bytes)

    if magic == MAGIC_HEADER_ENC:
        if not password or len(password.strip()) == 0:
            raise ValueError("This stego image is password-protected. Please enter the password to view the message.")
        
        if len(raw_payload) < 28:
            raise ValueError("Corrupted stego file: encrypted payload too short.")
        
        salt = raw_payload[:16]
        nonce = raw_payload[16:28]
        ciphertext = raw_payload[28:]
        
        key = hashlib.pbkdf2_hmac('sha256', password.strip().encode('utf-8'), salt, 100_000, dklen=32)
        aesgcm = AESGCM(key)
        try:
            decrypted_bytes = aesgcm.decrypt(nonce, ciphertext, None)
        except InvalidTag:
            raise ValueError("Incorrect password! Decryption failed.")
        
        return StegoExtractResult(decrypted_bytes, decrypted_bytes.decode('utf-8', errors='replace'), encrypted=True)

    # Unencrypted payload
    return StegoExtractResult(raw_payload, raw_payload.decode('utf-8', errors='replace'), encrypted=False)
