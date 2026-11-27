import json
import base64
import urllib.request
import urllib.error
from datetime import datetime, timedelta
from typing import Optional, Tuple

import gi
gi.require_version('Secret', '1')
from gi.repository import Secret

SCHEMA = Secret.Schema.new(
    "dev.cameron.Stratos",
    Secret.SchemaFlags.NONE,
    {
        "service": Secret.SchemaAttributeType.STRING,
        "account": Secret.SchemaAttributeType.STRING,
    }
)

TOKEN_URL = "https://secure.soundcloud.com/oauth/token"


def store_credentials(client_id: str, client_secret: str) -> None:
    """Store client credentials in the system keyring."""
    Secret.password_store_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "client_id"},
        Secret.COLLECTION_DEFAULT,
        "SoundCloud Client ID",
        client_id,
        None
    )
    Secret.password_store_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "client_secret"},
        Secret.COLLECTION_DEFAULT,
        "SoundCloud Client Secret",
        client_secret,
        None
    )


def get_credentials() -> Tuple[Optional[str], Optional[str]]:
    """Retrieve client credentials from the keyring."""
    client_id = Secret.password_lookup_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "client_id"},
        None
    )
    client_secret = Secret.password_lookup_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "client_secret"},
        None
    )
    return client_id, client_secret


def clear_credentials() -> None:
    """Remove stored credentials."""
    Secret.password_clear_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "client_id"},
        None
    )
    Secret.password_clear_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "client_secret"},
        None
    )
    Secret.password_clear_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "access_token"},
        None
    )
    Secret.password_clear_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "refresh_token"},
        None
    )


def store_token(access_token: str, refresh_token: str, expires_in: int) -> None:
    """Store OAuth tokens and expiry."""
    expiry = datetime.utcnow() + timedelta(seconds=expires_in)
    Secret.password_store_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "access_token"},
        Secret.COLLECTION_DEFAULT,
        "SoundCloud Access Token",
        access_token,
        None
    )
    Secret.password_store_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "refresh_token"},
        Secret.COLLECTION_DEFAULT,
        "SoundCloud Refresh Token",
        refresh_token,
        None
    )
    Secret.password_store_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "token_expiry"},
        Secret.COLLECTION_DEFAULT,
        "SoundCloud Token Expiry",
        expiry.isoformat(),
        None
    )


def get_token() -> Tuple[Optional[str], Optional[str], Optional[datetime]]:
    """Retrieve stored tokens. Returns (access_token, refresh_token, expiry)."""
    access_token = Secret.password_lookup_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "access_token"},
        None
    )
    refresh_token = Secret.password_lookup_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "refresh_token"},
        None
    )
    expiry_str = Secret.password_lookup_sync(
        SCHEMA,
        {"service": "soundcloud", "account": "token_expiry"},
        None
    )
    expiry = datetime.fromisoformat(expiry_str) if expiry_str else None
    return access_token, refresh_token, expiry


def has_credentials() -> bool:
    """Check if credentials are stored."""
    client_id, _ = get_credentials()
    return client_id is not None


def authenticate(client_id: str, client_secret: str) -> Tuple[bool, str]:
    """
    Perform Client Credentials OAuth flow.
    Returns (success, message_or_token).
    """
    try:
        credentials = base64.b64encode(
            f"{client_id}:{client_secret}".encode()
        ).decode()

        data = urllib.parse.urlencode({
            "grant_type": "client_credentials"
        }).encode()

        req = urllib.request.Request(
            TOKEN_URL,
            data=data,
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json; charset=utf-8"
            },
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode())

        access_token = result.get("access_token")
        refresh_token = result.get("refresh_token")
        expires_in = result.get("expires_in", 3600)

        if not access_token:
            return False, "No access token in response"

        store_credentials(client_id, client_secret)
        store_token(access_token, refresh_token or "", expires_in)
        return True, access_token

    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode())
            error_desc = body.get("error_description", body.get("error", "Unknown error"))
        except Exception:
            error_desc = f"HTTP {e.code}"
        return False, f"Authentication failed: {error_desc}"
    except Exception as e:
        return False, f"Authentication failed: {e}"


def ensure_token() -> Tuple[bool, str]:
    """
    Ensure a valid access token is available.
    Returns (success, token_or_error).
    """
    access_token, refresh_token, expiry = get_token()

    if access_token and expiry and datetime.utcnow() < expiry - timedelta(minutes=5):
        return True, access_token

    # Token expired or missing — re-authenticate with stored credentials
    client_id, client_secret = get_credentials()
    if not client_id or not client_secret:
        return False, "No credentials stored. Please set up SoundCloud API access."

    return authenticate(client_id, client_secret)
