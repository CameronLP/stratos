pkgdatadir = get_option('prefix') / get_option('datadir') / meson.project_name()
moduledir = pkgdatadir / 'stratos'

python = import('python')
python3 = python.find_installation('/usr/bin/python3', required: false)
if not python3.found()
  python3 = python.find_installation('python3')
endif

conf = configuration_data()
conf.set('PYTHON', python3.full_path())
conf.set('VERSION', meson.project_version())
conf.set('localedir', get_option('prefix') / get_option('localedir'))
conf.set('pkgdatadir', pkgdatadir)

configure_file(
  input: 'stratos.in',
  output: 'stratos',
  configuration: conf,
  install: true,
  install_dir: get_option('bindir'),
  install_mode: 'rwxr-xr-x'
)

stratos_sources = [
  'stratos/__init__.py',
  'stratos/main.py',
  'stratos/application.py',
  'stratos/window.py',
]

install_data(stratos_sources, install_dir: moduledir)

# API module
api_sources = [
  'stratos/api/__init__.py',
  'stratos/api/models.py',
  'stratos/api/auth.py',
  'stratos/api/client.py',
  'stratos/api/mock_client.py',
]

install_data(api_sources, install_dir: moduledir / 'api')

# Widgets module
widget_sources = [
  'stratos/widgets/__init__.py',
  'stratos/widgets/setup_wizard.py',
  'stratos/widgets/track_row.py',
  'stratos/widgets/player_bar.py',
]

install_data(widget_sources, install_dir: moduledir / 'widgets')
