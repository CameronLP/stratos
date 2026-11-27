import threading
from gi.repository import Gtk, Adw, GLib, Gio

from stratos.api import auth, client
from stratos.api import mock_client
from stratos.widgets.setup_wizard import SetupWizard
from stratos.widgets.track_row import TrackRow
from stratos.widgets.player_bar import PlayerBar


class StratosWindow(Adw.ApplicationWindow):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_default_size(900, 700)
        self.set_title("Stratos")

        self.demo_mode = False
        self._build_ui()
        self._check_auth()

    def _build_ui(self):
        self.split_view = Adw.NavigationSplitView()
        self.set_content(self.split_view)

        # Sidebar (search + results)
        sidebar_page = Adw.NavigationPage(title="Stratos")
        sidebar_toolbar = Adw.ToolbarView()
        sidebar_page.set_child(sidebar_toolbar)

        header = Adw.HeaderBar()
        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Search SoundCloud…")
        self.search_entry.set_size_request(300, -1)
        header.set_title_widget(self.search_entry)

        # Menu button for About / Quit
        menu = Gio.Menu.new()
        menu.append("About", "app.about")
        menu.append("Quit", "app.quit")
        menu_btn = Gtk.MenuButton()
        menu_btn.set_icon_name("open-menu-symbolic")
        menu_btn.set_menu_model(menu)
        header.pack_end(menu_btn)

        sidebar_toolbar.add_top_bar(header)

        # Sidebar content: search results
        sidebar_content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        sidebar_toolbar.set_content(sidebar_content)

        # Status / spinner / results
        self.status_stack = Gtk.Stack()
        self.status_stack.set_vexpand(True)
        sidebar_content.append(self.status_stack)

        self.spinner = Gtk.Spinner()
        self.spinner.set_margin_top(24)
        self.status_stack.add_named(self.spinner, "loading")

        self.empty_label = Gtk.Label(label="Search for tracks to get started")
        self.empty_label.add_css_class("dim-label")
        self.empty_label.set_margin_top(24)
        self.status_stack.add_named(self.empty_label, "empty")

        # Scrolled results list container
        self.results_container = Gtk.ScrolledWindow()
        self.results_container.set_vexpand(True)
        self.results_list = Gtk.ListBox()
        self.results_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.results_list.connect("row-activated", self._on_track_activated)
        self.results_list.add_css_class("navigation-sidebar")
        self.results_container.set_child(self.results_list)
        self.status_stack.add_named(self.results_container, "results")

        # Content area (track details / player)
        content_page = Adw.NavigationPage(title="Now Playing")
        content_toolbar = Adw.ToolbarView()
        content_page.set_child(content_toolbar)

        self.content_header = Adw.HeaderBar()
        self.content_header.set_show_title(False)
        content_toolbar.add_top_bar(self.content_header)

        # Main content stack
        self.content_stack = Gtk.Stack()
        self.content_stack.set_vexpand(True)

        # Empty state
        empty_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        empty_box.set_valign(Gtk.Align.CENTER)
        empty_box.set_halign(Gtk.Align.CENTER)
        empty_icon = Gtk.Image()
        empty_icon.set_from_icon_name("audio-x-generic")
        empty_icon.set_pixel_size(64)
        empty_icon.add_css_class("dim-label")
        empty_box.append(empty_icon)
        empty_text = Gtk.Label(label="Select a track to play")
        empty_text.add_css_class("title-2")
        empty_text.add_css_class("dim-label")
        empty_box.append(empty_text)
        self.content_stack.add_named(empty_box, "empty")

        # Track details page
        details_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        details_box.set_margin_top(24)
        details_box.set_margin_bottom(24)
        details_box.set_margin_start(24)
        details_box.set_margin_end(24)

        self.detail_artwork = Gtk.Image()
        self.detail_artwork.set_size_request(200, 200)
        self.detail_artwork.set_from_icon_name("audio-x-generic")
        self.detail_artwork.set_pixel_size(128)
        details_box.append(self.detail_artwork)

        self.detail_title = Gtk.Label(label="")
        self.detail_title.add_css_class("title-1")
        details_box.append(self.detail_title)

        self.detail_artist = Gtk.Label(label="")
        self.detail_artist.add_css_class("title-3")
        self.detail_artist.add_css_class("dim-label")
        details_box.append(self.detail_artist)

        self.detail_link = Gtk.LinkButton(uri="", label="View on SoundCloud")
        details_box.append(self.detail_link)

        # Attribution (required by SoundCloud API ToS)
        attr = Gtk.Label(
            label="Audio provided by SoundCloud. Track creators retain all rights."
        )
        attr.set_wrap(True)
        attr.add_css_class("caption")
        attr.add_css_class("dim-label")
        attr.set_margin_top(24)
        details_box.append(attr)

        self.content_stack.add_named(details_box, "details")
        content_toolbar.set_content(self.content_stack)

        # Player bar at bottom
        self.player_bar = PlayerBar()
        self.player_bar.set_visible(False)
        content_toolbar.add_bottom_bar(self.player_bar)

        self.split_view.set_sidebar(sidebar_page)
        self.split_view.set_content(content_page)

        # Signals
        self.search_entry.connect("search-changed", self._on_search_changed)

    def _check_auth(self):
        if not auth.has_credentials():
            self._show_setup_wizard()
        else:
            self._hide_demo_banner()

    def _show_setup_wizard(self):
        wizard = SetupWizard(
            on_completed=self._on_setup_completed,
            on_demo=self._on_demo_mode
        )
        wizard.set_size_request(500, 400)
        dialog = Adw.Dialog()
        dialog.set_content_width(500)
        dialog.set_content_height(480)
        dialog.set_child(wizard)
        dialog.present(self)
        self._setup_dialog = dialog

    def _on_setup_completed(self):
        if hasattr(self, '_setup_dialog'):
            self._setup_dialog.force_close()
        self._update_title()

    def _on_demo_mode(self):
        self.demo_mode = True
        self._on_setup_completed()
        self._update_title()

    def _update_title(self):
        if self.demo_mode:
            self.set_title("Stratos (Demo)")
        else:
            self.set_title("Stratos")

    def _on_search_changed(self, entry):
        query = entry.get_text().strip()
        if len(query) < 2:
            return

        # Debounce: cancel pending search
        if hasattr(self, '_search_timeout'):
            GLib.source_remove(self._search_timeout)

        self._search_timeout = GLib.timeout_add(300, self._do_search, query)

    def _do_search(self, query: str):
        self.status_stack.set_visible_child_name("loading")
        self.spinner.start()

        def search():
            try:
                if self.demo_mode:
                    tracks = mock_client.search_tracks(query, limit=20)
                else:
                    tracks = client.search_tracks(query, limit=20)
                GLib.idle_add(self._show_results, tracks)
            except Exception as e:
                GLib.idle_add(self._show_error, str(e))

        threading.Thread(target=search, daemon=True).start()
        return False  # Don't repeat timeout

    def _show_results(self, tracks):
        self.spinner.stop()

        # Clear existing
        while True:
            row = self.results_list.get_first_child()
            if row is None:
                break
            self.results_list.remove(row)

        if not tracks:
            self.empty_label.set_text("No tracks found")
            self.status_stack.set_visible_child_name("empty")
            return

        for track in tracks:
            row = TrackRow(track)
            self.results_list.append(row)

        self.status_stack.set_visible_child_name("results")

    def _show_error(self, message: str):
        self.spinner.stop()
        self.empty_label.set_text(f"Error: {message}")
        self.status_stack.set_visible_child_name("empty")

    def _on_track_activated(self, listbox, row):
        track = row.track
        self.content_stack.set_visible_child_name("details")
        self.detail_title.set_text(track.title)
        self.detail_artist.set_text(track.user.username)
        self.detail_link.set_uri(track.permalink_url)
        self.player_bar.set_visible(True)

        if self.demo_mode:
            url = mock_client.get_stream_url(track.id)
            self.player_bar.play_track(track, url)
            return

        # Fetch stream URL and play
        self.player_bar.title_label.set_text("Loading…")

        def get_stream():
            try:
                url = client.get_stream_url(track.id)
                if url:
                    GLib.idle_add(self.player_bar.play_track, track, url)
                else:
                    GLib.idle_add(self.player_bar.title_label.set_text,
                                  "Stream unavailable")
            except Exception as e:
                GLib.idle_add(self.player_bar.title_label.set_text,
                              f"Error: {e}")

        threading.Thread(target=get_stream, daemon=True).start()
