from typing import List

from stratos.api.models import Track, User
from stratos.api.client import SoundCloudError


# Demo tracks that look realistic
_DEMO_TRACKS = [
    Track(
        id=1001,
        title="Midnight City Drive",
        user=User(id=101, username="NeonWaves", permalink="neonwaves"),
        duration=245000,
        permalink_url="https://soundcloud.com/neonwaves/midnight-city-drive",
        artwork_url=None,
        access="playable",
    ),
    Track(
        id=1002,
        title="Rainy Windowpane",
        user=User(id=102, username="LoFi Study", permalink="lofistudy"),
        duration=198000,
        permalink_url="https://soundcloud.com/lofistudy/rainy-windowpane",
        artwork_url=None,
        access="playable",
    ),
    Track(
        id=1003,
        title="Electric Dreams (Original Mix)",
        user=User(id=103, username="SynthPilot", permalink="synthpilot"),
        duration=312000,
        permalink_url="https://soundcloud.com/synthpilot/electric-dreams",
        artwork_url=None,
        access="playable",
    ),
    Track(
        id=1004,
        title="Acoustic Sunday",
        user=User(id=104, username="QuietRoom", permalink="quietroom"),
        duration=174000,
        permalink_url="https://soundcloud.com/quietroom/acoustic-sunday",
        artwork_url=None,
        access="playable",
    ),
    Track(
        id=1005,
        title="Deep Sea Drift",
        user=User(id=105, username="Oceanic", permalink="oceanic"),
        duration=420000,
        permalink_url="https://soundcloud.com/oceanic/deep-sea-drift",
        artwork_url=None,
        access="playable",
    ),
    Track(
        id=1006,
        title="Coffee Shop Vibes",
        user=User(id=106, username="Barista Beats", permalink="baristabeats"),
        duration=210000,
        permalink_url="https://soundcloud.com/baristabeats/coffee-shop-vibes",
        artwork_url=None,
        access="playable",
    ),
    Track(
        id=1007,
        title="Late Night Coding Session",
        user=User(id=107, username="DevMix", permalink="devmix"),
        duration=345000,
        permalink_url="https://soundcloud.com/devmix/late-night-coding",
        artwork_url=None,
        access="playable",
    ),
    Track(
        id=1008,
        title="Mountain Hike (Ambient)",
        user=User(id=108, username="NatureSounds", permalink="naturesounds"),
        duration=280000,
        permalink_url="https://soundcloud.com/naturesounds/mountain-hike",
        artwork_url=None,
        access="playable",
    ),
]


def search_tracks(query: str, limit: int = 20, offset: int = 0) -> List[Track]:
    """Demo search — returns fake tracks matching query."""
    query_lower = query.lower()
    filtered = [
        t for t in _DEMO_TRACKS
        if query_lower in t.title.lower() or query_lower in t.user.username.lower()
    ]
    return filtered[offset:offset + limit]


def get_track(track_id: int) -> Track:
    for t in _DEMO_TRACKS:
        if t.id == track_id:
            return t
    raise SoundCloudError(f"Track {track_id} not found")


def get_stream_url(track_id: int) -> str:
    """Return a placeholder stream URL for demo mode."""
    # In demo mode we use a silent/placeholder file or just return a dummy
    # so the UI can show "Demo playback" state
    return "demo://playback"
