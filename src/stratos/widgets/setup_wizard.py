from gi.repository import Gtk, Adw, GLib

from stratos.api import auth


class SetupWizard(Adw.NavigationPage):
    """First-run screen to configure SoundCloud API credentials."""

    def __init__(self, on_completed=None, on_demo=None):
        super().__init__(title="Setup")
        self.on_completed = on_completed
        self.on_demo = on_demo

        self._build_ui()

    def _build_ui(self):
        toolbar = Adw.ToolbarView()
        self.set_child(toolbar)

        header = Adw.HeaderBar()
        toolbar.add_top_bar(header)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
        content.set_margin_top(48)
        content.set_margin_bottom(48)
        content.set_margin_start(48)
        content.set_margin_end(48)
        content.set_valign(Gtk.Align.CENTER)
        content.set_halign(Gtk.Align.CENTER)
        toolbar.set_content(content)

        # Title
        title = Gtk.Label(label="Connect to SoundCloud")
        title.add_css_class("title-1")
        content.append(title)

        # Description
        desc = Gtk.Label(
            label="Enter your SoundCloud API credentials to start streaming. "
                  "You can request access at developers.soundcloud.com"
        )
        desc.set_wrap(True)
        desc.set_max_width_chars(50)
        desc.set_justify(Gtk.Justification.CENTER)
        content.append(desc)

        # Form box
        form = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        form.set_hexpand(False)
        form.set_halign(Gtk.Align.CENTER)
        form.set_size_request(400, -1)
        content.append(form)

        # Client ID row
        id_row = Adw.EntryRow(title="Client ID")
        self.client_id_entry = id_row
        form.append(id_row)

        # Client Secret row
        secret_row = Adw.PasswordEntryRow(title="Client Secret")
        self.client_secret_entry = secret_row
        form.append(secret_row)

        # Status label
        self.status_label = Gtk.Label(label="")
        self.status_label.add_css_class("error")
        self.status_label.set_visible(False)
        content.append(self.status_label)

        # Button box
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        button_box.set_halign(Gtk.Align.CENTER)
        content.append(button_box)

        # Connect button
        self.connect_btn = Gtk.Button(label="Connect")
        self.connect_btn.add_css_class("suggested-action")
        self.connect_btn.set_size_request(120, -1)
        self.connect_btn.connect("clicked", self._on_connect)
        button_box.append(self.connect_btn)

        # Demo button
        demo_btn = Gtk.Button(label="Try Demo")
        demo_btn.add_css_class("pill")
        demo_btn.connect("clicked", self._on_demo)
        button_box.append(demo_btn)

        # Skip / Later button
        later_btn = Gtk.Button(label="Later")
        later_btn.connect("clicked", lambda _: self._finish())
        button_box.append(later_btn)

    def _on_connect(self, btn):
        client_id = self.client_id_entry.get_text().strip()
        client_secret = self.client_secret_entry.get_text().strip()

        if not client_id or not client_secret:
            self._show_error("Please enter both Client ID and Client Secret")
            return

        self.connect_btn.set_sensitive(False)
        self.connect_btn.set_label("Connecting…")
        self.status_label.set_visible(False)

        # Run auth in a thread to not block UI
        import threading
        def do_auth():
            success, msg = auth.authenticate(client_id, client_secret)
            GLib.idle_add(self._on_auth_result, success, msg)

        threading.Thread(target=do_auth, daemon=True).start()

    def _on_auth_result(self, success: bool, message: str):
        self.connect_btn.set_sensitive(True)
        self.connect_btn.set_label("Connect")

        if success:
            self._finish()
        else:
            self._show_error(message)

    def _show_error(self, message: str):
        self.status_label.set_text(message)
        self.status_label.set_visible(True)

    def _on_demo(self, btn):
        if self.on_demo:
            self.on_demo()

    def _finish(self):
        if self.on_completed:
            self.on_completed()
