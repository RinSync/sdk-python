"""Bot transport using HTTPS and no redirects. Async methods offload blocking I/O."""
import asyncio
import json
import re
from urllib.request import Request, build_opener, HTTPRedirectHandler
from .event import parse_event, valid_origin

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class BotClient:
    def __init__(self, origin: str, token: str):
        if not valid_origin(origin) or not re.fullmatch(r"rsbot_[A-Za-z0-9_-]{43}", token):
            raise ValueError("invalid bot configuration")
        self._origin = origin
        self._token = token

    def _request(self, path, data=None):
        headers = {"Authorization": "Bearer " + self._token, "Accept": "application/json"}
        payload = None
        if data is not None:
            headers["Content-Type"] = "application/json"
            payload = json.dumps(data).encode()
        req = Request(self._origin + "/api/v1/bot/" + path, data=payload, headers=headers)
        with build_opener(_NoRedirect()).open(req, timeout=15) as response:
            raw = response.read(2097153)
            if len(raw) > 2097152:
                raise ValueError("response too large")
            return response.status, json.loads(raw) if raw else None

    async def events(self, limit=20):
        if type(limit) is not int or not 1 <= limit <= 50:
            raise ValueError("invalid limit")
        status, items = await asyncio.to_thread(self._request, f"events?limit={limit}")
        if status != 200 or not isinstance(items, list) or len(items) > limit:
            raise ValueError("invalid event list")
        for item in items:
            event = parse_event(item["envelope"])
            if event["origin"] != item["origin"] or event["id"] != item["id"] or event["audience"] != self._origin:
                raise ValueError("event identity mismatch")
        return items

    async def ack(self, event):
        status, _ = await asyncio.to_thread(self._request, "events/ack", {"origin": event["origin"], "id": event["id"]})
        if status != 204:
            raise ValueError("invalid acknowledgement")

    async def send(self, *, installation_id, community_id, channel_id, epoch, request_id, body):
        action = dict(installation_id=installation_id, community_id=community_id, channel_id=channel_id,
                      epoch=epoch, request_id=request_id, body=body)
        status, result = await asyncio.to_thread(self._request, "messages", action)
        if status == 201 and result.get("status") == "created" and isinstance(result.get("message_id"), str):
            return result
        if status == 202 and result.get("status") == "queued" and isinstance(result.get("event_id"), str):
            return result
        raise ValueError("invalid send receipt")
