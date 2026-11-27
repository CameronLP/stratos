from gi.repository import Gtk, GObject

from stratos.api.models import Track


class TrackRow(Gtk.ListBoxRow):
    """A row widget displaying a track in a list."""

    def __init__(self, track: Track):
        super().__init__()
        self.track = track

        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        box.set_margin_top(8)
        box.set_margin_bottom(8)
        box.set_margin_start(12)
        box.set_margin_end(12)
        self.set_child(box)

        # Placeholder for artwork
        self.artwork = Gtk.Image()
        self.artwork.set_size_request(48, 48)
        self.artwork.set_from_icon_name("audio-x-generic")
        box.append(self.artwork)

        # Text info
        text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        text_box.set_hexpand(True)
        box.append(text_box)

        self.title_label = Gtk.Label(label=track.title)
        self.title_label.set_halign(Gtk.Align.START)
        self.title_label.set_ellipsize(3)  # Pango.EllipsizeMode.END
        self.title_label.add_css_class("heading")
        text_box.append(self.title_label)

        self.artist_label = Gtk.Label(label=track.user.username)
        self.artist_label.set_halign(Gtk.Align.START)
        self.artist_label.add_css_class("caption")
        self.artist_label.add_css_class("dim-label")
        text_box.append(self.artist_label)

        # Duration
        self.duration_label = Gtk.Label(label=track.duration_formatted)
        self.duration_label.add_css_class("caption")
        self.duration_label.add_css_class("dim-label")
        box.append(self.duration_label)

        # Load artwork if available
        if track.artwork_url:
            self._load_artwork(track.artwork_url)

    def _load_artwork(self, url: str):
        """Load artwork asynchronously."""
        import threading
        import urllib.request
        from gi.repository import GdkPixbuf, GLib

        def fetch():
            try:
                with urllib.request.urlopen(url, timeout=10) as response:
                    data = response.read()
                loader = GdkPixbuf.PixbufLoader.new()
                loader.write(data)
                loader.close()
                pixbuf = loader.get_pixbuf()
                if pixbuf:
                    scaled = pixbuf.scale_simple(48, 48, GdkPixbuf.InterpType.BILINEAR)
                    GLib.idle_add(self.artwork.set_from_pixbuf, scaled)
            except Exception:
                pass

        threading.Thread(target=fetch, daemon=True).start()
