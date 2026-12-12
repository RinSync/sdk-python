"""Experimental envelope validation; does not authenticate the sender."""
from urllib.parse import urlsplit
import re

def valid_origin(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        return (parsed.scheme == "https" and bool(parsed.hostname)
                and parsed.username is None and parsed.password is None
                and not parsed.path and not parsed.query and not parsed.fragment
                and value == f"https://{parsed.netloc}"
                and not any(c.isspace() for c in value)
                and parsed.port != 443)
    except ValueError:
        return False

def parse_event(value):
    if (not isinstance(value, dict)
        or set(value) != {"version","id","origin","audience","type","data"}
        or value["version"] != "0.1"
        or not isinstance(value["id"], str) or not 1 <= len(value["id"]) <= 256
        or not valid_origin(value["origin"]) or not valid_origin(value["audience"])
        or not isinstance(value["type"], str)
        or not re.fullmatch(r"[a-z][a-z0-9_.-]{0,127}", value["type"])
        or not isinstance(value["data"], dict)):
        raise ValueError("invalid event envelope")
    return value.copy()
