"""Domain ownership verification.

Verification is a server-side state machine: a target starts ``pending``, a
successful challenge moves it to ``verified`` and a failed attempt moves it to
``failed``. Scanning is only permitted from ``verified``.

The demo uses a deterministic mock provider by default so the whole flow works
without a key or a network lookup. The real provider -- a DNS TXT record or a
file served from the domain -- is opt-in via SECURECHECK_VERIFICATION_MODE=real.
"""

from __future__ import annotations

import ipaddress
import re
import secrets
import socket
from urllib.parse import urlsplit

from app.config import Settings, get_settings

DNS_RECORD_PREFIX = "_securecheck-challenge"
WELL_KNOWN_PATH = ".well-known/securecheck"
DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?!-)(?:[a-z0-9-]{1,63}\.)+[a-z]{2,63}$")
LOCAL_SUFFIXES = (".local", ".internal", ".localhost", ".home.arpa")


class VerificationError(ValueError):
    """Raised when a submitted domain cannot be checked safely."""


def normalize_domain(raw: str) -> str:
    value = raw.strip().lower()
    if not value:
        raise VerificationError("Enter a domain, for example example.com.")
    if "://" in value:
        value = urlsplit(value).netloc
    value = value.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    if "@" in value:
        raise VerificationError("Enter a domain, not an email address.")
    if value.endswith("."):
        value = value[:-1]
    if value.startswith("www."):
        value = value[4:]
    if not DOMAIN_RE.match(value):
        raise VerificationError("Enter a valid public domain, for example example.com.")
    if value.endswith(LOCAL_SUFFIXES) or value in {"localhost", "localhost.localdomain"}:
        raise VerificationError("Only public domains can be verified.")
    try:
        ipaddress.ip_address(value)
    except ValueError:
        pass
    else:
        raise VerificationError("Enter a domain name, not an IP address.")
    return value


def generate_token() -> str:
    return secrets.token_urlsafe(24)


def challenge_for(domain: str, method: str, token: str) -> dict[str, object]:
    if method == "http_file":
        url = f"https://{domain}/{WELL_KNOWN_PATH}/{token}.txt"
        return {
            "method": "http_file",
            "record_name": None,
            "record_type": None,
            "record_value": None,
            "file_url": url,
            "file_content": token,
            "instructions": f"Serve a plain text file at {url} whose only content is the token {token}.",
        }
    record = f"{DNS_RECORD_PREFIX}.{domain}"
    return {
        "method": "dns_txt",
        "record_name": record,
        "record_type": "TXT",
        "record_value": token,
        "file_url": None,
        "file_content": None,
        "instructions": f"Create a TXT record named {record} with the value {token}.",
    }


class MockVerificationProvider:
    """Deterministic demo provider: no key, no network, no spend."""

    def __init__(self, settings: Settings) -> None:
        self._fail_domains = settings.verification_fail_domains

    def check(self, domain: str, method: str, token: str) -> tuple[bool, str]:
        if domain in self._fail_domains:
            return False, "The demo verifier is configured to fail for this domain."
        return (
            True,
            "The demo verifier accepted the challenge without a network lookup. "
            "Set SECURECHECK_VERIFICATION_MODE=real to check DNS or a served file.",
        )


class RealVerificationProvider:
    """Opt-in provider that actually reads the DNS TXT record or served file."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def check(self, domain: str, method: str, token: str) -> tuple[bool, str]:
        try:
            _ensure_public(domain)
        except VerificationError as exc:
            return False, str(exc)
        if method == "http_file":
            return _check_file(domain, token, self._settings.scan_timeout_seconds)
        return _check_dns(domain, token)


def get_provider(settings: Settings | None = None) -> MockVerificationProvider | RealVerificationProvider:
    settings = settings or get_settings()
    if settings.verification_mode == "real":
        return RealVerificationProvider(settings)
    return MockVerificationProvider(settings)


def _ensure_public(domain: str) -> None:
    try:
        addresses = socket.getaddrinfo(domain, None)
    except OSError as exc:
        raise VerificationError(f"Could not resolve {domain}.") from exc
    for info in addresses:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise VerificationError("The domain resolves to a non-public address, so it will not be checked.")


def _check_dns(domain: str, token: str) -> tuple[bool, str]:
    import dns.resolver

    name = f"{DNS_RECORD_PREFIX}.{domain}"
    try:
        answers = dns.resolver.resolve(name, "TXT", lifetime=5)
    except Exception:
        return False, f"No TXT record could be read at {name}."
    values: list[str] = []
    for answer in answers:
        try:
            values.append(b"".join(answer.strings).decode("utf-8", "replace"))
        except AttributeError:
            values.append(str(answer).strip('"'))
    if any(token in value for value in values):
        return True, f"Found the challenge token in the TXT record at {name}."
    return False, f"The TXT record at {name} does not contain the expected token."


def _check_file(domain: str, token: str, timeout: int) -> tuple[bool, str]:
    import httpx

    url = f"https://{domain}/{WELL_KNOWN_PATH}/{token}.txt"
    try:
        with httpx.Client(timeout=timeout, follow_redirects=False) as client:
            response = client.get(url)
    except httpx.HTTPError:
        return False, f"Could not fetch {url}."
    if response.status_code != 200:
        return False, f"{url} returned HTTP {response.status_code}."
    if token not in response.text:
        return False, f"The file at {url} does not contain the expected token."
    return True, f"Found the challenge token at {url}."
