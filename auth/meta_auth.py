import os
import httpx
from typing import Optional

GRAPH_VERSION = "v19.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"
TIMEOUT = 30.0


def get_token() -> str:
    token = os.environ.get("META_ACCESS_TOKEN", "")
    if not token:
        raise ValueError(
            "META_ACCESS_TOKEN not set. "
            "Get it from: Meta Business Manager → System User → Generate Token"
        )
    return token


async def meta_get(path: str, params: dict = {}) -> dict:
    """Make a GET request to Meta Graph API"""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(
            f"{GRAPH_BASE}/{path}",
            params={**params, "access_token": get_token()}
        )
        data = response.json()
        if "error" in data:
            raise ValueError(f"Meta API error: {data['error']['message']}")
        return data


async def meta_post(path: str, data: dict = {}) -> dict:
    """Make a POST request to Meta Graph API"""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{GRAPH_BASE}/{path}",
            data={**data, "access_token": get_token()}
        )
        result = response.json()
        if "error" in result:
            raise ValueError(f"Meta API error: {result['error']['message']}")
        return result


async def meta_delete(path: str) -> dict:
    """Make a DELETE request to Meta Graph API"""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.delete(
            f"{GRAPH_BASE}/{path}",
            params={"access_token": get_token()}
        )
        result = response.json()
        if "error" in result:
            raise ValueError(f"Meta API error: {result['error']['message']}")
        return result
