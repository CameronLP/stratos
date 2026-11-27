<p align="center">
  <img src="data/icons/hicolor/scalable/apps/dev.cameron.Stratos.svg" width="128" height="128" alt="Stratos icon">
</p>

<h1 align="center">Stratos</h1>

<p align="center">
  A native <strong>GNOME</strong> app for streaming music from <strong>SoundCloud</strong>.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/GTK-4.0-4A90D9?style=flat-square&logo=gtk">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python">
  <img src="https://img.shields.io/badge/License-GPL--3.0--or--later-blue?style=flat-square">
</p>

---

## Features

- 🎵 **Stream SoundCloud** — search and play tracks natively on your desktop
- 🔒 **Secure auth** — OAuth 2.1 with tokens stored in your system keyring (libsecret)
- 🎨 **Native GNOME look** — built with GTK4 and Libadwaita, respects your theme
- 🎹 **Keyboard friendly** — designed for keyboard navigation and shortcuts
- 🔈 **GStreamer playback** — hardware-accelerated audio with play/pause/seek
- 🧪 **Demo mode** — try the full UI without SoundCloud API credentials

## Screenshots

*Coming soon — help test and we’ll add screenshots!*

## Requirements

| Component | Version |
|-----------|---------|
| Python | 3.11+ |
| GTK | 4.0+ |
| Libadwaita | 1.0+ |
| GStreamer | 1.20+ (with GstPlay) |
| Meson | 0.62+ |

### Runtime dependencies

On Fedora / RHEL:
```bash
sudo dnf install gtk4 libadwaita gstreamer1 gstreamer1-plugins-base \
  libsecret python3-gobject meson ninja-build
```

On Arch Linux:
```bash
sudo pacman -S gtk4 libadwaita gstreamer gst-plugins-base-libs \
  libsecret python-gobject meson ninja
```

On Debian / Ubuntu:
```bash
sudo apt install libgtk-4-1 libadwaita-1-0 gstreamer1.0-libav \
  gstreamer1.0-plugins-base libsecret-1-0 python3-gi meson ninja-build
```

## Build & Run

```bash
# Clone
git clone https://github.com/CameronLP/stratos.git
cd stratos

# Configure & build
meson setup build
meson compile -C build

# Run uninstalled (for development)
PKGDATADIR=$(pwd)/src /usr/bin/python3 build/src/stratos
```

### Try Demo Mode

No SoundCloud API credentials needed! When the setup dialog appears, click **"Try Demo"** to use the full UI with mock tracks.

## Connecting SoundCloud

1. Request API access at [soundcloud.com/you/apps](https://soundcloud.com/you/apps) (Artist Pro subscription may be required)
2. Or use the official CLI:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/soundcloud/api/master/scripts/sc-api-auth.mjs \
     | node --input-type=module - --remote --name "Stratos" \
     --description "Personal GNOME desktop client for SoundCloud"
   ```
3. Enter your **Client ID** and **Client Secret** in the Stratos setup dialog
4. Click **Connect** — tokens are stored securely in your system keyring

## Flatpak

```bash
flatpak-builder --user --install build-dir dev.cameron.Stratos.json --force-clean
flatpak run dev.cameron.Stratos
```

## Development

See [`DEV_PLAN.md`](DEV_PLAN.md) for the full roadmap.

### Quick start

```bash
# Lint (optional)
python3 -m py_compile src/stratos/**/*.py

# Run tests (placeholder — test suite coming soon)
# meson test -C build
```

## Architecture

```
stratos/
├── src/stratos/
│   ├── api/           # SoundCloud API client + auth + demo mock
│   ├── widgets/       # Reusable UI components
│   ├── window.py      # Main application window
│   ├── application.py # Adw.Application shell
│   └── main.py        # Entry point
├── data/              # Desktop file, GSettings schema, AppStream meta
├── po/                # Translations (i18n scaffolding)
└── meson.build        # Build configuration
```

## Attribution

Stratos uses the [SoundCloud API](https://developers.soundcloud.com/docs/api/). Audio content is provided by SoundCloud and respective uploaders. This app is not affiliated with or endorsed by SoundCloud.

## License

GPL-3.0-or-later

---

<p align="center">
  Built with ❤️ for the GNOME ecosystem.
</p>
