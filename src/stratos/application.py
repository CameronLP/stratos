from gi.repository import Gtk, Adw, Gio

from .window import StratosWindow


class StratosApplication(Adw.Application):
    def __init__(self):
        super().__init__(application_id='dev.cameron.Stratos',
                         flags=Gio.ApplicationFlags.DEFAULT_FLAGS)

        self.create_action('quit', lambda *_: self.quit(), ['<primary>q'])
        self.create_action('about', self.on_about)

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = StratosWindow(application=self)
        win.present()

    def on_about(self, action, param):
        about = Adw.AboutWindow(
            transient_for=self.props.active_window,
            application_name='Stratos',
            application_icon='dev.cameron.Stratos',
            developer_name='Cameron',
            version='0.1.0',
            developers=['Cameron'],
            copyright='© 2026 Cameron',
            license_type=Gtk.License.GPL_3_0,
            website='https://soundcloud.com',
            issue_url='https://github.com/soundcloud/api/issues'
        )
        about.present()

    def create_action(self, name, callback, shortcuts=None):
        action = Gio.SimpleAction.new(name, None)
        action.connect('activate', callback)
        self.add_action(action)
        if shortcuts:
            self.set_accels_for_action(f'app.{name}', shortcuts)
