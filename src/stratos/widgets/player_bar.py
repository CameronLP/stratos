from gi.repository import Gtk, Adw, GLib, GObject
import gi
gi.require_version('Gst', '1.0')
gi.require_version('GstPlay', '1.0')
from gi.repository import Gst, GstPlay

from stratos.api.models import Track


class PlayerBar(Gtk.Box):
    """Bottom player bar with playback controls."""

    __gsignals__ = {
        'track-changed': (GObject.SignalFlags.RUN_FIRST, None, (object,)),
    }

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.set_margin_top(8)
        self.set_margin_bottom(8)
        self.set_margin_start(12)
        self.set_margin_end(12)
        self.add_css_class("toolbar")

        self.current_track: Track = None

        # GStreamer setup
        Gst.init(None)
        self.play = GstPlay.Play.new(None)
        self.play.set_video_track_enabled(False)

        self._build_ui()

        # Poll state and position periodically
        self._poll_id = GLib.timeout_add(500, self._on_poll)

    def _build_ui(self):
        # Artwork / placeholder
        self.artwork = Gtk.Image()
        self.artwork.set_size_request(40, 40)
        self.artwork.set_from_icon_name("audio-x-generic")
        self.append(self.artwork)

        # Track info
        info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        info_box.set_hexpand(True)
        self.append(info_box)

        self.title_label = Gtk.Label(label="No track playing")
        self.title_label.set_halign(Gtk.Align.START)
        self.title_label.set_ellipsize(3)
        self.title_label.add_css_class("heading")
        info_box.append(self.title_label)

        self.artist_label = Gtk.Label(label="—")
        self.artist_label.set_halign(Gtk.Align.START)
        self.artist_label.add_css_class("caption")
        self.artist_label.add_css_class("dim-label")
        info_box.append(self.artist_label)

        # Controls
        controls = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        controls.set_halign(Gtk.Align.CENTER)
        self.append(controls)

        self.play_btn = Gtk.Button(icon_name="media-playback-start-symbolic")
        self.play_btn.set_tooltip_text("Play")
        self.play_btn.connect("clicked", self._on_play_clicked)
        controls.append(self.play_btn)

        # Progress bar
        self.progress = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.progress.set_size_request(200, -1)
        self.progress.set_draw_value(False)
        self.progress.connect("change-value", self._on_seek)
        self.append(self.progress)

        # Time labels
        time_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.append(time_box)

        self.position_label = Gtk.Label(label="0:00")
        self.position_label.add_css_class("caption")
        self.position_label.add_css_class("dim-label")
        time_box.append(self.position_label)

        sep = Gtk.Label(label="/")
        sep.add_css_class("caption")
        sep.add_css_class("dim-label")
        time_box.append(sep)

        self.duration_label = Gtk.Label(label="0:00")
        self.duration_label.add_css_class("caption")
        self.duration_label.add_css_class("dim-label")
        time_box.append(self.duration_label)

    def play_track(self, track: Track, stream_url: str):
        """Start playing a track."""
        self.current_track = track
        self.title_label.set_text(track.title)
        self.artist_label.set_text(track.user.username)

        self.progress.set_value(0)
        self.position_label.set_text("0:00")
        self.duration_label.set_text(track.duration_formatted)
        self.progress.set_range(0, max(track.duration, 1))

        if stream_url == "demo://playback":
            # Demo mode — show UI state but don't try to play
            self.play.stop()
            self.emit("track-changed", track)
            self._update_buttons()
            return

        self.play.stop()
        self.play.set_uri(stream_url)
        self.play.play()

        self.emit("track-changed", track)
        self._update_buttons()

    def _get_state(self):
        """Get current pipeline state."""
        pipeline = self.play.get_pipeline()
        if pipeline:
            ret, state, _ = pipeline.get_state(Gst.CLOCK_TIME_NONE)
            if ret == Gst.StateChangeReturn.SUCCESS:
                return state
        return Gst.State.NULL

    def _on_play_clicked(self, btn):
        state = self._get_state()
        if state == Gst.State.PLAYING:
            self.play.pause()
        else:
            self.play.play()
        self._update_buttons()

    def _on_poll(self):
        self._update_buttons()
        self._update_position()
        return True

    def _update_buttons(self):
        state = self._get_state()
        if state == Gst.State.PLAYING:
            self.play_btn.set_icon_name("media-playback-pause-symbolic")
            self.play_btn.set_tooltip_text("Pause")
        else:
            self.play_btn.set_icon_name("media-playback-start-symbolic")
            self.play_btn.set_tooltip_text("Play")

    def _update_position(self):
        clock = self.play.get_pipeline().get_clock()
        if clock:
            position = self.play.get_pipeline().query_position(Gst.Format.TIME)
            if position[0]:
                pos_ms = position[1] // Gst.MSECOND
                self.progress.set_value(pos_ms)
                self.position_label.set_text(self._format_time(pos_ms))

        # Also update duration from pipeline if available
        duration = self.play.get_pipeline().query_duration(Gst.Format.TIME)
        if duration[0]:
            dur_ms = duration[1] // Gst.MSECOND
            self.progress.set_range(0, max(dur_ms, 1))
            self.duration_label.set_text(self._format_time(dur_ms))

    def _on_seek(self, scale, scroll, value):
        self.play.seek(value * Gst.MSECOND)
        return False

    @staticmethod
    def _format_time(ms: int) -> str:
        total_seconds = abs(ms) // 1000
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes}:{seconds:02d}"

    def dispose(self):
        if hasattr(self, '_poll_id'):
            GLib.source_remove(self._poll_id)
            self._poll_id = None
        self.play.stop()
        super().dispose()
