"""Release signatures: Ed25519 (RFC 8032) and the minisign format the updater checks."""
from __future__ import annotations

import base64
import hashlib
import io
import zipfile
from pathlib import Path

import pytest

from vagaxcore.core import release_signature as rs
from vagaxcore.core import updater

# RFC 8032, section 7.1, tests 1 and 2 (public key, message, signature).
RFC8032 = [
    (
        "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
        "",
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b",
    ),
    (
        "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
        "72",
        "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00",
    ),
]


@pytest.mark.parametrize(("public", "message", "signature"), RFC8032)
def test_ed25519_matches_rfc_8032(public: str, message: str, signature: str) -> None:
    key, msg, sig = bytes.fromhex(public), bytes.fromhex(message), bytes.fromhex(signature)
    assert rs.ed25519_verify(key, msg, sig)
    assert not rs.ed25519_verify(key, msg + b"!", sig)
    tampered = bytearray(sig)
    tampered[5] ^= 1
    assert not rs.ed25519_verify(key, msg, bytes(tampered))
    # A non-canonical S (S + L) must be refused, or one signature would have many encodings.
    high_s = sig[:32] + (int.from_bytes(sig[32:], "little") + rs._L).to_bytes(32, "little")
    assert not rs.ed25519_verify(key, msg, high_s)


def _sign(seed: bytes, message: bytes) -> tuple[bytes, bytes]:
    """RFC 8032 signing, only for tests: returns (public key, signature)."""
    digest = hashlib.sha512(seed).digest()
    a = int.from_bytes(digest[:32], "little") & ((1 << 254) - 8) | (1 << 254)
    public = rs._encode_point(rs._multiply(a, rs._BASE))
    r = int.from_bytes(hashlib.sha512(digest[32:] + message).digest(), "little") % rs._L
    encoded_r = rs._encode_point(rs._multiply(r, rs._BASE))
    k = int.from_bytes(hashlib.sha512(encoded_r + public + message).digest(), "little") % rs._L
    return public, encoded_r + ((r + k * a) % rs._L).to_bytes(32, "little")


class Minisign:
    """Writes keys and signatures in minisign's format, like `minisign -G -E` and `minisign -S`."""

    def __init__(self, seed: bytes = b"\x07" * 32, key_id: bytes = b"VXCKEY01") -> None:
        self.seed, self.key_id = seed, key_id
        self.public = _sign(seed, b"")[0]

    @property
    def public_key(self) -> str:
        return base64.b64encode(b"Ed" + self.key_id + self.public).decode()

    def sign(self, data: bytes, comment: str, *, prehashed: bool = True) -> str:
        message = hashlib.blake2b(data, digest_size=64).digest() if prehashed else data
        signature = _sign(self.seed, message)[1]
        global_signature = _sign(self.seed, signature + comment.encode())[1]
        algorithm = b"ED" if prehashed else b"Ed"
        return (
            "untrusted comment: signature from minisign secret key\n"
            + base64.b64encode(algorithm + self.key_id + signature).decode() + "\n"
            + f"trusted comment: {comment}\n"
            + base64.b64encode(global_signature).decode() + "\n"
        )


KEY = Minisign()


@pytest.mark.parametrize("prehashed", [True, False])
def test_minisign_signature_is_accepted(prehashed: bool) -> None:
    data = b"release bytes"
    comment = "timestamp:1767000000\tfile:vagaxcore.zip\thashed"
    signature = KEY.sign(data, comment, prehashed=prehashed)
    assert rs.verify(data, signature, "vagaxcore.zip", [KEY.public_key]) == comment
    # The whole minisign.pub file works too, not only its key line.
    pub_file = f"untrusted comment: minisign public key\n{KEY.public_key}\n"
    assert rs.verify(data, signature.replace("\n", "\r\n"), "vagaxcore.zip", [pub_file]) == comment


def test_minisign_refuses_what_the_key_did_not_sign() -> None:
    data = b"release bytes"
    good = KEY.sign(data, "file:vagaxcore.zip")
    with pytest.raises(rs.SignatureError, match="does not match"):
        rs.verify(b"other bytes", good, "vagaxcore.zip", [KEY.public_key])
    with pytest.raises(rs.SignatureError, match="another file"):
        rs.verify(data, good, "vagaxcore-linux.zip", [KEY.public_key])
    with pytest.raises(rs.SignatureError, match="does not trust"):
        rs.verify(data, Minisign(b"\x08" * 32, b"OTHERKEY").sign(data, "file:vagaxcore.zip"), "vagaxcore.zip", [KEY.public_key])
    lines = good.split("\n")
    lines[2] = "trusted comment: file:vagaxcore-windows.zip file:vagaxcore.zip"
    with pytest.raises(rs.SignatureError, match="trusted comment"):
        rs.verify(data, "\n".join(lines), "vagaxcore.zip", [KEY.public_key])
    with pytest.raises(rs.SignatureError):
        rs.verify(data, "not a signature", "vagaxcore.zip", [KEY.public_key])


