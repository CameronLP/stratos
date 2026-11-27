# Stratos Development Plan

A native GNOME app for streaming music from SoundCloud.

## Architecture

```
stratos/
├── src/stratos/
│   ├── api/                  # SoundCloud API layer
│   │   ├── auth.py           # OAuth + libsecret token storage
│   │   ├── client.py         # Official API client
│   │   ├── mock_client.py    # Demo mode (no credentials needed)
│   │   └── models.py         # Track, User dataclasses
│   ├── widgets/
│   │   ├── setup_wizard.py   # First-run API credential dialog
│   │   ├── track_row.py      # Search result list row
│   │   └── player_bar.py     # Bottom playback controls (GStreamer)
│   ├── window.py             # Main window (split view)
│   ├── application.py        # Adw.Application
│   └── main.py               # Entry point
├── data/                     # Desktop file, GSettings schema, AppStream
├── po/                       # i18n scaffolding
├── meson.build               # Build system
└── dev.cameron.Stratos.json  # Flatpak manifest
```

## Current Status

### ✅ Implemented
- [x] GNOME app shell with GTK4 + libadwaita
- [x] Demo mode — works without API credentials
- [x] SoundCloud API client architecture (OAuth 2.1, Client Credentials)
- [x] Secure credential storage via libsecret
- [x] Search UI with debounced input
- [x] Track list with placeholder artwork
- [x] Track detail view
- [x] GStreamer playback pipeline (GstPlay)
- [x] Meson build system
- [x] Flatpak manifest

### 🔲 To Do

#### Authentication
- [ ] Test OAuth flow with real credentials
- [ ] Handle token expiry / auto-refresh
- [ ] Clear credentials / logout action

#### Search & Browse
- [ ] Pagination / infinite scroll for results
- [ ] Filter by track access level (playable, preview)
- [ ] Artist / user pages
- [ ] Likes / reposts (if authenticated)

#### Player
- [ ] Volume control
- [ ] Shuffle / repeat modes
- [ ] Queue / playlist support
- [ ] Keyboard shortcuts (Space play/pause, arrows seek)
- [ ] Media keys integration (MPRIS)

#### UI Polish
- [ ] Async artwork loading with caching
- [ ] Responsive layout for narrow windows
- [ ] Dark/light theme awareness
- [ ] Smooth transitions (Adw.Animation)
- [ ] Empty state illustrations

#### Data & Persistence
- [ ] Search history
- [ ] Recently played
- [ ] Favorites (stored locally)
- [ ] Playback position resume
- [ ] Window state persistence (GSettings already scaffolded)

#### Streaming
- [ ] HLS AAC stream support verification
- [ ] Buffering progress indicator
- [ ] Network error recovery
- [ ] Stream quality selection (if API supports)

#### SoundCloud Compliance
- [ ] Required attribution display
- [ ] Link back to SoundCloud on every track
- [ ] Respect geo-blocking / access restrictions
- [ ] Rate limit handling with user feedback

#### Packaging
- [ ] App icon
- [ ] Screenshots for AppStream
- [ ] Flatpak Builder CI/CD
- [ ] Flathub submission

## API Notes

- **Base URL**: `https://api.soundcloud.com`
- **Auth**: OAuth 2.1 with PKCE, Client Credentials flow
- **Required**: SoundCloud Artist Pro subscription or approved public API access
- **Apply**: https://soundcloud.com/you/apps or via CLI (`scripts/sc-api-auth.mjs`)
- **Docs**: https://developers.soundcloud.com/docs/api/
- **OpenAPI spec**: https://github.com/soundcloud/api

## Running

```bash
# Build
meson setup build
meson compile -C build

# Run uninstalled (dev)
PKGDATADIR=/home/cameron/Projects/stratos/src /usr/bin/python3 build/src/stratos

# Run demo mode (no credentials)
# Click "Try Demo" in the setup dialog

# Flatpak
flatpak-builder --user --install build-dir dev.cameron.Stratos.json --force-clean
flatpak run dev.cameron.Stratos
```

## License

GPL-3.0-or-later
