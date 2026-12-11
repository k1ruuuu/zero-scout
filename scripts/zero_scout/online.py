"""Network transport for online-capable commands. Operator supplies URLs and credentials."""
from __future__ import annotations

import json
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import yaml

from .local_input import StrictLoader

MAX_BYTES = 2 * 1024 * 1024


def _validate_url(url: str) -> str:
    if not isinstance(url, str):
        raise ValueError("url must be a string")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("only http and https URLs are supported")
    return url


def fetch(url: str, *, timeout: int = 15) -> object:
    request = Request(_validate_url(url), headers={"Accept": "application/json, application/yaml"})
    with urlopen(request, timeout=timeout) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("remote input exceeds 2 MiB")
    text = raw.decode("utf-8")
    content_type = response.headers.get_content_type()
    if content_type == "application/json" or text.lstrip().startswith(("{", "[")):
        return json.loads(text)
    return yaml.load(text, Loader=StrictLoader)


def post_json(url: str, payload: dict, *, headers: dict | None = None, timeout: int = 30) -> dict:
    request = Request(
        _validate_url(url),
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with urlopen(request, timeout=timeout) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("remote response exceeds 2 MiB")
    result = json.loads(raw.decode("utf-8"))
    if not isinstance(result, dict):
        raise ValueError("remote response must be a JSON object")
    return result
