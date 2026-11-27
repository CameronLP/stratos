import json
import urllib.request
import urllib.parse
import urllib.error
from typing import List, Optional

from .auth import ensure_token
from .models import Track, User

API_BASE = "https://api.soundcloud.com"


class SoundCloudError(Exception):
    pass


class RateLimitError(SoundCloudError):
    pass


class AuthError(SoundCloudError):
    pass


def _request(path: str, params: Optional[dict] = None) -> dict:
    """Make an authenticated GET request to the SoundCloud API."""
    success, token = ensure_token()
    if not success:
        raise AuthError(token)

    url = f"{API_BASE}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)

    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"OAuth {token}",
            "Accept": "application/json; charset=utf-8"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise RateLimitError("Rate limit exceeded. Please try again later.")
        elif e.code in (401, 403):
            raise AuthError("Invalid or expired token. Please reconnect your SoundCloud account.")
        else:
            try:
                body = json.loads(e.read().decode())
                raise SoundCloudError(body.get("error", f"HTTP {e.code}"))
            except Exception:
                raise SoundCloudError(f"HTTP {e.code}")
    except Exception as e:
        raise SoundCloudError(f"Request failed: {e}")


def search_tracks(query: str, limit: int = 20, offset: int = 0) -> List[Track]:
    """Search for tracks on SoundCloud."""
    result = _request("/search/tracks", {
        "q": query,
        "limit": limit,
        "offset": offset,
        "access": "playable,preview"  # Exclude blocked tracks
    })

    tracks = []
    for item in result.get("collection", []):
        track = _parse_track(item)
        if track:
            tracks.append(track)
    return tracks


def get_track(track_id: int) -> Track:
    """Fetch a single track by ID."""
    data = _request(f"/tracks/{track_id}")
    track = _parse_track(data)
    if not track:
        raise SoundCloudError("Failed to parse track")
    return track


def get_stream_url(track_id: int) -> Optional[str]:
    """Get the best available stream URL for a track."""
    try:
        data = _request(f"/tracks/{track_id}/streams")
    except SoundCloudError:
        # Fallback to /stream endpoint for older API behavior
        try:
            data = _request(f"/tracks/{track_id}/stream")
            return data.get("url")
        except SoundCloudError:
            return None

    # Prefer AAC HLS, then fallback
    return (
        data.get("hls_aac_160_url")
        or data.get("hls_aac_96_url")
        or data.get("hls_mp3_128_url")
        or data.get("http_mp3_128_url")
        or data.get("preview_mp3_128_url")
    )


def _parse_track(data: dict) -> Optional[Track]:
    """Parse a SoundCloud API track object into our Track model."""
    if not data or not isinstance(data, dict):
        return None

    user_data = data.get("user", {})
    user = User(
        id=user_data.get("id", 0),
        username=user_data.get("username", "Unknown"),
        permalink=user_data.get("permalink", ""),
        avatar_url=user_data.get("avatar_url")
    )

    return Track(
        id=data.get("id", 0),
        title=data.get("title", "Unknown"),
        user=user,
        duration=data.get("duration", 0),
        permalink_url=data.get("permalink_url", ""),
        artwork_url=data.get("artwork_url"),
        access=data.get("access", "playable")
    )
