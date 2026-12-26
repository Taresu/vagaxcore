"""Check that a release file was signed with the maintainer's minisign key.

GitHub's SHA-256 digest only proves the file was not damaged on the way: GitHub computes it for
whatever file was uploaded, so a release published from a stolen account or token passes that check.
A signature made with a key that never touches GitHub closes that gap.

Signatures use the minisign format (https://jedisct1.github.io/minisign/) with an Ed25519 key
(``minisign -G -E``). Ed25519 verification (RFC 8032) is done here in pure Python so the app keeps
its short dependency list. Verification only handles public data, so the code needs no constant-time
tricks.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
from collections.abc import Iterable
from dataclasses import dataclass

# Base64 minisign public keys trusted to sign releases: the second line of ``minisign.pub``.
# While this tuple is empty the updater keeps the old behaviour (GitHub's digest only), so the
# maintainer can create the key first and pin it in a later release. Every version that ships a key
# here refuses updates whose files are not signed by one of these keys.
TRUSTED_KEYS: tuple[str, ...] = ()

SIGNATURE_SUFFIX = ".minisig"
MAX_SIGNATURE_BYTES = 4096


class SignatureError(ValueError):
    """The signature is missing, malformed, made by another key or does not match the file."""


# --- Ed25519 verification (RFC 8032, section 5.1.7) -------------------------------------------

_P = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _P - 2, _P) % _P
_SQRT_M1 = pow(2, (_P - 1) // 4, _P)

_Point = tuple[int, int, int, int]  # Extended coordinates (X, Y, Z, T), x = X/Z, y = Y/Z, x*y = T/Z.


def _add(a: _Point, b: _Point) -> _Point:
    x1, y1, z1, t1 = a
    x2, y2, z2, t2 = b
    pa = (y1 - x1) * (y2 - x2) % _P
    pb = (y1 + x1) * (y2 + x2) % _P
    pc = 2 * t1 * t2 * _D % _P
    pd = 2 * z1 * z2 % _P
    e, f, g, h = pb - pa, pd - pc, pd + pc, pb + pa
    return (e * f % _P, g * h % _P, f * g % _P, e * h % _P)


def _multiply(scalar: int, point: _Point) -> _Point:
    result: _Point = (0, 1, 1, 0)
    while scalar:
        if scalar & 1:
            result = _add(result, point)
        point = _add(point, point)
        scalar >>= 1
    return result


def _recover_x(y: int, sign: int) -> int | None:
    if y >= _P:
        return None
    x2 = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P:
        x = x * _SQRT_M1 % _P
    if (x * x - x2) % _P:
        return None
    if x & 1 != sign:
        x = _P - x
    return x


def _decode_point(data: bytes) -> _Point | None:
    if len(data) != 32:
        return None
    y = int.from_bytes(data, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, x * y % _P)


def _encode_point(point: _Point) -> bytes:
    x, y, z, _ = point
    inverse = pow(z, _P - 2, _P)
    x, y = x * inverse % _P, y * inverse % _P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


_BASE_Y = 4 * pow(5, _P - 2, _P) % _P
_BASE: _Point = (_recover_x(_BASE_Y, 0) or 0, _BASE_Y, 1, (_recover_x(_BASE_Y, 0) or 0) * _BASE_Y % _P)


def ed25519_verify(public_key: bytes, message: bytes, signature: bytes) -> bool:
    """Return True when ``signature`` is a valid Ed25519 signature of ``message`` by ``public_key``."""
    if len(public_key) != 32 or len(signature) != 64:
        return False
    point_a = _decode_point(public_key)
    if point_a is None:
        return False
    encoded_r = signature[:32]
    if _decode_point(encoded_r) is None:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= _L:
        return False
    k = int.from_bytes(hashlib.sha512(encoded_r + public_key + message).digest(), "little") % _L
    # [S]B - [k]A must encode to R. Negating A is (-x, y), (-T).
    x, y, z, t = point_a
    minus_ka = _multiply(k, (_P - x, y, z, _P - t))
    return _encode_point(_add(_multiply(s, _BASE), minus_ka)) == encoded_r


# --- minisign ---------------------------------------------------------------------------------

_LEGACY = b"Ed"  # The whole file is signed.
_PREHASHED = b"ED"  # A BLAKE2b-512 hash of the file is signed (what current minisign versions write).


@dataclass(frozen=True)
class PublicKey:
    key_id: bytes
    key: bytes


def _b64(text: str) -> bytes:
    try:
        return base64.b64decode(text.strip(), validate=True)
    except (binascii.Error, ValueError) as exc:
        raise SignatureError("invalid base64") from exc


def parse_public_key(text: str) -> PublicKey:
    """Read a minisign Ed25519 public key: the base64 line, or the whole ``minisign.pub`` file."""
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    raw = _b64(lines[-1] if lines else "")
    if len(raw) != 42 or raw[:2] != _LEGACY:
        raise SignatureError("not a minisign Ed25519 public key (create it with `minisign -G -E`)")
    return PublicKey(raw[2:10], raw[10:])


@dataclass(frozen=True)
class Signature:
    algorithm: bytes
    key_id: bytes
    signature: bytes
    trusted_comment: str
    global_signature: bytes


def parse_signature(text: str) -> Signature:
    lines = [line.rstrip("\r") for line in text.split("\n")]
    if len(lines) < 4 or not lines[2].startswith("trusted comment: "):
        raise SignatureError("not a minisign signature")
    raw = _b64(lines[1])
    if len(raw) != 74 or raw[:2] not in (_LEGACY, _PREHASHED):
        raise SignatureError("unsupported minisign signature (it must be made with an Ed25519 key)")
    global_signature = _b64(lines[3])
    if len(global_signature) != 64:
        raise SignatureError("not a minisign signature")
    return Signature(raw[:2], raw[2:10], raw[10:], lines[2][len("trusted comment: "):], global_signature)


def verify(data: bytes, signature_text: str, file_name: str, keys: Iterable[str]) -> str:
    """Check ``data`` against a minisign signature by one of ``keys`` and return the trusted comment.

    The trusted comment, which the signature also covers, must name the file (``file:NAME``, which
    minisign writes by default), so a valid signature of one release file cannot vouch for another.
    """
    sig = parse_signature(signature_text)
    public = [parse_public_key(key) for key in keys]
    match = next((key for key in public if key.key_id == sig.key_id), None)
    if match is None:
        raise SignatureError("signed by a key this version does not trust")
    message = hashlib.blake2b(data, digest_size=64).digest() if sig.algorithm == _PREHASHED else data
    if not ed25519_verify(match.key, message, sig.signature):
        raise SignatureError("the signature does not match the file")
    if not ed25519_verify(match.key, sig.signature + sig.trusted_comment.encode("utf-8"), sig.global_signature):
        raise SignatureError("the trusted comment was changed")
    if f"file:{file_name}" not in sig.trusted_comment.replace(" ", "\t").split("\t"):
        raise SignatureError("the signature is for another file")
    return sig.trusted_comment
