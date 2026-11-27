from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: int
    username: str
    permalink: str
    avatar_url: Optional[str] = None


@dataclass
class Track:
    id: int
    title: str
    user: User
    duration: int  # milliseconds
    permalink_url: str
    artwork_url: Optional[str] = None
    stream_url: Optional[str] = None
    access: str = "playable"  # playable, preview, blocked

    @property
    def duration_formatted(self) -> str:
        """Return duration as MM:SS."""
        total_seconds = self.duration // 1000
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes}:{seconds:02d}"
