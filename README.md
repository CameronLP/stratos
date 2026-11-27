# Stratos

A native GNOME app for streaming music from SoundCloud.

## Build & Run

```bash
meson setup build
meson compile -C build
meson install -C build --destdir /tmp/install

# Run from the build directory
./build/src/stratos
```

## Flatpak

```bash
flatpak-builder --user --install build-dir dev.cameron.Stratos.json --force-clean
flatpak run dev.cameron.Stratos
```

## App ID

`dev.cameron.Stratos`
