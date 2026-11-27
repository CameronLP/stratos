import sys
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gio
from .application import StratosApplication


def main(version):
    app = StratosApplication()
    return app.run(sys.argv)