def test_only_ed25519_public_keys_are_accepted() -> None:
    with pytest.raises(rs.SignatureError, match="-G -E"):
        rs.parse_public_key(base64.b64encode(b"SL" + b"K" * 8 + b"\x00" * 32).decode())


# --- the updater -------------------------------------------------------------------------------


def _zip(version: str = "0.4.0") -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("vagaxcore/pyproject.toml", f'[project]\nname = "vagaxcore"\nversion = "{version}"\n')
        archive.writestr("vagaxcore/src/vagaxcore/__init__.py", f'__version__ = "{version}"\n')
    return buffer.getvalue()


def _asset(name: str, payload: bytes) -> dict[str, str]:
    return {"url": f"https://github.com/Taresu/vagaxcore/releases/download/v0.4.0/{name}", "sha256": hashlib.sha256(payload).hexdigest()}


def _release(files: dict[str, bytes]) -> tuple[dict, dict[str, bytes]]:
    release = {"version": "0.4.0", "assets": {name: _asset(name, payload) for name, payload in files.items()}}
    return release, {asset["url"]: files[name] for name, asset in release["assets"].items()}


@pytest.fixture
def pinned(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(updater, "__version__", "0.3.2")
    monkeypatch.setattr(rs, "TRUSTED_KEYS", (KEY.public_key,))


def test_a_signed_release_is_installed(tmp_path: Path, pinned: None) -> None:
    payload = _zip()
    release, by_url = _release({"vagaxcore.zip": payload, "vagaxcore.zip.minisig": KEY.sign(payload, "file:vagaxcore.zip").encode()})
    assert updater._verified(release, "vagaxcore.zip", by_url.__getitem__) == payload


def test_an_unsigned_or_badly_signed_release_is_refused(tmp_path: Path, pinned: None) -> None:
    payload = _zip()
    release, by_url = _release({"vagaxcore.zip": payload})
    with pytest.raises(updater.UpdateError, match="ainda não tem a assinatura"):
        updater._verified(release, "vagaxcore.zip", by_url.__getitem__)

    # A release published from a stolen token: GitHub's digest matches, the signature is someone else's.
    forged = Minisign(b"\x09" * 32, b"ATTACKER").sign(payload, "file:vagaxcore.zip").encode()
    release, by_url = _release({"vagaxcore.zip": payload, "vagaxcore.zip.minisig": forged})
    with pytest.raises(updater.UpdateError, match="chave do autor"):
        updater._verified(release, "vagaxcore.zip", by_url.__getitem__)

    # A signature of another release file cannot be reused.
    other = KEY.sign(payload, "file:vagaxcore-linux.zip").encode()
    release, by_url = _release({"vagaxcore.zip": payload, "vagaxcore.zip.minisig": other})
    with pytest.raises(updater.UpdateError, match="chave do autor"):
        updater._verified(release, "vagaxcore.zip", by_url.__getitem__)


def test_without_a_pinned_key_updates_keep_working(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(rs, "TRUSTED_KEYS", ())
    payload = _zip()
    release, by_url = _release({"vagaxcore.zip": payload})
    assert updater._verified(release, "vagaxcore.zip", by_url.__getitem__) == payload


def test_signature_files_are_kept_from_the_release_listing() -> None:
    digest = "sha256:" + "a" * 64
    parsed = updater.parse_release({
        "tag_name": "v0.4.0",
        "assets": [
            {"name": "vagaxcore.zip", "browser_download_url": "https://github.com/x/vagaxcore.zip", "digest": digest},
            {"name": "vagaxcore.zip.minisig", "browser_download_url": "https://github.com/x/vagaxcore.zip.minisig", "digest": digest},
        ],
    })
    assert "vagaxcore.zip.minisig" in parsed["assets"]


def test_pinned_keys_are_valid() -> None:
    for key in rs.TRUSTED_KEYS:
        rs.parse_public_key(key)


def test_signed_releases_ship_a_key() -> None:
    """From 1.0.0 on releases are signed: without a pinned key the updater would skip the check."""
    from vagaxcore import __version__

    major, minor = (int(part) for part in __version__.split(".")[:2])
    assert (major, minor) < (1, 0) or rs.TRUSTED_KEYS, "Pin the minisign public key in TRUSTED_KEYS (SECURITY.md)."


def test_the_shipped_key_refuses_unsigned_and_foreign_releases() -> None:
    """With the keys as shipped, not a test key."""
    payload = _zip()
    foreign = KEY.sign(payload, "file:vagaxcore.zip").encode()
    for files, message in (
        ({"vagaxcore.zip": payload}, "ainda não tem a assinatura"),
        ({"vagaxcore.zip": payload, "vagaxcore.zip.minisig": foreign}, "chave do autor"),
    ):
        release, by_url = _release(files)
        with pytest.raises(updater.UpdateError, match=message):
            updater._verified(release, "vagaxcore.zip", by_url.__getitem__)
