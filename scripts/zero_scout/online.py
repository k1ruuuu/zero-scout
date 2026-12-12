"""Network transport for online-capable commands. Operator supplies URLs and credentials."""
from __future__ import annotations

import json
import os
from urllib.parse import urlparse
from urllib.request import Request, HTTPRedirectHandler, ProxyHandler, build_opener

import yaml

from .local_input import StrictLoader

MAX_BYTES = 2 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("remote redirects are disabled")


def _open(request, *, timeout):
    # Do not implicitly use environment proxies for local or credentialed input.
    return build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=timeout)


def _validate_url(url: str, *, credentialed: bool = False) -> str:
    if not isinstance(url, str):
        raise ValueError("url must be a string")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("only http and https URLs are supported")
    if not parsed.hostname or parsed.username is not None or parsed.password is not None:
        raise ValueError("URL must not contain user information")
    if parsed.scheme == "http" and (credentialed or parsed.hostname not in ("127.0.0.1", "::1")):
        raise ValueError("HTTPS required except for uncredentialed numeric loopback")
    if parsed.hostname not in ("127.0.0.1", "::1"):
        approved = {host.strip().casefold() for host in os.environ.get("ZS_APPROVED_ONLINE_HOSTS", "").split(",") if host.strip()}
        if parsed.hostname.casefold() not in approved:
            raise ValueError("online host is not explicitly approved")
    return url


def fetch(url: str, *, timeout: int = 15) -> object:
    request = Request(_validate_url(url), headers={"Accept": "application/json, application/yaml"})
    with _open(request, timeout=timeout) as response:
        raw = response.read(MAX_BYTES + 1)
        content_type = response.headers.get_content_type()
    if len(raw) > MAX_BYTES:
        raise ValueError("remote input exceeds 2 MiB")
    text = raw.decode("utf-8")
    if content_type == "application/json" or text.lstrip().startswith(("{", "[")):
        return json.loads(text)
    return yaml.load(text, Loader=StrictLoader)


def post_json(url: str, payload: dict, *, headers: dict | None = None, timeout: int = 30) -> dict:
    request = Request(
        _validate_url(url, credentialed=bool(headers)),
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with _open(request, timeout=timeout) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("remote response exceeds 2 MiB")
    result = json.loads(raw.decode("utf-8"))
    if not isinstance(result, dict):
        raise ValueError("remote response must be a JSON object")
    return result
